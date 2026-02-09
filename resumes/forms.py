# resumes/forms.py
from django import forms
from .models import UserProfile, Experience, Education, Skill, Certification

class UserProfileForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        # Include 'profile_pic' or make sure it's NOT in exclude
        fields = ['full_name', 'email', 'phone', 'linkedin_url', 'summary', 'profile_pic']
        # exclude = ('user',) # Alternatively, use fields to explicitly include profile_pic
        widgets = {
            'summary': forms.Textarea(attrs={'rows': 4}),
            # Optional: Use ClearableFileInput for better image handling
            'profile_pic': forms.ClearableFileInput(attrs={'accept': 'image/*'}),
        }

# --- Keep ExperienceForm, EducationForm, SkillForm, JobDescriptionForm as they were ---
class ExperienceForm(forms.ModelForm):
    class Meta:
        model = Experience
        exclude = ('profile',)
        widgets = {
            'start_date': forms.DateInput(attrs={'type': 'date', 'class':'form-control'}),
            'end_date': forms.DateInput(attrs={'type': 'date', 'class':'form-control'}),
            'description': forms.Textarea(attrs={'rows': 4, 'class':'form-control'}),
            'job_title': forms.TextInput(attrs={'class':'form-control'}),
            'company': forms.TextInput(attrs={'class':'form-control'}),
        }
        labels = { 'job_title': 'Job Title', 'start_date': 'Start Date', 'end_date': 'End Date (leave blank if current)', }

class EducationForm(forms.ModelForm):
    class Meta:
        model = Education
        exclude = ('profile',)
        widgets = {
            'graduation_date': forms.DateInput(attrs={'type': 'date', 'class':'form-control'}),
            'details': forms.Textarea(attrs={'rows': 3, 'class':'form-control'}),
            'degree': forms.TextInput(attrs={'class':'form-control'}),
            'institution': forms.TextInput(attrs={'class':'form-control'}),
        }
        labels = { 'graduation_date': 'Graduation Date', 'institution': 'Institution/University', 'details': 'Details (e.g., GPA, Honors, relevant coursework)' }

class SkillForm(forms.ModelForm):
     class Meta:
        model = Skill
        fields = ('name',)
        widgets = { 'name': forms.TextInput(attrs={'class': 'form-control form-control-sm skill-input', 'placeholder': 'Skill Name'}), }
        labels = { 'name': '', }

class CertificationForm(forms.ModelForm):
     class Meta:
        model = Certification
        fields = ('name',)
        widgets = { 'name': forms.TextInput(attrs={'class': 'form-control form-control-sm certification-input', 'placeholder': 'certification Name'}), }
        labels = { 'name': '', }        

class JobDescriptionForm(forms.Form):
    job_description = forms.CharField(
        widget=forms.Textarea(attrs={'rows': 10, 'placeholder': 'Paste job description here...', 'class':'form-control'}),
        required=True,
        label="Job Description Text"
    )

    