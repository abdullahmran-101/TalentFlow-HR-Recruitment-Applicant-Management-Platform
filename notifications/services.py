"""Acknowledgement and HR-notification services.

Rules followed here:
* Failures are recorded on the record and never raised to the candidate-facing flow.
* "sent" is only recorded when a real delivery backend (SMTP) accepted the message.
  With the console backend the email is printed and the status stays "draft".
"""
import logging

from django.conf import settings
from django.core.mail import EmailMessage
from django.template.loader import render_to_string
from django.urls import reverse
from django.utils import timezone
from django.utils.timezone import localtime

from . import ai
from .models import Notification

logger = logging.getLogger(__name__)
ACK_SUBJECT = "Application Received \u2013 HexaClicks"


def _abs(path):
    return f"{settings.SITE_URL}{path}"


def render_acknowledgement(application):
    body = render_to_string(
        "notifications/acknowledgement.txt",
        {"application": application, "track_url": _abs(reverse("track"))},
    ).strip()
    return ACK_SUBJECT, body


def prepare_acknowledgement(application, use_ai=False):
    """Create/refresh the acknowledgement draft. Never sends. Falls back to the template when AI is off/fails."""
    Status = type(application).AckStatus
    subject, body = render_acknowledgement(application)
    source = "template"
    if use_ai:
        ai_body = ai.generate_ai_body(application)
        if ai_body:
            body, source = ai_body, "ai"
    application.acknowledgement_subject = subject
    application.acknowledgement_body = body
    application.acknowledgement_source = source
    if application.acknowledgement_status != Status.SENT:
        application.acknowledgement_status = Status.DRAFT
        application.acknowledgement_error = ""
    application.save(update_fields=[
        "acknowledgement_subject", "acknowledgement_body", "acknowledgement_source",
        "acknowledgement_status", "acknowledgement_error", "updated_at"])
    return application


def send_acknowledgement(application):
    """Hand the acknowledgement to the configured email backend. Returns True only if it was really delivered."""
    Status = type(application).AckStatus
    if not application.acknowledgement_body:
        prepare_acknowledgement(application)
    try:
        EmailMessage(
            subject=application.acknowledgement_subject,
            body=application.acknowledgement_body,
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=[application.email],
        ).send(fail_silently=False)
    except Exception as exc:
        logger.exception("Acknowledgement email failed for %s", application.application_reference)
        application.acknowledgement_status = Status.FAILED
        application.acknowledgement_error = f"{exc.__class__.__name__}: {exc}"[:500]
        application.save(update_fields=["acknowledgement_status", "acknowledgement_error", "updated_at"])
        return False

    if settings.REAL_EMAIL_DELIVERY:
        application.acknowledgement_status = Status.SENT
        application.acknowledgement_sent_at = timezone.now()
    else:  # console/locmem/file backends: generated and printed only
        application.acknowledgement_status = Status.DRAFT
    application.acknowledgement_error = ""
    application.save(update_fields=["acknowledgement_status", "acknowledgement_error", "acknowledgement_sent_at", "updated_at"])
    return application.acknowledgement_status == Status.SENT


def notify_hr_new_application(application):
    """Always create a dashboard notification; additionally email HR if an address is configured."""
    review_url = _abs(reverse("hr_application_detail", args=[application.pk]))
    submitted_at = localtime(application.created_at).strftime("%d %b %Y, %H:%M")
    notification = Notification.objects.create(
        application=application,
        message=f"{application.full_name} applied for {application.position} ({application.application_reference})",
    )
    if not settings.HR_NOTIFICATION_EMAIL:
        return notification
    body = render_to_string("notifications/hr_notification.txt", {
        "application": application, "submitted_at": submitted_at, "review_url": review_url}).strip()
    try:
        EmailMessage(
            subject=f"New application: {application.position} ({application.application_reference})",
            body=body, from_email=settings.DEFAULT_FROM_EMAIL, to=[settings.HR_NOTIFICATION_EMAIL],
        ).send(fail_silently=False)
        if settings.REAL_EMAIL_DELIVERY:
            notification.delivery_status = Notification.Delivery.SENT
    except Exception as exc:
        logger.exception("HR notification email failed for %s", application.application_reference)
        notification.delivery_status = Notification.Delivery.FAILED
        notification.delivery_error = f"{exc.__class__.__name__}: {exc}"[:500]
    notification.save(update_fields=["delivery_status", "delivery_error"])
    return notification
