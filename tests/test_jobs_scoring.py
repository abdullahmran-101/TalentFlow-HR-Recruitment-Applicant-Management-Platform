from django.contrib.auth import get_user_model
from django.core import mail
from django.urls import reverse

from notifications.models import EmailRecord
from recruitment.models import CandidateApplication as App, Job
from recruitment.scoring import score_application

from .helpers import BaseTest


class JobsPages(BaseTest):
    def test_jobs_list_and_detail_show_descriptions(self):
        job = Job.objects.get(slug="qa-engineer")
        self.assertContains(self.client.get(reverse("jobs")), job.title)
        resp = self.client.get(reverse("job_detail", args=[job.slug]))
        self.assertContains(resp, job.description[:40])
        self.assertContains(resp, "Selenium")

    def test_closed_job_is_hidden_and_not_applyable(self):
        job = Job.objects.get(slug="qa-engineer")
        job.is_active = False
        job.save()
        self.assertEqual(self.client.get(reverse("job_detail", args=[job.slug])).status_code, 404)
        resp = self.client.post(reverse("apply"), self.payload(position="QA Engineer"))
        self.assertEqual(App.objects.count(), 0)
        self.assertContains(resp, "listed positions")


class Scoring(BaseTest):
    def test_application_is_scored_on_submit_with_breakdown(self):
        self.client.post(reverse("apply"), self.payload(skills="Python, Django, REST APIs, PostgreSQL, Git, Docker", experience=4))
        app = App.objects.get()
        self.assertEqual(app.match_score, 100)
        self.assertEqual(app.score_breakdown["skills"]["missing"], [])

    def test_weaker_candidate_scores_lower_and_lists_missing_skills(self):
        self.client.post(reverse("apply"), self.payload(skills="Python", experience=1, qualification="intermediate"))
        app = App.objects.get()
        self.assertLess(app.match_score, 50)
        self.assertIn("Django", app.score_breakdown["skills"]["missing"])
        self.assertEqual(app.score_band, "low")

    def test_general_application_has_no_score(self):
        self.client.post(reverse("apply"), self.payload(position="General application"))
        self.assertIsNone(App.objects.get().match_score)
        self.assertIsNone(score_application(App.objects.get(), None))


class HRViews(BaseTest):
    def setUp(self):
        super().setUp()
        self.hr = get_user_model().objects.create_user("hr", password="x", is_staff=True)
        self.client.post(reverse("apply"), self.payload(skills="Python", experience=1))
        self.app = App.objects.get()
        self.client.force_login(self.hr)

    def test_dashboard_shows_score_and_filters_by_band(self):
        self.assertContains(self.client.get(reverse("hr_dashboard")), "Match score")
        self.assertNotContains(self.client.get(reverse("hr_dashboard") + "?band=low"), "No applications match")
        self.assertContains(self.client.get(reverse("hr_dashboard") + "?band=high"), "No applications match")

    def test_detail_shows_breakdown_without_model_name(self):
        resp = self.client.get(reverse("hr_application_detail", args=[self.app.pk]))
        self.assertContains(resp, "Matched skills")
        self.assertNotContains(resp, "Llama")
        self.assertNotContains(resp, "Groq")

    def test_composer_saves_and_sends_honestly(self):
        url = reverse("hr_compose_email", args=[self.app.pk])
        self.assertNotContains(self.client.get(url), "Llama")
        before = len(mail.outbox)
        self.client.post(url, {"kind": "interview", "subject": "Interview", "body": "Dear Test, see you soon.", "action": "send"})
        rec = EmailRecord.objects.get()
        self.assertEqual(rec.status, EmailRecord.Status.DRAFT)  # test backend: never claimed as sent
        self.assertEqual(len(mail.outbox) - before, 1)

    def test_composer_requires_hr(self):
        self.client.logout()
        self.assertEqual(self.client.get(reverse("hr_compose_email", args=[self.app.pk])).status_code, 302)
