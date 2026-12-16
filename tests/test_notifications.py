from unittest import mock

from django.core import mail
from django.core.mail.backends.base import BaseEmailBackend
from django.test import override_settings
from django.urls import reverse

from notifications import ai
from notifications.models import Notification
from recruitment.models import CandidateApplication as App

from .helpers import BaseTest


class FailingBackend(BaseEmailBackend):
    def send_messages(self, messages):
        raise ConnectionRefusedError("SMTP server unavailable")


@override_settings(EMAIL_BACKEND="tests.test_notifications.FailingBackend", REAL_EMAIL_DELIVERY=True,
                   HR_NOTIFICATION_EMAIL="hr-test@example.com")
class EmailFailure(BaseTest):  # Test Case 5
    def test_application_survives_email_failure(self):
        resp = self.client.post(reverse("apply"), self.payload())
        app = App.objects.get()
        self.assertRedirects(resp, reverse("application_success", args=[app.application_reference]))
        self.assertEqual(app.acknowledgement_status, App.AckStatus.FAILED)
        self.assertIn("SMTP server unavailable", app.acknowledgement_error)
        n = Notification.objects.get()
        self.assertEqual(n.delivery_status, Notification.Delivery.FAILED)  # dashboard notification still created
        self.assertIn("unavailable", n.delivery_error)
        self.assertContains(self.client.get(resp.url), "could not send the acknowledgement")

    def test_unexpected_exception_in_ack_step_does_not_lose_application(self):
        with mock.patch("notifications.services.prepare_acknowledgement", side_effect=RuntimeError("boom")):
            self.client.post(reverse("apply"), self.payload())
        app = App.objects.get()
        self.assertEqual(app.acknowledgement_status, App.AckStatus.FAILED)
        self.assertEqual(Notification.objects.count(), 1)


class DeliveryHonesty(BaseTest):
    def test_console_style_backend_never_reports_sent(self):
        self.client.post(reverse("apply"), self.payload())
        app = App.objects.get()
        self.assertEqual(app.acknowledgement_status, "draft")
        self.assertIsNone(app.acknowledgement_sent_at)
        self.assertEqual(len(mail.outbox), 1)  # message was handed to the (non-delivering) backend

    @override_settings(REAL_EMAIL_DELIVERY=True)
    def test_real_backend_marks_sent_only_after_accepted(self):
        self.client.post(reverse("apply"), self.payload())
        app = App.objects.get()
        self.assertEqual(app.acknowledgement_status, "sent")
        self.assertIsNotNone(app.acknowledgement_sent_at)
        self.assertEqual(mail.outbox[0].to, [app.email])
        self.assertEqual(mail.outbox[0].subject, "Application Received \u2013 HexaClicks")


class HRNotification(BaseTest):
    def test_dashboard_notification_without_hr_email(self):
        self.client.post(reverse("apply"), self.payload())
        n = Notification.objects.get()
        self.assertEqual(n.delivery_status, "generated")
        self.assertEqual([m.to for m in mail.outbox], [["test.candidate@example.com"]])  # no HR email was invented

    @override_settings(HR_NOTIFICATION_EMAIL="hr-test@example.com")
    def test_hr_email_contains_reference_and_review_link(self):
        self.client.post(reverse("apply"), self.payload())
        msg = [m for m in mail.outbox if m.to == ["hr-test@example.com"]][0]
        app = App.objects.get()
        self.assertIn(app.application_reference, msg.body)
        self.assertIn(f"/hr/applications/{app.pk}/", msg.body)
        self.assertEqual(Notification.objects.get().delivery_status, "generated")  # console/locmem => not "sent"


class AIFallback(BaseTest):
    @override_settings(GROQ_API_KEY="")
    def test_no_key_uses_template(self):
        self.client.post(reverse("apply"), self.payload())
        self.assertIsNone(ai.generate_ai_body(App.objects.get()))

    @override_settings(GROQ_API_KEY="test-key")
    def test_api_error_falls_back_to_template(self):
        self.client.post(reverse("apply"), self.payload())
        app = App.objects.get()
        with mock.patch("notifications.ai.requests.post", side_effect=TimeoutError):
            from notifications.services import prepare_acknowledgement
            prepare_acknowledgement(app, use_ai=True)
        self.assertEqual(app.acknowledgement_source, "template")

    @override_settings(GROQ_API_KEY="test-key")
    def test_ai_output_with_decisions_or_missing_reference_is_discarded(self):
        self.client.post(reverse("apply"), self.payload())
        app = App.objects.get()
        bad = {"choices": [{"message": {"content": f"Dear Test, you are shortlisted! {app.application_reference}"}}]}
        with mock.patch("notifications.ai.requests.post") as post:
            post.return_value.json.return_value = bad
            post.return_value.raise_for_status.return_value = None
            self.assertIsNone(ai.generate_ai_body(app))
            post.return_value.json.return_value = {"choices": [{"message": {"content": "Dear Test, thanks for applying."}}]}
            self.assertIsNone(ai.generate_ai_body(app))  # reference number missing

    @override_settings(GROQ_API_KEY="test-key")
    def test_valid_ai_output_used_and_only_minimal_data_sent(self):
        self.client.post(reverse("apply"), self.payload())
        app = App.objects.get()
        good = f"Dear Test Candidate,\nThank you for applying. Your reference is {app.application_reference}.\nBest regards,\nHexaClicks Recruitment Team"
        with mock.patch("notifications.ai.requests.post") as post:
            post.return_value.json.return_value = {"choices": [{"message": {"content": good}}]}
            post.return_value.raise_for_status.return_value = None
            self.assertEqual(ai.generate_ai_body(app), good)
            sent = str(post.call_args.kwargs["json"])
        self.assertNotIn(app.email, sent); self.assertNotIn(app.skills, sent); self.assertNotIn(app.introduction, sent)
