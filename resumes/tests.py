import io
import shutil
import tempfile

from django.contrib.auth.models import User
from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from PIL import Image

from .models import UserProfile
from .nlp_utils import compare_with_job, find_skills

MEDIA = tempfile.mkdtemp()


def image(kind='PNG'):
    data = io.BytesIO()
    Image.new('RGB', (20, 20), 'red').save(data, kind)
    return SimpleUploadedFile(f'me.{kind.lower()}', data.getvalue(), content_type=f'image/{kind.lower()}')


def builder_data(**changes):
    data = {'profile-full_name': 'Asha Rao', 'profile-email': 'asha@example.com', 'profile-summary': 'I build web apps.'}
    for name in ('experience', 'education', 'skill', 'certification'):
        data.update({f'{name}-TOTAL_FORMS': 1, f'{name}-INITIAL_FORMS': 0, f'{name}-MIN_NUM_FORMS': 0, f'{name}-MAX_NUM_FORMS': 40})
    data.update({'experience-0-job_title': 'Intern', 'experience-0-company': 'Acme', 'experience-0-start_date': '2025-01-01',
                 'experience-0-end_date': '2025-06-01', 'experience-0-description': '- Built a page\n\n* Used Docker', 'skill-0-name': 'Python'})
    data.update(changes)
    return data


@override_settings(MEDIA_ROOT=MEDIA, STORAGES={
    'default': {'BACKEND': 'django.core.files.storage.FileSystemStorage'},
    'staticfiles': {'BACKEND': 'django.contrib.staticfiles.storage.StaticFilesStorage'}}, SECURE_SSL_REDIRECT=False,
    PASSWORD_HASHERS=['django.contrib.auth.hashers.MD5PasswordHasher'])
class SiteTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(MEDIA, ignore_errors=True)
        super().tearDownClass()

    def setUp(self):
        cache.clear()
        self.user = User.objects.create_user('asha', password='a-long-password-1')
        self.other = User.objects.create_user('ben', password='a-long-password-2')

    def test_private_pages_need_sign_in(self):
        for name in ('resume_builder', 'resume_preview', 'analyze_job', 'profile_photo'):
            self.assertRedirects(self.client.get(reverse(name)), f"{reverse('login')}?next={reverse(name)}")

    def test_sign_up_signs_in_and_refuses_taken_names(self):
        data = {'username': 'chitra', 'password1': 'a-long-password-3', 'password2': 'a-long-password-3'}
        self.assertRedirects(self.client.post(reverse('signup'), data), reverse('resume_builder'))
        self.client.post(reverse('logout'))
        response = self.client.post(reverse('signup'), {**data, 'username': 'CHITRA'})
        self.assertContains(response, 'username')
        self.assertEqual(User.objects.filter(username__iexact='chitra').count(), 1)

    def test_weak_password_is_refused(self):
        self.client.post(reverse('signup'), {'username': 'dev', 'password1': '12345678', 'password2': '12345678'})
        self.assertFalse(User.objects.filter(username='dev').exists())

    def test_password_guessing_is_stopped(self):
        for _ in range(10):
            self.client.post(reverse('login'), {'username': 'asha', 'password': 'wrong'})
        response = self.client.post(reverse('login'), {'username': 'Asha', 'password': 'a-long-password-1'})
        self.assertEqual(response.status_code, 429)
        self.assertEqual(self.client.post(reverse('login'), {'username': 'ben', 'password': 'a-long-password-2'}).status_code, 302)

    def test_sign_out_needs_a_post(self):
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(reverse('logout')).status_code, 405)
        self.assertRedirects(self.client.post(reverse('logout')), '/')

    def test_save_edit_and_delete(self):
        self.client.force_login(self.user)
        data = builder_data(**{'certification-0-name': 'AWS Cloud Practitioner'})
        self.assertRedirects(self.client.post(reverse('resume_builder'), data), reverse('resume_preview'))
        profile = self.user.userprofile
        self.assertEqual(profile.certifications.count(), 1)
        self.assertEqual(profile.experience.get().lines(), ['Built a page', 'Used Docker'])
        skill = profile.skills.get()
        data.update({'skill-INITIAL_FORMS': 1, 'skill-0-id': skill.id, 'skill-0-profile': profile.id, 'skill-0-DELETE': 'on',
                     'experience-TOTAL_FORMS': 0, 'certification-TOTAL_FORMS': 0})
        self.client.post(reverse('resume_builder'), data)
        self.assertEqual(profile.skills.count(), 0)
        self.assertEqual(profile.experience.count(), 1)

    def test_bad_dates_save_nothing(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse('resume_builder'), builder_data(**{'experience-0-end_date': '2024-01-01'}))
        self.assertContains(response, 'before the start date', status_code=422)
        self.assertEqual(self.user.userprofile.skills.count(), 0)
        self.assertEqual(UserProfile.objects.get(user=self.user).full_name, '')

    def test_people_cannot_edit_each_other(self):
        theirs = UserProfile.objects.create(user=self.other).skills.create(name='Secret')
        self.client.force_login(self.user)
        self.client.post(reverse('resume_builder'), builder_data(**{
            'skill-INITIAL_FORMS': 1, 'skill-0-id': theirs.id, 'skill-0-profile': theirs.profile_id, 'skill-0-name': 'Changed'}))
        theirs.refresh_from_db()
        self.assertEqual(theirs.name, 'Secret')

    def test_typed_html_stays_text(self):
        self.client.force_login(self.user)
        self.client.post(reverse('resume_builder'), builder_data(**{'profile-full_name': '<script>alert(1)</script>'}))
        self.assertNotContains(self.client.get(reverse('resume_preview')), '<script>alert(1)')

    def test_script_links_are_refused(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse('resume_builder'), builder_data(**{'profile-linkedin_url': 'javascript:alert(1)'}))
        self.assertEqual(response.status_code, 422)

    def test_photo_is_private_and_checked(self):
        self.client.force_login(self.user)
        self.assertEqual(self.client.post(reverse('resume_builder'), builder_data(**{'profile-profile_pic': image()})).status_code, 302)
        photo = self.client.get(reverse('profile_photo'))
        self.assertEqual(photo['Content-Type'], 'image/png')
        photo.close()
        fake = SimpleUploadedFile('me.png', b'<svg onload=alert(1)>', content_type='image/png')
        self.assertEqual(self.client.post(reverse('resume_builder'), builder_data(**{'profile-profile_pic': fake})).status_code, 422)
        self.assertEqual(self.client.post(reverse('resume_builder'), builder_data(**{'profile-profile_pic': image('BMP')})).status_code, 422)
        self.client.force_login(self.other)
        self.assertEqual(self.client.get(reverse('profile_photo')).status_code, 404)

    def test_job_check_page(self):
        self.client.force_login(self.user)
        self.assertRedirects(self.client.get(reverse('analyze_job')), reverse('resume_builder'))
        self.client.post(reverse('resume_builder'), builder_data())
        response = self.client.post(reverse('analyze_job'), {'job_description': 'We need Python, Docker and Kubernetes.'})
        self.assertEqual(response.context['result']['have'], ['Python'])
        self.assertEqual(response.context['result']['mentioned'], ['Docker'])
        self.assertEqual(response.context['result']['missing'], ['Kubernetes'])
        self.assertContains(response, '33%')

    def test_health(self):
        self.assertEqual(self.client.get('/health').json(), {'status': 'ok', 'database': 'ready'})


class SkillTests(TestCase):
    def test_finds_other_spellings(self):
        self.assertEqual(find_skills('Postgres, k8s, RESTful APIs and React.js'), ['PostgreSQL', 'Kubernetes', 'REST APIs', 'React'])

    def test_similar_names_stay_apart(self):
        self.assertEqual(find_skills('JavaScript only'), ['JavaScript'])
        self.assertEqual(find_skills('C++ and C#'), ['C++', 'C#'])
        self.assertEqual(find_skills('Node.js.'), ['Node.js'])

    def test_common_words_are_not_skills(self):
        self.assertEqual(find_skills('You will go and express ideas, react fast, and take a rest in spring.'), [])

    def test_own_words_and_empty_text(self):
        self.assertEqual(compare_with_job('We use Zettelkasten daily', ['Zettelkasten'])['have'], ['Zettelkasten'])
        self.assertEqual(compare_with_job('Hello there', ['Python'])['total'], 0)

    def test_percent_counts_each_skill_once(self):
        result = compare_with_job('REST API, RESTful services, Python', ['rest apis'])
        self.assertEqual((result['total'], result['percent']), (2, 50))
