from django.db import models


class Notification(models.Model):
    class Delivery(models.TextChoices):
        GENERATED = "generated", "Generated (dashboard only)"
        SENT = "sent", "Email sent"
        FAILED = "failed", "Email failed"

    application = models.ForeignKey("recruitment.CandidateApplication", on_delete=models.CASCADE, related_name="notifications")
    message = models.CharField(max_length=300)
    is_read = models.BooleanField(default=False)
    delivery_status = models.CharField(max_length=10, choices=Delivery.choices, default=Delivery.GENERATED)
    delivery_error = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return self.message


class EmailRecord(models.Model):
    """An email HR drafted for an applicant. `sent` only ever means a real SMTP delivery accepted it."""

    class Kind(models.TextChoices):
        ACKNOWLEDGEMENT = "acknowledgement", "Acknowledgement"
        SHORTLISTED = "shortlisted", "Shortlisted"
        INTERVIEW = "interview", "Interview invitation"
        REJECTED = "rejected", "Application outcome"
        CUSTOM = "custom", "Custom message"

    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        SENT = "sent", "Sent"
        FAILED = "failed", "Failed"

    application = models.ForeignKey("recruitment.CandidateApplication", on_delete=models.CASCADE, related_name="emails")
    kind = models.CharField(max_length=20, choices=Kind.choices, default=Kind.CUSTOM)
    subject = models.CharField(max_length=200)
    body = models.TextField()
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.DRAFT)
    source = models.CharField(max_length=10, blank=True, help_text="template, ai or manual")
    error = models.TextField(blank=True)
    sent_at = models.DateTimeField(null=True, blank=True)
    created_by = models.ForeignKey("auth.User", null=True, blank=True, on_delete=models.SET_NULL)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]
