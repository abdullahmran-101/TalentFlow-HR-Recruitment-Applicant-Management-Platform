"""Email composer for HR: starting-point wording per situation, saved as editable drafts, honest delivery status."""
import logging

from django.conf import settings
from django.core.mail import EmailMessage
from django.urls import reverse
from django.utils import timezone

from . import ai
from .models import EmailRecord

logger = logging.getLogger(__name__)
K = EmailRecord.Kind

SIGN_OFF = "Best regards,\nHexaClicks Recruitment Team"

TEMPLATES = {
    K.ACKNOWLEDGEMENT: ("Application Received \u2013 HexaClicks",
        "Dear {name},\n\nThank you for applying for the {position} position at HexaClicks. We have received your application "
        "and our recruitment team will review it.\n\nYour reference number is {reference}. You can follow your application at {track_url}.\n\n{sign}"),
    K.SHORTLISTED: ("Your application has moved forward \u2013 HexaClicks",
        "Dear {name},\n\nThank you for your interest in the {position} role. We have reviewed your application ({reference}) "
        "and would like to keep you in consideration for the next stage.\n\nA member of our team will contact you shortly with details.\n\n{sign}"),
    K.INTERVIEW: ("Interview invitation \u2013 {position} at HexaClicks",
        "Dear {name},\n\nWe would like to invite you to an interview for the {position} role (reference {reference}).\n\n"
        "Proposed date and time: [add date and time]\nFormat: [on-site / video call]\nLocation or link: [add details]\n\n"
        "Please reply to confirm that this works for you, or suggest another time.\n\n{sign}"),
    K.REJECTED: ("Update on your application \u2013 HexaClicks",
        "Dear {name},\n\nThank you for the time you put into applying for the {position} role (reference {reference}). "
        "After careful review we will not be moving forward with your application at this time.\n\n"
        "We appreciate your interest in HexaClicks and encourage you to apply again for future openings.\n\n{sign}"),
    K.CUSTOM: ("Regarding your application \u2013 HexaClicks",
        "Dear {name},\n\n[Write your message here]\n\nYour application reference: {reference}.\n\n{sign}"),
}

# What a given status suggests as the next email (a suggestion only, HR chooses).
SUGGESTED = {"received": K.ACKNOWLEDGEMENT, "under_review": K.CUSTOM, "shortlisted": K.SHORTLISTED,
             "interview_scheduled": K.INTERVIEW, "rejected": K.REJECTED, "hired": K.CUSTOM}


def render_template(kind, application):
    subject, body = TEMPLATES.get(kind, TEMPLATES[K.CUSTOM])
    ctx = dict(name=application.full_name, position=application.position, reference=application.application_reference,
               track_url=f"{settings.SITE_URL}{reverse('track')}", sign=SIGN_OFF)
    return subject.format(**ctx), body.format(**ctx)


def save_draft(application, kind, subject, body, user=None, source="template", record=None):
    if record is None:
        record = EmailRecord(application=application, created_by=user if getattr(user, "is_authenticated", False) else None)
    record.kind, record.subject, record.body = kind, subject.strip()[:200], body.strip()
    record.source = source
    if record.status != EmailRecord.Status.SENT:
        record.status, record.error = EmailRecord.Status.DRAFT, ""
    record.save()
    return record


def send_record(record):
    """Hand the email to the configured backend. Returns True only when it was really delivered."""
    try:
        EmailMessage(subject=record.subject, body=record.body, from_email=settings.DEFAULT_FROM_EMAIL,
                     to=[record.application.email]).send(fail_silently=False)
    except Exception as exc:
        logger.exception("Email %s failed for %s", record.pk, record.application.application_reference)
        record.status, record.error = EmailRecord.Status.FAILED, f"{exc.__class__.__name__}: {exc}"[:500]
        record.save(update_fields=["status", "error"])
        return False
    if settings.REAL_EMAIL_DELIVERY:
        record.status, record.sent_at = EmailRecord.Status.SENT, timezone.now()
    else:
        record.status = EmailRecord.Status.DRAFT  # console/locmem: printed, never delivered
    record.error = ""
    record.save(update_fields=["status", "sent_at", "error"])
    return record.status == EmailRecord.Status.SENT


def polish(application, body):
    """AI rewording of HR's own draft. Returns new text or None (caller keeps HR's text)."""
    return ai.polish_body(application, body)
