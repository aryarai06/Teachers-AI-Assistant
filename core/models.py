from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone

class User(AbstractUser):
    USER_TYPE_CHOICES = (
        (1, 'Admin'),
        (2, 'Teacher'),
        (3, 'Student'),
    )
    
    # Default = Admin so superuser creation won't break
    user_type = models.PositiveSmallIntegerField(
        choices=USER_TYPE_CHOICES,
        default=1
    )

    def save(self, *args, **kwargs):
        # If the user is a superuser, force user_type = Admin
        if self.is_superuser:
            self.user_type = 1
        super().save(*args, **kwargs)


class College(models.Model):
    name = models.CharField(max_length=100)
    location = models.CharField(max_length=100)
    established_year = models.IntegerField()

    def __str__(self):
        return self.name


class Department(models.Model):
    name = models.CharField(max_length=100)
    college = models.ForeignKey(College, on_delete=models.CASCADE)

    def __str__(self):
        return self.name


class Teacher(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    department = models.ForeignKey(Department, on_delete=models.CASCADE)

    def __str__(self):
        return self.user.username
    


class Student(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    department = models.ForeignKey(Department, on_delete=models.CASCADE)
    roll_number = models.CharField(max_length=20)
    is_blocked = models.BooleanField(default=False)

    def __str__(self):
        return self.user.username



class Course(models.Model):
    name = models.CharField(max_length=100)
    department = models.ForeignKey(Department, on_delete=models.CASCADE)
    teachers = models.ManyToManyField(Teacher)

    def __str__(self):
        return self.name


class Assignment(models.Model):
    title = models.CharField(max_length=100)
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    description = models.TextField()
    due_date = models.DateField()

    def __str__(self):
        return self.title


class Note(models.Model):
    title = models.CharField(max_length=100)
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    file = models.FileField(upload_to='notes/')

    def __str__(self):
        return self.title

class DailySession(models.Model):
    teacher = models.ForeignKey(Teacher, on_delete=models.CASCADE)
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    topics = models.TextField()
    topic_info = models.JSONField(default=dict)  # 👈 NEW
    date = models.DateField()

    def save(self, *args, **kwargs):
        if not self.expires_at:
            self.expires_at = timezone.now() + timezone.timedelta(hours=24)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.course.name} - {self.date}"


from django.utils import timezone

class StudentAIUsage(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    date = models.DateField(default=timezone.now)

    def __str__(self):
        return f"{self.student.user.username} - {self.date}"

