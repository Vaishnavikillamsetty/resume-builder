from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import Certification, Education, Experience, Skill, UserProfile

MAX_PHOTO_BYTES = 2 * 1024 * 1024
DATE = {'type': 'date'}


class SignUpForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username',)

    def clean_username(self):
        username = super().clean_username() if hasattr(super(), 'clean_username') else self.cleaned_data['username']
        if username and User.objects.filter(username__iexact=username).exists():
            raise forms.ValidationError('That username is taken.')
        return username


class UserProfileForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ['full_name', 'email', 'phone', 'linkedin_url', 'summary', 'profile_pic']
        widgets = {
            'summary': forms.Textarea(attrs={'rows': 4, 'maxlength': 1200}),
            'profile_pic': forms.ClearableFileInput(attrs={'accept': 'image/png,image/jpeg,image/webp'}),
        }
        labels = {'linkedin_url': 'LinkedIn address', 'profile_pic': 'Photo (optional)'}

    def clean_linkedin_url(self):
        url = self.cleaned_data['linkedin_url']
        if url and not url.lower().startswith(('http://', 'https://')):
            raise forms.ValidationError('Start the address with https://')
        return url

    def clean_profile_pic(self):
        photo = self.cleaned_data.get('profile_pic')
        if photo and 'profile_pic' in self.changed_data:
            if photo.size > MAX_PHOTO_BYTES:
                raise forms.ValidationError('Choose a photo smaller than 2 MB.')
            if getattr(getattr(photo, 'image', None), 'format', None) not in ('JPEG', 'PNG', 'WEBP'):
                raise forms.ValidationError('Choose a JPG, PNG or WebP photo.')
        return photo


class ExperienceForm(forms.ModelForm):
    class Meta:
        model = Experience
        exclude = ('profile',)
        widgets = {
            'start_date': forms.DateInput(attrs=DATE, format='%Y-%m-%d'),
            'end_date': forms.DateInput(attrs=DATE, format='%Y-%m-%d'),
            'description': forms.Textarea(attrs={'rows': 4, 'maxlength': 3000, 'placeholder': 'One result per line'}),
        }
        labels = {'job_title': 'Job title', 'start_date': 'Start date', 'end_date': 'End date (empty if you work there now)',
                  'description': 'What you did'}

    def clean(self):
        data = super().clean()
        start, end = data.get('start_date'), data.get('end_date')
        if start and end and end < start:
            self.add_error('end_date', 'The end date is before the start date.')
        return data


class EducationForm(forms.ModelForm):
    class Meta:
        model = Education
        exclude = ('profile',)
        widgets = {
            'graduation_date': forms.DateInput(attrs=DATE, format='%Y-%m-%d'),
            'details': forms.Textarea(attrs={'rows': 2, 'maxlength': 1500}),
        }
        labels = {'graduation_date': 'Graduation date', 'institution': 'School or university',
                  'details': 'Details, such as grades or courses'}


class SkillForm(forms.ModelForm):
    class Meta:
        model = Skill
        fields = ('name',)
        labels = {'name': 'Skill'}


class CertificationForm(forms.ModelForm):
    class Meta:
        model = Certification
        fields = ('name',)
        labels = {'name': 'Certificate'}


class JobDescriptionForm(forms.Form):
    job_description = forms.CharField(
        label='Job description', max_length=20000,
        widget=forms.Textarea(attrs={'rows': 12, 'placeholder': 'Paste the whole advert here'}))
