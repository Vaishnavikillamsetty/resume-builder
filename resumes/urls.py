



# resumes/urls.py
from django.urls import path
from . import views

urlpatterns = [
    # URL for the main resume builder interface
    path('builder/', views.profile_edit, name='resume_builder'),

    # Keep other app-specific URLs if needed
    path('analyze/', views.analyze_job_description, name='analyze_job'),
    path('preview/', views.resume_preview, name='resume_preview'), # Example for later
]
