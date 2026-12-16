from django.core.cache import cache
from django.test import TestCase, override_settings

VALID = {
    "full_name": "Test Candidate", "email": "test.candidate@example.com", "phone": "+92 300 1234567",
    "city": "Lahore", "linkedin_url": "", "position": "Python / Django Developer", "experience": 3,
    "qualification": "bachelors", "skills": "Python, Django, SQL",
    "introduction": "I am a backend developer who enjoys building reliable web applications.",
    "cover_letter": "", "consent": "on",
}


@override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend", HR_NOTIFICATION_EMAIL="")
class BaseTest(TestCase):
    def setUp(self):
        cache.clear()  # reset API throttle counters

    def payload(self, **overrides):
        return {**VALID, **overrides}
