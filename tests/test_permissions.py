from django.contrib.auth import get_user_model
from django.urls import reverse

from recruitment.models import CandidateApplication as App

from .helpers import BaseTest

HR_URLS = ["hr_dashboard"]


class DashboardAccess(BaseTest):  # Test Case 6
    def setUp(self):
        super().setUp()
        self.client.post(reverse("apply"), self.payload())
        self.app = App.objects.get()

    def test_anonymous_redirected_to_login(self):
        for url in [reverse("hr_dashboard"), reverse("hr_application_detail", args=[self.app.pk]), reverse("hr_resume", args=[self.app.pk])]:
            resp = self.client.get(url)
            self.assertEqual(resp.status_code, 302)
            self.assertTrue(resp.url.startswith("/hr/login/"))

    def test_non_staff_user_denied(self):
        get_user_model().objects.create_user("candidate", password="x")
        self.client.login(username="candidate", password="x")
        self.assertEqual(self.client.get(reverse("hr_dashboard")).status_code, 403)

    def test_staff_can_access_and_login_works(self):
        get_user_model().objects.create_user("hr", password="pw-12345-test", is_staff=True)
        self.assertTrue(self.client.login(username="hr", password="pw-12345-test"))
        self.assertEqual(self.client.get(reverse("hr_dashboard")).status_code, 200)

    def test_status_post_requires_login(self):
        self.client.post(reverse("hr_application_detail", args=[self.app.pk]), {"action": "status", "status": "under_review"})
        self.app.refresh_from_db()
        self.assertEqual(self.app.application_status, "received")


class ApiAccess(BaseTest):
    def setUp(self):
        super().setUp()
        self.client.post(reverse("apply"), self.payload())
        self.app = App.objects.get()

    def test_hr_endpoints_reject_anonymous_and_non_staff(self):
        endpoints = [("get", "/api/applications/"), ("get", f"/api/applications/{self.app.pk}/"),
                     ("patch", f"/api/applications/{self.app.pk}/status/"),
                     ("post", f"/api/applications/{self.app.pk}/acknowledgement/"), ("get", "/api/notifications/")]
        for method, url in endpoints:
            self.assertIn(getattr(self.client, method)(url, content_type="application/json").status_code, (401, 403), url)
        get_user_model().objects.create_user("candidate", password="x")
        self.client.login(username="candidate", password="x")
        for method, url in endpoints:
            self.assertEqual(getattr(self.client, method)(url, content_type="application/json").status_code, 403, url)

    def test_candidate_tracking_is_limited_and_hides_internal_data(self):
        self.app.hr_notes = "SECRET internal note"; self.app.save()
        resp = self.client.get(f"/api/applications/track/{self.app.application_reference}/")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(set(resp.json()), {"application_reference", "position", "status", "submitted_on", "last_updated"})
        self.assertNotIn("SECRET", resp.content.decode())
        self.assertNotIn("test.candidate", resp.content.decode())
        self.assertEqual(self.client.get("/api/applications/track/HC-2026-9999/").status_code, 404)

    def test_hr_can_generate_acknowledgement_via_api(self):
        hr = get_user_model().objects.create_user("hr", password="x", is_staff=True)
        self.client.force_login(hr)
        resp = self.client.post(f"/api/applications/{self.app.pk}/acknowledgement/", {"send": True}, content_type="application/json")
        self.assertEqual(resp.status_code, 200)
        self.assertFalse(resp.json()["delivered"])  # test backend is not a real delivery backend
        self.assertEqual(resp.json()["acknowledgement_status"], "draft")

    def test_hr_detail_includes_notes_and_history(self):
        hr = get_user_model().objects.create_user("hr", password="x", is_staff=True)
        self.client.force_login(hr)
        body = self.client.get(f"/api/applications/{self.app.pk}/").json()
        self.assertIn("hr_notes", body); self.assertEqual(len(body["status_history"]), 1)

    def test_resume_upload_validation(self):
        from django.core.files.uploadedfile import SimpleUploadedFile
        bad_type = SimpleUploadedFile("cv.exe", b"MZ....", content_type="application/octet-stream")
        fake_pdf = SimpleUploadedFile("cv.pdf", b"not really a pdf", content_type="application/pdf")
        too_big = SimpleUploadedFile("cv.pdf", b"%PDF" + b"0" * (2 * 1024 * 1024), content_type="application/pdf")
        good = SimpleUploadedFile("cv.pdf", b"%PDF-1.4 fictional", content_type="application/pdf")
        for i, f in enumerate([bad_type, fake_pdf, too_big]):
            resp = self.client.post(reverse("apply"), {**self.payload(email=f"r{i}@example.com"), "resume": f})
            self.assertEqual(resp.status_code, 200)
        self.assertEqual(App.objects.count(), 1)
        self.client.post(reverse("apply"), {**self.payload(email="good@example.com"), "resume": good})
        stored = App.objects.get(email="good@example.com")
        self.assertTrue(stored.resume.name.startswith("resumes/")); self.assertNotIn("cv", stored.resume.name)
        stored.resume.delete()
