from django.urls import path
from . import views

urlpatterns = [
    # Public
    path('', views.home, name='home'),
    path('jobs/', views.job_list, name='job_list'),
    path('jobs/<int:pk>/', views.job_detail, name='job_detail'),

    # Auth
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # Dashboard
    path('dashboard/', views.dashboard, name='dashboard'),
    path('dashboard/recruiter/', views.recruiter_dashboard, name='recruiter_dashboard'),
    path('dashboard/seeker/', views.seeker_dashboard, name='seeker_dashboard'),

    # Job Management (Recruiter)
    path('jobs/create/', views.job_create, name='job_create'),
    path('jobs/<int:pk>/edit/', views.job_edit, name='job_edit'),
    path('jobs/<int:pk>/delete/', views.job_delete, name='job_delete'),
    path('jobs/<int:pk>/applicants/', views.job_applicants, name='job_applicants'),
    path('applications/<int:pk>/status/', views.update_application_status, name='update_application_status'),

    # Applications (Job Seeker)
    path('jobs/<int:pk>/apply/', views.apply_job, name='apply_job'),

    # Profile
    path('profile/', views.profile_view, name='profile'),
]
