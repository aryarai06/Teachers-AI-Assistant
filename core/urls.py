from django.urls import path
from . import views

urlpatterns = [
    # ---------- FRONTEND ----------
    path('', views.frontend_home),
    path('register/', views.frontend_register),
    path('login/', views.frontend_login),
    path('teacher-dashboard/', views.frontend_teacher),
    path('student-dashboard/', views.frontend_student),
    path('admin-dashboard/', views.admin_dashboard),

    # ---------- API ----------
    path('api/register/', views.register_user),
    path('api/login/', views.login_user),
    path('sessions/', views.list_sessions),
    path('api/create-session/', views.create_daily_session),
    path('api/ai-explain/', views.ai_explain),
    path('api/log-ai-usage/', views.log_ai_usage),
    path('api/courses/', views.list_courses),
    path('api/teachers/', views.list_teachers),
]