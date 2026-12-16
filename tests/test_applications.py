from django.contrib.auth import get_user_model
from django.urls import reverse

from notifications.models import Notification
from recruitment.models import CandidateApplication as App

from .helpers import BaseTest


class SuccessfulApplication(BaseTest):  # Test Case 1
    def test_valid_application_end_to_end(self):
        resp = self.client.post(reverse("apply"), self.payload())
        app = App.objects.get()
        self.assertRedirects(resp, reverse("application_success", args=[app.application_reference]))
        self.assertRegex(app.application_reference, r"^HC-\d{4}-0001$")
        self.assertEqual(app.application_status, App.Status.RECEIVED)
        self.assertEqual(app.acknowledgement_status, App.AckStatus.DRAFT)  # locmem backend => draft, never "sent"
        self.assertIn(app.application_reference, app.acknowledgement_body)
        self.assertEqual(Notification.objects.filter(application=app).count(), 1)
        hr = get_user_model().objects.create_user("hr", password="x", is_staff=True)
        self.client.force_login(hr)
        self.assertContains(self.client.get(reverse("hr_dashboard")), app.application_reference)

    def test_references_are_unique_and_sequential(self):
        self.client.post(reverse("apply"), self.payload())
        self.client.post(reverse("apply"), self.payload(email="second@example.com"))
        refs = list(App.objects.order_by("id").values_list("application_reference", flat=True))
        self.assertEqual(len(set(refs)), 2)
        self.assertTrue(refs[0].endswith("0001") and refs[1].endswith("0002"))

    def test_api_submission_returns_201_and_reference(self):
        resp = self.client.post("/api/applications/", self.payload(), content_type="application/json")
        self.assertEqual(resp.status_code, 201)
        self.assertTrue(resp.json()["application_reference"].startswith("HC-"))
        self.assertNotIn("email", resp.json())  # no personal data echoed back


class InvalidApplication(BaseTest):  # Test Case 2
    def test_missing_name_and_bad_email_rejected(self):
        resp = self.client.post(reverse("apply"), self.payload(full_name="", email="not-an-email"))
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(App.objects.count(), 0)
        self.assertContains(resp, "Enter a valid email address")
        self.assertContains(resp, "This field is required")

    def test_bad_phone_position_consent_and_short_intro(self):
        resp = self.client.post(reverse("apply"), self.payload(phone="abc", position="CEO", introduction="short"))
        self.assertEqual(App.objects.count(), 0)
        self.assertContains(resp, "valid phone number")
        self.assertContains(resp, "listed positions")
        data = self.payload(); del data["consent"]
        self.client.post(reverse("apply"), data)
        self.assertEqual(App.objects.count(), 0)

    def test_api_validation_returns_400_with_field_errors(self):
        resp = self.client.post("/api/applications/", self.payload(email="bad", consent=False), content_type="application/json")
        self.assertEqual(resp.status_code, 400)
        self.assertIn("email", resp.json()); self.assertIn("consent", resp.json())
        self.assertEqual(App.objects.count(), 0)


class DuplicateApplication(BaseTest):  # Test Case 3
    def test_same_email_and_position_is_blocked(self):
        self.client.post(reverse("apply"), self.payload())
        resp = self.client.post(reverse("apply"), self.payload(email="TEST.Candidate@Example.com"))  # case-insensitive
        self.assertEqual(App.objects.count(), 1)
        self.assertContains(resp, "already have an active application")

    def test_api_returns_409(self):
        self.client.post("/api/applications/", self.payload(), content_type="application/json")
        resp = self.client.post("/api/applications/", self.payload(), content_type="application/json")
        self.assertEqual(resp.status_code, 409)
        self.assertEqual(App.objects.count(), 1)

    def test_same_email_may_apply_for_a_different_position(self):
        self.client.post(reverse("apply"), self.payload())
        self.client.post(reverse("apply"), self.payload(position="QA Engineer"))
        self.assertEqual(App.objects.count(), 2)


class StatusUpdate(BaseTest):  # Test Case 4
    def setUp(self):
        super().setUp()
        self.hr = get_user_model().objects.create_user("hr", password="x", is_staff=True)
        self.client.post(reverse("apply"), self.payload())
        self.app = App.objects.get()

    def test_received_to_shortlisted_via_api(self):
        before = self.app.updated_at
        self.client.force_login(self.hr)
        resp = self.client.patch(f"/api/applications/{self.app.pk}/status/", {"status": "shortlisted", "note": "Strong fit"},
                                 content_type="application/json")
        self.assertEqual(resp.status_code, 200)
        self.app.refresh_from_db()
        self.assertEqual(self.app.application_status, "shortlisted")
        self.assertGreater(self.app.updated_at, before)
        change = self.app.status_changes.first()
        self.assertEqual((change.from_status, change.to_status, change.changed_by), ("received", "shortlisted", self.hr))
        self.assertContains(self.client.get(reverse("hr_dashboard")), "Shortlisted")

    def test_status_update_from_detail_page(self):
        self.client.force_login(self.hr)
        self.client.post(reverse("hr_application_detail", args=[self.app.pk]), {"action": "status", "status": "under_review", "note": ""})
        self.app.refresh_from_db()
        self.assertEqual(self.app.application_status, "under_review")

    def test_invalid_transitions_rejected(self):
        self.client.force_login(self.hr)
        url = f"/api/applications/{self.app.pk}/status/"
        self.assertEqual(self.client.patch(url, {"status": "hired"}, content_type="application/json").status_code, 400)
        self.assertEqual(self.client.patch(url, {"status": "nonsense"}, content_type="application/json").status_code, 400)
        self.client.patch(url, {"status": "rejected"}, content_type="application/json")
        self.assertEqual(self.client.patch(url, {"status": "under_review"}, content_type="application/json").status_code, 400)

    def test_rejected_candidate_can_reapply(self):
        self.client.force_login(self.hr)
        self.client.patch(f"/api/applications/{self.app.pk}/status/", {"status": "rejected"}, content_type="application/json")
        self.client.post(reverse("apply"), self.payload())
        self.assertEqual(App.objects.count(), 2)

    def test_search_and_filters(self):
        self.client.post(reverse("apply"), self.payload(full_name="Zed Other", email="zed@example.com", position="QA Engineer"))
        self.client.force_login(self.hr)
        self.assertEqual(len(self.client.get("/api/applications/?q=zed").json()), 1)
        self.assertEqual(len(self.client.get("/api/applications/?position=QA%20Engineer").json()), 1)
        self.assertEqual(len(self.client.get("/api/applications/?status=received").json()), 2)
        self.assertEqual(len(self.client.get("/api/applications/?status=hired").json()), 0)
