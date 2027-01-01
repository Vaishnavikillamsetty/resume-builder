from django.urls import path

from . import views

urlpatterns = [
    path('builder/', views.profile_edit, name='resume_builder'),
    path('analyze/', views.analyze_job_description, name='analyze_job'),
    path('preview/', views.resume_preview, name='resume_preview'),
    path('photo/', views.profile_photo, name='profile_photo'),
]
