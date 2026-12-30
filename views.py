from decimal import Decimal, InvalidOperation
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from .forms import RegisterForm, CourseForm, LessonForm
from .models import Course, Enrollment, StudentProfile, WalletTransaction

def home(request):
    courses = Course.objects.filter(is_published=True)
    return render(request, "learning/home.html", {"courses": courses})

def register(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data["password"])
            user.save()
            StudentProfile.objects.create(user=user)
            login(request, user)
            messages.success(request, "تم إنشاء حسابك بنجاح.")
            return redirect("dashboard")
    else:
        form = RegisterForm()
    return render(request, "learning/form_page.html", {"form": form, "page_title": "إنشاء حساب طالب"})

@login_required
def dashboard(request):
    if request.user.is_staff:
        return redirect("admin_dashboard")
    profile, _ = StudentProfile.objects.get_or_create(user=request.user)
    enrollments = Enrollment.objects.filter(student=request.user).select_related("course")
    transactions = WalletTransaction.objects.filter(student=request.user)[:8]
    courses = Course.objects.filter(is_published=True).exclude(enrollments__student=request.user)
    return render(request, "learning/dashboard.html", {
        "profile": profile, "enrollments": enrollments, "transactions": transactions, "available_courses": courses
    })

def course_detail(request, course_id):
    course = get_object_or_404(Course, pk=course_id, is_published=True)
    enrolled = request.user.is_authenticated and Enrollment.objects.filter(student=request.user, course=course).exists()
    return render(request, "learning/course_detail.html", {"course": course, "enrolled": enrolled})

@login_required
def lesson_detail(request, lesson_id):
    lesson = get_object_or_404(Lesson, pk=lesson_id)
    if not request.user.is_staff and not Enrollment.objects.filter(student=request.user, course=lesson.course).exists():
        messages.error(request, "لا يمكنك مشاهدة المحاضرة قبل الاشتراك في الكورس.")
        return redirect("course_detail", course_id=lesson.course_id)
    return render(request, "learning/lesson_detail.html", {"lesson": lesson})

@login_required
@require_POST
def buy_course(request, course_id):
    course = get_object_or_404(Course, pk=course_id, is_published=True)
    if request.user.is_staff:
        messages.info(request, "حساب الأدمن لا يحتاج إلى شراء الكورسات.")
        return redirect("admin_dashboard")
    with transaction.atomic():
        profile, _ = StudentProfile.objects.select_for_update().get_or_create(user=request.user)
        if Enrollment.objects.filter(student=request.user, course=course).exists():
            messages.info(request, "أنت مشترك بالفعل في هذا الكورس.")
        elif profile.balance < course.price:
            messages.error(request, "رصيدك غير كافٍ. تواصل مع الإدارة لإضافة رصيد.")
        else:
            profile.balance -= course.price
            profile.save(update_fields=["balance"])
            Enrollment.objects.create(student=request.user, course=course)
            WalletTransaction.objects.create(student=request.user, transaction_type="purchase",
                amount=-course.price, note=f"شراء كورس: {course.title}")
            messages.success(request, "تم الاشتراك في الكورس بنجاح.")
    return redirect("dashboard")

def is_admin(user):
    return user.is_authenticated and user.is_staff

@user_passes_test(is_admin)
def admin_dashboard(request):
    from django.db.models import Sum
    students_count = User.objects.filter(is_staff=False).count()
    courses_count = Course.objects.count()
    enrollments_count = Enrollment.objects.count()
    revenue = WalletTransaction.objects.filter(transaction_type="purchase").aggregate(total=Sum("amount"))["total"] or Decimal("0")
    return render(request, "learning/admin_dashboard.html", {
        "students_count": students_count, "courses_count": courses_count,
        "enrollments_count": enrollments_count, "revenue": abs(revenue),
        "courses": Course.objects.all()[:8]
    })

@user_passes_test(is_admin)
def create_course(request):
    if request.method == "POST":
        form = CourseForm(request.POST)
        if form.is_valid():
            course = form.save()
            messages.success(request, "تم إنشاء الكورس. يمكنك الآن إضافة المحاضرات.")
            return redirect("create_lesson", course_id=course.id)
    else:
        form = CourseForm()
    return render(request, "learning/form_page.html", {"form": form, "page_title": "إضافة كورس جديد"})

@user_passes_test(is_admin)
def create_lesson(request, course_id):
    course = get_object_or_404(Course, pk=course_id)
    if request.method == "POST":
        form = LessonForm(request.POST)
        if form.is_valid():
            lesson = form.save(commit=False)
            lesson.course = course
            lesson.save()
            messages.success(request, "تمت إضافة المحاضرة.")
            return redirect("create_lesson", course_id=course.id)
    else:
        form = LessonForm()
    return render(request, "learning/lesson_form.html", {"form": form, "course": course})

@user_passes_test(is_admin)
def students(request):
    users = User.objects.filter(is_staff=False).select_related("student_profile")
    return render(request, "learning/students.html", {"students": users})

@user_passes_test(is_admin)
@require_POST
def add_balance(request, user_id):
    student = get_object_or_404(User, pk=user_id, is_staff=False)
    try:
        amount = Decimal(request.POST.get("amount", "0"))
    except InvalidOperation:
        amount = Decimal("0")
    if amount <= 0:
        messages.error(request, "أدخل مبلغاً صحيحاً أكبر من صفر.")
        return redirect("students")
    with transaction.atomic():
        profile, _ = StudentProfile.objects.select_for_update().get_or_create(user=student)
        profile.balance += amount
        profile.save(update_fields=["balance"])
        WalletTransaction.objects.create(student=student, transaction_type="deposit", amount=amount,
                                         note=f"إضافة رصيد بواسطة {request.user.username}")
    messages.success(request, f"تمت إضافة {amount} جنيه إلى حساب {student.username}.")
    return redirect("students")
