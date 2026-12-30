from django.contrib import admin
from .models import StudentProfile, Course, Lesson, Enrollment, WalletTransaction

class LessonInline(admin.TabularInline):
    model = Lesson
    extra = 1

@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ("title", "price", "is_published", "created_at")
    list_filter = ("is_published",)
    search_fields = ("title",)
    inlines = [LessonInline]

admin.site.register(StudentProfile)
admin.site.register(Lesson)
admin.site.register(Enrollment)
admin.site.register(WalletTransaction)
