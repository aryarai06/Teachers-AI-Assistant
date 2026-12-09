from django.contrib import admin
from .models import (
    User,
    Teacher,
    Student,
    Course,
    Department,
    College,
    DailySession
)

admin.site.register(User)
admin.site.register(Teacher)
admin.site.register(Student)
admin.site.register(Course)
admin.site.register(Department)
admin.site.register(College)
admin.site.register(DailySession)

from .models import StudentAIUsage

admin.site.register(StudentAIUsage)
    