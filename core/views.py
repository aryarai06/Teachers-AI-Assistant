from rest_framework.response import Response
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from django.contrib.auth import authenticate
from rest_framework_simplejwt.tokens import RefreshToken
from django.http import HttpResponse
from django.conf import settings
from django.utils import timezone
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from datetime import date, timedelta
import random
import os

from .models import (
    User, Teacher, Student, Course,
    DailySession, StudentAIUsage
)
from .serializers import UserSerializer


# ================= JWT =================

def get_tokens_for_user(user):
    refresh = RefreshToken.for_user(user)
    return {
        "refresh": str(refresh),
        "access": str(refresh.access_token),
    }


# ================= AUTH =================

@api_view(['POST'])
def register_user(request):
    username = request.data.get("username")
    email = request.data.get("email")
    password = request.data.get("password")
    user_type = int(request.data.get("user_type"))

    user = User.objects.create_user(
        username=username,
        email=email,
        password=password,
        user_type=user_type
    )

    # CREATE ROLE OBJECT
    if user_type == 2:  # Teacher
        from .models import Teacher
        Teacher.objects.create(user=user)

    elif user_type == 3:  # Student
        from .models import Student
        Student.objects.create(user=user)

    return Response({"message": "User registered successfully"})


@api_view(["POST"])
def login_user(request):
    user = authenticate(
        username=request.data.get("username"),
        password=request.data.get("password"),
    )

    if not user:
        return Response({"error": "Invalid credentials"}, status=400)

    return Response({
        "token": get_tokens_for_user(user),
        "user": UserSerializer(user).data
    })


# ================= FRONTEND =================

def serve_html(file):
    file_path = os.path.join(settings.BASE_DIR, "core", "frontend", file)
    with open(file_path, "r", encoding="utf-8") as f:
        return HttpResponse(f.read())


def frontend_home(request):
    return serve_html("index.html")


def frontend_login(request):
    return serve_html("login.html")


def frontend_register(request):
    return serve_html("register.html")


def frontend_teacher(request):
    return serve_html("teacher_dashboard.html")


def frontend_student(request):
    return serve_html("student_dashboard.html")


# ================= AUTO TOPIC INFO =================

TOPIC_BASE = {
    "django": "Django is a high-level Python web framework used to build secure, scalable web applications quickly.",
    "mongodb": "MongoDB is a NoSQL database that stores data in flexible JSON-like documents for scalability.",
    "react": "React is a JavaScript library used to build fast, interactive user interfaces using components.",
    "python": "Python is a versatile programming language known for simplicity, readability, and wide usage."
}


def generate_topic_info(topics):
    info = {}

    for t in topics.split(","):
        key = t.strip().lower()
        info[t.strip()] = TOPIC_BASE.get(
            key,
            f"{t.strip()} is an important concept related to modern software development."
        )

    return info


# ================= CREATE SESSION =================

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_daily_session(request):
    user = request.user

    # Only Teacher or Admin
    if user.user_type not in [1, 2]:
        return Response({"error": "Not allowed"}, status=403)

    course_id = request.data.get("course_id")
    topics = request.data.get("topics")

    if not course_id or not topics:
        return Response({"error": "Missing data"}, status=400)

    from .models import Course, Teacher, DailySession

    try:
        course = Course.objects.get(id=course_id)
        teacher = Teacher.objects.get(user=user)

    except Course.DoesNotExist:
        return Response({"error": "Course not found"}, status=400)

    except Teacher.DoesNotExist:
        return Response({"error": "Teacher profile missing"}, status=400)

    DailySession.objects.create(
        teacher=teacher,
        course=course,
        topics=topics,
        date=timezone.now().date()
    )

    return Response({"message": "Session created successfully"})


# ================= LIST SESSIONS =================

@api_view(["GET"])
def list_sessions(request):
    return Response([
        {
            "id": s.id,
            "course": str(s.course),
            "teacher": str(s.teacher),
            "date": s.date,
            "topics": s.topics
        }
        for s in DailySession.objects.all()
    ])


# ================= AI USAGE LOG =================

@api_view(["POST"])
def log_ai_usage(request):
    try:
        student = Student.objects.get(user=request.user)

    except:
        return Response({"error": "Not a student"}, status=403)

    StudentAIUsage.objects.get_or_create(
        student=student,
        date=date.today()
    )

    return Response({"message": "AI usage logged"})


def has_exceeded_weekly_limit(student):
    today = timezone.now().date()

    return StudentAIUsage.objects.filter(
        student=student,
        date__range=[today - timedelta(days=6), today]
    ).count() > 3


# ================= AI EXPLAIN (SMART) =================

@api_view(['POST'])
def ai_explain(request):
    question = request.data.get("question", "").strip().lower()
    topic = request.data.get("topic", "").strip().lower()

    knowledge_base = {
        "django": {
            "default": (
                "Django is a high-level Python web framework designed for rapid development "
                "and clean, scalable applications. It provides built-in features like "
                "authentication, ORM, admin panel, routing, and strong security."
            ),
            "architecture": (
                "Django follows the MVT (Model-View-Template) architecture. "
                "Models handle database logic, Views process requests, and "
                "Templates manage the user interface."
            ),
            "why": (
                "Django is preferred because it saves development time, enforces best "
                "practices, and offers strong security features out of the box."
            ),
            "use": (
                "Django is commonly used for building backend systems, REST APIs, "
                "educational platforms, dashboards, and enterprise web applications."
            ),
            "features": (
                "Some key features of Django include ORM, admin dashboard, authentication, "
                "URL routing, middleware support, and built-in security protections."
            )
        },

        "mongodb": {
            "default": (
                "MongoDB is a NoSQL, document-oriented database that stores data in flexible "
                "JSON-like documents. It is designed for scalability and performance."
            ),
            "storage": (
                "MongoDB stores data in collections and documents instead of tables and rows, "
                "making it flexible for evolving application requirements."
            ),
            "why": (
                "MongoDB is used because it handles large amounts of unstructured data and "
                "scales easily across distributed systems."
            ),
            "use": (
                "MongoDB is widely used in modern web applications, real-time systems, "
                "content management systems, and big data projects."
            ),
            "features": (
                "MongoDB supports indexing, aggregation pipelines, replication, and sharding "
                "for high availability and performance."
            )
        },

        "react": {
            "default": (
                "React is a JavaScript library for building user interfaces using reusable "
                "components and a virtual DOM for fast rendering."
            ),
            "components": (
                "Components are independent, reusable pieces of UI in React that manage "
                "their own logic and rendering."
            ),
            "why": (
                "React is popular because it improves performance, promotes code reuse, "
                "and simplifies building complex UIs."
            ),
            "use": (
                "React is used to build single-page applications, dashboards, social media "
                "platforms, and dynamic frontend interfaces."
            ),
            "features": (
                "React features include JSX, virtual DOM, hooks, component lifecycle, "
                "and unidirectional data flow."
            )
        },

        "python": {
            "default": (
                "Python is a high-level, interpreted programming language known for its "
                "simple syntax and readability."
            ),
            "why": (
                "Python is easy to learn and boosts productivity, making it ideal for "
                "beginners and professionals alike."
            ),
            "use": (
                "Python is used in web development, AI, machine learning, automation, "
                "data science, and game development."
            ),
            "features": (
                "Python supports multiple programming paradigms and has a vast ecosystem "
                "of libraries and frameworks."
            ),
            "advantages": (
                "Python offers fast development, cross-platform support, strong community "
                "support, and excellent integration capabilities."
            )
        }
    }

    topic_data = knowledge_base.get(topic)

    if not topic_data:
        return Response({
            "answer": "This topic is not yet documented, but it is part of your learning sessions."
        })

    # Intelligent selection based on question keywords
    if "architecture" in question:
        answer = topic_data.get("architecture", topic_data["default"])

    elif "feature" in question:
        answer = topic_data.get("features", topic_data["default"])

    elif "component" in question:
        answer = topic_data.get("components", topic_data["default"])

    elif "store" in question or "storage" in question:
        answer = topic_data.get("storage", topic_data["default"])

    elif "why" in question:
        answer = topic_data.get("why", topic_data["default"])

    elif "use" in question or "used" in question:
        answer = topic_data.get("use", topic_data["default"])

    elif "advantage" in question:
        answer = topic_data.get("advantages", topic_data["default"])

    else:
        answer = topic_data["default"]

    return Response({
        "answer": answer
    })


# ================= ADMIN DASHBOARD =================

@login_required
def admin_dashboard(request):
    return render(request, "admin_dashboard.html", {
        "total_users": User.objects.count(),
        "teachers": User.objects.filter(user_type=2).count(),
        "students": User.objects.filter(user_type=3).count(),
        "total_sessions": DailySession.objects.count(),
    })


# ================= DROPDOWNS =================

@api_view(["GET"])
def list_courses(request):
    return Response([
        {"id": c.id, "name": c.name}
        for c in Course.objects.all()
    ])


@api_view(["GET"])
def list_teachers(request):
    return Response([
        {"id": t.id, "name": str(t)}
        for t in Teacher.objects.all()
    ])