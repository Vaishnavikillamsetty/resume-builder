# resumes/models.py
from django.db import models
from django.contrib.auth.models import User

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    full_name = models.CharField(max_length=100, blank=True)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=20, blank=True)
    linkedin_url = models.URLField(blank=True)
    summary = models.TextField(blank=True)
    # --- ADD THIS FIELD ---
    # Stores profile picture. 'profile_pics/' is the subdirectory within MEDIA_ROOT
    # null=True, blank=True allows the field to be optional
    profile_pic = models.ImageField(upload_to='profile_pics/', null=True, blank=True)
    # ----------------------

    def __str__(self):
        return self.user.username

# --- Keep Experience, Education, Skill models as they were ---
class Experience(models.Model):
    profile = models.ForeignKey(UserProfile, related_name='experience', on_delete=models.CASCADE)
    job_title = models.CharField(max_length=100)
    company = models.CharField(max_length=100)
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)
    description = models.TextField(help_text="Use bullet points, one per line.")

    def __str__(self):
        return f"{self.job_title} at {self.company}"

class Education(models.Model):
    profile = models.ForeignKey(UserProfile, related_name='education', on_delete=models.CASCADE)
    degree = models.CharField(max_length=100)
    institution = models.CharField(max_length=100)
    graduation_date = models.DateField()
    details = models.TextField(blank=True)

    def __str__(self):
        return f"{self.degree} from {self.institution}"

class Skill(models.Model):
    profile = models.ForeignKey(UserProfile, related_name='skills', on_delete=models.CASCADE)
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name

class Certification(models.Model):
    profile = models.ForeignKey(UserProfile, related_name='certifications', on_delete=models.CASCADE)
    name = models.CharField(max_length=255)  # Exactly like Skill model

    def __str__(self):
        return self.name         


        