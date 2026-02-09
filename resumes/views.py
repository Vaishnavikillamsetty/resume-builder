# resumes/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.forms import inlineformset_factory
from django.contrib import messages
from django.db import transaction  # Ensure transaction is imported
from django.contrib.auth.decorators import login_required # Import login_required
from django.contrib.auth.models import User
from django.core.exceptions import ObjectDoesNotExist
import logging

# Import Models
from .models import UserProfile, Experience, Education, Skill, Certification
# from .models import Certification, Reference # If added

# Import Forms
from .forms import (UserProfileForm, ExperienceForm, EducationForm,
                    SkillForm, CertificationForm, JobDescriptionForm)
# from .forms import CertificationForm, ReferenceForm # If added

# Import NLP Utils
from .nlp_utils import extract_keywords_from_text, find_matching_skills

logger = logging.getLogger(__name__)

# --- Landing Page View ---
def landing_view(request):
    """Renders the public landing page."""
    # Optional: Redirect logged-in users directly to the builder
    # if request.user.is_authenticated:
    #     return redirect('resume_builder')
    return render(request, 'resumes/landing_page.html')


# --- Resume Builder View ---
@login_required # Requires user to be logged in
@transaction.atomic # Ensures database consistency on save
def profile_edit(request):
    """
    Handles displaying the resume builder interface (GET)
    and processing the submitted form data (POST) for the logged-in user.
    Redirects to the preview page upon successful save.
    """
    # Get or create the profile for the currently logged-in user
    try:
        profile, created = UserProfile.objects.get_or_create(user=request.user)
        if created:
            logger.info(f"Created UserProfile for user {request.user.username}")
            # Pre-fill basic info if profile was just created
            if not profile.email and request.user.email:
                profile.email = request.user.email
            if not profile.full_name and request.user.get_full_name():
                profile.full_name = request.user.get_full_name()
            profile.save()
    except Exception as e:
        logger.error(f"Error getting/creating profile for user {request.user.username}: {e}", exc_info=True)
        messages.error(request, "An error occurred accessing your profile. Please try again.")
        return redirect('home') # Redirect to landing page on critical profile error

    # --- Define Formsets ---
    # (These create formset classes based on models and forms)
    ExperienceFormSet = inlineformset_factory(
        UserProfile, Experience, form=ExperienceForm,
        extra=1, can_delete=True, fk_name='profile', can_delete_extra=True
    )
    EducationFormSet = inlineformset_factory(
        UserProfile, Education, form=EducationForm,
        extra=1, can_delete=True, fk_name='profile', can_delete_extra=True
    )
    SkillFormSet = inlineformset_factory(
        UserProfile, Skill, form=SkillForm,
        extra=1, can_delete=True, fk_name='profile', can_delete_extra=True
    )
    CertificationFormSet = inlineformset_factory(
        UserProfile, Certification, form=CertificationForm, extra=1, can_delete=True, fk_name='profile', can_delete_extra=True
    )
    # Define other formsets (e.g., CertificationFormSet) if needed

    # --- Handle POST request (Form Submission) ---
    if request.method == 'POST':
        # Bind submitted data and files to forms and formsets
        profile_form = UserProfileForm(request.POST, request.FILES, instance=profile, prefix='profile')
        experience_formset = ExperienceFormSet(request.POST, instance=profile, prefix='experience')
        education_formset = EducationFormSet(request.POST, instance=profile, prefix='education')
        skill_formset = SkillFormSet(request.POST, instance=profile, prefix='skill')
        certification_formset = CertificationFormSet(request.POST, instance=profile, prefix='certification')
        # Bind other formsets...

        # Validate all forms and formsets together
        # Add other formsets to this check: and certification_formset.is_valid()
        if (profile_form.is_valid() and experience_formset.is_valid() and
                education_formset.is_valid() and skill_formset.is_valid() and certification_formset.is_valid() ):
            try:
                # --- Save all valid data ---
                profile_form.save()
                experience_formset.save()
                education_formset.save()
                certification_formset.save()

                # Custom logic for saving skills (handle deletes and empty names)
                for form in skill_formset:
                    if form.cleaned_data and not form.cleaned_data.get('DELETE', False):
                        if form.cleaned_data.get('name'): # Only save if name is provided
                            form.save()
                    elif form.cleaned_data.get('DELETE', False) and form.instance.pk:
                        form.instance.delete() # Delete if marked and exists

                # Save other formsets...
                # certification_formset.save()
                for form in certification_formset:
                    if form.cleaned_data and not form.cleaned_data.get('DELETE', False):
                        if form.cleaned_data.get('name'): # Only save if name is provided
                            form.save()
                    elif form.cleaned_data.get('DELETE', False) and form.instance.pk:
                        form.instance.delete() # Delete if marked and exists

                messages.success(request, 'Profile updated successfully!')
                logger.info(f"Profile updated for user {request.user.username}")

                # ***** REDIRECT TO PREVIEW PAGE ON SUCCESS *****
                return redirect('resume_preview')
                # ************************************************

            except Exception as e:
                 # Catch any error during the actual save operations
                 messages.error(request, f'An error occurred while saving your changes: {e}')
                 logger.error(f"Error during save for {request.user.username}: {e}", exc_info=True)
                 # Fall through to re-render the form with errors below

        else:
             # --- Validation failed ---
             logger.warning(f"Form validation failed for user {request.user.username}")
             # Log specific errors if needed (helps debugging)
             # logger.warning(f"Profile form errors: {profile_form.errors.as_json()}")
             # logger.warning(f"Experience formset errors: {experience_formset.errors} {experience_formset.non_form_errors()}")
             # logger.warning(f"Education formset errors: {education_formset.errors} {education_formset.non_form_errors()}")
             # logger.warning(f"Skill formset errors: {skill_formset.errors} {skill_formset.non_form_errors()}")
             messages.error(request, 'Please correct the errors highlighted below.')
             # The invalid forms (profile_form, experience_formset, etc.)
             # are already populated with errors and submitted data.
             # They will be passed to the template context below.

    # --- Handle GET request (Initial Page Load) ---
    else:
        # Initialize forms and formsets with data from the user's profile
        profile_form = UserProfileForm(instance=profile, prefix='profile')
        experience_formset = ExperienceFormSet(instance=profile, prefix='experience')
        education_formset = EducationFormSet(instance=profile, prefix='education')
        skill_formset = SkillFormSet(instance=profile, prefix='skill')
        certification_formset=CertificationFormSet(instance=profile, prefix='certification')
        # Initialize other formsets...

    # --- Prepare Context for Template (GET or failed POST) ---
    context = {
        'profile_form': profile_form,
        'experience_formset': experience_formset,
        'education_formset': education_formset,
        'skill_formset': skill_formset,
        'certification_formset':certification_formset,
        # Add other formsets...
        'profile': profile # Pass profile object for accessing attributes in template
    }
    # Render the main builder page template
    return render(request, 'resumes/builder_page.html', context)


# --- Resume Preview View ---
@login_required # Requires user to be logged in
def resume_preview(request):
    """
    Displays the saved resume data for the logged-in user in a formatted layout.
    """
    try:
        # Get the profile and related data for the logged-in user
        profile = UserProfile.objects.get(user=request.user)
        # Fetch related objects, ordering them as desired for the resume
        experience = profile.experience.order_by('-start_date')
        education = profile.education.order_by('-graduation_date')
        skills = profile.skills.order_by('name')
        certifications=profile.certifications.order_by('name')
        # Fetch other related data (Certifications, References) if implemented

        context = {
            'profile': profile,
            'experience': experience,
            'education': education,
            'skills': skills,
            'certifications':certifications,
            # Add other data (certifications, references) to context if needed
        }
        # Render the specific preview template
        return render(request, 'resumes/resume_preview.html', context)

    except UserProfile.DoesNotExist:
        # Handle case where user somehow doesn't have a profile yet
        messages.warning(request, "Please complete your profile before previewing.")
        return redirect('resume_builder') # Redirect to builder page
    except Exception as e:
        # Catch any other unexpected errors during data fetching
        logger.error(f"Error generating preview for user {request.user.username}: {e}", exc_info=True)
        messages.error(request, "An error occurred while generating the resume preview.")
        return redirect('resume_builder') # Redirect back to builder


# --- Job Description Analysis View ---
@login_required # Requires user to be logged in
def analyze_job_description(request):
    """
    Analyzes a pasted job description against the logged-in user's skills.
    """
    try:
        profile = UserProfile.objects.get(user=request.user)
    except UserProfile.DoesNotExist:
        messages.warning(request, "Please complete your profile before analyzing jobs.")
        return redirect('resume_builder')
    except Exception as e:
        logger.error(f"Error getting profile for analyze_job for user {request.user.username}: {e}", exc_info=True)
        messages.error(request, "An error occurred accessing your profile.")
        return redirect('resume_builder')

    job_keywords = []
    matching_skills = []
    missing_skills = []
    matching_certifications = []
    missing_certifications = []
    form = JobDescriptionForm() # Initialize for GET

    if request.method == 'POST':
        form = JobDescriptionForm(request.POST)
        if form.is_valid():
            job_desc_text = form.cleaned_data['job_description']
            logger.info(f"Analyzing job description for user {request.user.username}")

            job_keywords = extract_keywords_from_text(job_desc_text)
            user_skills = profile.skills.all()
            matching_skills, missing_skills = find_matching_skills(job_keywords, user_skills)

            user_certifications = profile.certifications.all()
            matching_certifications, missing_certifications = find_matching_skills(job_keywords, user_certifications)

            messages.success(request, f"Analysis complete. Found {len(job_keywords)} potential keywords.")
        else:
            messages.error(request, "There was an error with the form submission.")

    context = {
        'form': form,
        'job_keywords': job_keywords,
        'matching_skills': matching_skills,
        'missing_skills': missing_skills,
        'matching_certifications': matching_certifications,
        'missing_certifications': missing_certifications,
    }
    # Ensure template exists: templates/resumes/analyze_job.html
    return render(request, 'resumes/analyze_job.html', context)