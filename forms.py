from django import forms
from django.contrib.auth.models import User
from .models import Course, Lesson

class RegisterForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput, label="كلمة المرور")
    password_confirm = forms.CharField(widget=forms.PasswordInput, label="تأكيد كلمة المرور")

    class Meta:
        model = User
        fields = ["username", "first_name", "last_name", "email"]
        labels = {"username": "اسم المستخدم", "first_name": "الاسم الأول", "last_name": "اسم العائلة", "email": "البريد الإلكتروني"}

    def clean(self):
        cleaned = super().clean()
        if cleaned.get("password") != cleaned.get("password_confirm"):
            self.add_error("password_confirm", "كلمتا المرور غير متطابقتين.")
        return cleaned

class CourseForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = ["title", "description", "price", "is_published"]
        labels = {"title": "اسم الكورس", "description": "الوصف", "price": "السعر بالجنيه", "is_published": "منشور للطلاب"}

class LessonForm(forms.ModelForm):
    class Meta:
        model = Lesson
        fields = ["title", "video_url", "material_url", "order"]
        labels = {"title": "عنوان المحاضرة", "video_url": "رابط الفيديو", "material_url": "رابط الملف", "order": "الترتيب"}
