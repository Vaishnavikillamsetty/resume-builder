import logging
import mimetypes

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.core.cache import cache
from django.db import connection, transaction
from django.forms import inlineformset_factory
from django.http import FileResponse, Http404, JsonResponse
from django.shortcuts import redirect, render
from django.views.decorators.http import require_GET

from .forms import (CertificationForm, EducationForm, ExperienceForm, JobDescriptionForm,
                    SignUpForm, SkillForm, UserProfileForm)
from .models import Certification, Education, Experience, Skill, UserProfile
from .nlp_utils import compare_with_job

logger = logging.getLogger(__name__)

MAX_ATTEMPTS = 10
WAIT_SECONDS = 15 * 60


def formset(model, form):
    return inlineformset_factory(UserProfile, model, form=form, extra=1, max_num=40,
                                 absolute_max=60, validate_max=True, can_delete=True)


SECTIONS = {
    'experience': formset(Experience, ExperienceForm),
    'education': formset(Education, EducationForm),
    'skill': formset(Skill, SkillForm),
    'certification': formset(Certification, CertificationForm),
}


def too_many(key):
    return cache.get(key, 0) >= MAX_ATTEMPTS


def count_attempt(key):
    cache.add(key, 0, WAIT_SECONDS)
    try:
        cache.incr(key)
    except ValueError:  # the entry expired between the two lines
        cache.set(key, 1, WAIT_SECONDS)


@require_GET
def health(request):
    try:
        connection.ensure_connection()
    except Exception:
        return JsonResponse({'status': 'ok', 'database': 'unavailable'})
    return JsonResponse({'status': 'ok', 'database': 'ready'})


@require_GET
def landing_view(request):
    return render(request, 'resumes/landing_page.html')


class LimitedLoginView(LoginView):
    """Signs people in, and stops password guessing after ten wrong tries on one account."""
    redirect_authenticated_user = True

    def key(self):
        return 'login:' + self.request.POST.get('username', '').strip().lower()[:150].encode().hex()

    def post(self, request, *args, **kwargs):
        if too_many(self.key()):
            form = self.get_form_class()(request)
            messages.error(request, 'Too many wrong passwords. Wait 15 minutes and try again.')
            return render(request, 'registration/login.html', {'form': form}, status=429)
        return super().post(request, *args, **kwargs)

    def form_invalid(self, form):
        count_attempt(self.key())
        return super().form_invalid(form)

    def form_valid(self, form):
        cache.delete(self.key())
        return super().form_valid(form)


def sign_up(request):
    if request.user.is_authenticated:
        return redirect('resume_builder')
    form = SignUpForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        login(request, user, backend='django.contrib.auth.backends.ModelBackend')
        return redirect('resume_builder')
    return render(request, 'registration/signup.html', {'form': form})


@login_required
def profile_edit(request):
    """Shows the builder, and saves every section together or not at all."""
    profile, _ = UserProfile.objects.get_or_create(user=request.user, defaults={
        'email': request.user.email, 'full_name': request.user.get_full_name()[:100]})
    posted = request.method == 'POST'
    data, files = (request.POST, request.FILES) if posted else (None, None)
    profile_form = UserProfileForm(data, files, instance=profile, prefix='profile')
    sections = {name: cls(data, instance=profile, prefix=name) for name, cls in SECTIONS.items()}

    if posted:
        checks = [profile_form.is_valid(), *[section.is_valid() for section in sections.values()]]
        if all(checks):
            with transaction.atomic():
                profile_form.save()
                for section in sections.values():
                    section.save()
            messages.success(request, 'Saved. This is how your resume prints.')
            return redirect('resume_preview')
        messages.error(request, 'Nothing was saved yet. Fix the fields marked below.')

    return render(request, 'resumes/builder_page.html',
                  {'profile_form': profile_form, **{f'{name}_formset': section for name, section in sections.items()}},
                  status=422 if posted else 200)


@login_required
@require_GET
def resume_preview(request):
    profile = UserProfile.objects.filter(user=request.user).first()
    if profile is None:
        messages.warning(request, 'Write your resume first, then preview it.')
        return redirect('resume_builder')
    return render(request, 'resumes/resume_preview.html', {
        'profile': profile,
        'experience': profile.experience.order_by('-start_date'),
        'education': profile.education.order_by('-graduation_date'),
        'skills': profile.skills.all(),
        'certifications': profile.certifications.all(),
    })


@login_required
@require_GET
def profile_photo(request):
    """Sends people their own photo only. Nobody else can open it."""
    profile = UserProfile.objects.filter(user=request.user).first()
    if not profile or not profile.profile_pic:
        raise Http404
    try:
        photo = profile.profile_pic.open('rb')
    except FileNotFoundError:
        raise Http404
    response = FileResponse(photo, content_type=mimetypes.guess_type(profile.profile_pic.name)[0] or 'image/jpeg')
    response['Cache-Control'] = 'private, max-age=300'
    return response


@login_required
def analyze_job_description(request):
    profile = UserProfile.objects.filter(user=request.user).first()
    if profile is None:
        messages.warning(request, 'Write your resume first, then check it against a job.')
        return redirect('resume_builder')
    form = JobDescriptionForm(request.POST or None)
    result = None
    if request.method == 'POST' and form.is_valid():
        own = [*profile.skills.values_list('name', flat=True), *profile.certifications.values_list('name', flat=True)]
        elsewhere = ' '.join([profile.summary, *profile.experience.values_list('description', flat=True),
                              *profile.experience.values_list('job_title', flat=True),
                              *profile.education.values_list('details', flat=True)])
        result = compare_with_job(form.cleaned_data['job_description'], own, elsewhere)
    return render(request, 'resumes/analyze_job.html', {'form': form, 'result': result})
