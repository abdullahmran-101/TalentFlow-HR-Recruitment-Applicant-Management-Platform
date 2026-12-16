"""Application workflow: validate -> store -> reference -> acknowledgement -> HR notification."""
import logging

from django.db import IntegrityError, transaction
from django.utils import timezone

from notifications import services as notify

from .scoring import apply_score

from .models import CandidateApplication as App, StatusChange

logger = logging.getLogger(__name__)
S = App.Status


class DuplicateApplication(Exception):
    """An active application already exists for this email and position."""


class InvalidTransition(Exception):
    pass


def find_duplicate(email, position):
    return (App.objects.filter(email=email.strip().lower(), position=position)
            .exclude(application_status__in=[S.REJECTED, S.HIRED]).first())


def generate_reference():
    prefix = f"HC-{timezone.localdate().year}-"
    last = (App.objects.filter(application_reference__startswith=prefix)
            .order_by("-application_reference").values_list("application_reference", flat=True).first())
    number = int(last.rsplit("-", 1)[1]) + 1 if last else 1
    return f"{prefix}{number:04d}"


def submit_application(data, resume=None):
    """Store a validated application and run the follow-up steps.

    Follow-up failures (email, notification) are recorded but never undo the stored application.
    """
    if find_duplicate(data["email"], data["position"]):
        raise DuplicateApplication
    application = None
    for _ in range(5):  # retry only on a reference collision
        try:
            with transaction.atomic():
                application = App(**data, consent_given=True, consent_at=timezone.now(),
                                  application_reference=generate_reference())
                if resume:
                    application.resume = resume
                application.save()
                StatusChange.objects.create(application=application, to_status=S.RECEIVED, note="Application submitted")
            break
        except IntegrityError:
            if find_duplicate(data["email"], data["position"]):
                raise DuplicateApplication
    if application is None or not application.pk:
        raise RuntimeError("Could not allocate an application reference.")
    try:
        apply_score(application)
    except Exception:
        logger.exception("Scoring failed for %s", application.application_reference)
    process_new_application(application)
    return application


def process_new_application(application):
    """Run post-submission steps independently so one failure cannot block the others."""
    try:
        notify.prepare_acknowledgement(application)
        notify.send_acknowledgement(application)
    except Exception:
        logger.exception("Acknowledgement step failed for %s", application.application_reference)
        App.objects.filter(pk=application.pk).update(
            acknowledgement_status=App.AckStatus.FAILED, acknowledgement_error="Unexpected error while preparing the acknowledgement.")
    try:
        notify.notify_hr_new_application(application)
    except Exception:
        logger.exception("HR notification step failed for %s", application.application_reference)
    application.refresh_from_db()


def change_status(application, new_status, user=None, note=""):
    """HR status change. Forward moves (including skipping stages) and rejection are allowed;
    Rejected/Hired are final; no moving backwards."""
    if new_status not in S.values:
        raise InvalidTransition("Unknown status.")
    current = application.application_status
    if new_status == current:
        raise InvalidTransition("The application already has this status.")
    if application.is_terminal:
        raise InvalidTransition(f"A {S(current).label.lower()} application cannot be changed.")
    order = [S.RECEIVED, S.UNDER_REVIEW, S.SHORTLISTED, S.INTERVIEW, S.HIRED]
    if new_status != S.REJECTED and order.index(new_status) < order.index(current):
        raise InvalidTransition("An application cannot move back to an earlier stage.")
    if new_status == S.HIRED and current != S.INTERVIEW:
        raise InvalidTransition("Only candidates at Interview Scheduled can be marked Hired.")
    with transaction.atomic():
        application.application_status = new_status
        application.save(update_fields=["application_status", "updated_at"])
        StatusChange.objects.create(application=application, from_status=current, to_status=new_status,
                                    changed_by=user if getattr(user, "is_authenticated", False) else None, note=note[:300])
    return application
