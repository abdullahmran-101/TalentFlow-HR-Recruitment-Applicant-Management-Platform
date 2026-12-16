"""Validators shared by the HTML form and the REST serializers (attached to model fields)."""
import re
from pathlib import Path

from django.conf import settings
from django.core.exceptions import ValidationError

PHONE_RE = re.compile(r"^\+?[0-9][0-9\s\-().]{5,20}$")
NAME_RE = re.compile(r"^[^\d<>@#$%^&*=+\[\]{}\\|/~`]+$")

# Leading bytes of each allowed resume type (content check, not just the extension)
MAGIC = {
    "pdf": (b"%PDF",),
    "docx": (b"PK\x03\x04",),
    "doc": (b"\xd0\xcf\x11\xe0",),
}


def validate_full_name(value):
    value = (value or "").strip()
    if len(value) < 2 or sum(c.isalpha() for c in value) < 2 or not NAME_RE.match(value):
        raise ValidationError("Enter your full name using letters only (no digits or symbols).")


def validate_phone(value):
    digits = re.sub(r"\D", "", value or "")
    if not PHONE_RE.match((value or "").strip()) or not 7 <= len(digits) <= 15:
        raise ValidationError("Enter a valid phone number, for example +92 300 1234567.")


def validate_linkedin(value):
    if value and "linkedin.com/" not in value.lower():
        raise ValidationError("Enter a LinkedIn profile link (linkedin.com/in/...).")


def validate_position(value):
    from .models import active_position_titles
    allowed = active_position_titles()
    if len(allowed) == 1:  # no jobs configured yet: fall back to the static list
        allowed = settings.POSITIONS
    if value not in allowed:
        raise ValidationError("Choose one of the listed positions.")


def validate_resume(upload):
    ext = Path(upload.name).suffix.lower().lstrip(".")
    if ext not in settings.RESUME_EXTENSIONS:
        raise ValidationError("Upload a PDF, DOC or DOCX file.")
    if upload.size > settings.RESUME_MAX_BYTES:
        raise ValidationError(f"The file is larger than {settings.RESUME_MAX_BYTES // (1024 * 1024)} MB.")
    head = upload.read(8)
    upload.seek(0)
    if not any(head.startswith(sig) for sig in MAGIC[ext]):
        raise ValidationError("The file content does not match its file type.")
