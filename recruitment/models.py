import uuid
from pathlib import Path

from django.conf import settings
from django.core.validators import MaxValueValidator, MinLengthValidator, MaxLengthValidator
from django.db import models
from django.db.models import Q
from django.utils import timezone

from . import validators as v


def resume_upload_path(instance, filename):
    """Store uploads under a random name so original filenames (which may hold personal data) are not kept."""
    ext = Path(filename).suffix.lower()
    return f"resumes/{timezone.now():%Y/%m}/{uuid.uuid4().hex}{ext}"


class Job(models.Model):
    class JobType(models.TextChoices):
        FULL_TIME = "full_time", "Full-time"
        PART_TIME = "part_time", "Part-time"
        CONTRACT = "contract", "Contract"
        INTERNSHIP = "internship", "Internship"

    title = models.CharField(max_length=80, unique=True)
    slug = models.SlugField(max_length=90, unique=True)
    department = models.CharField(max_length=60)
    location = models.CharField(max_length=80, default="Lahore, Pakistan")
    work_mode = models.CharField(max_length=30, default="On-site")
    job_type = models.CharField(max_length=12, choices=JobType.choices, default=JobType.FULL_TIME)
    summary = models.CharField(max_length=240)
    description = models.TextField()
    responsibilities = models.TextField(help_text="One per line.")
    requirements = models.TextField(help_text="One per line.")
    required_skills = models.TextField(help_text="Comma separated. Used for candidate scoring.")
    min_experience = models.PositiveSmallIntegerField(default=0)
    min_qualification = models.CharField(max_length=20, choices=[
        ("intermediate", "Intermediate / High school"), ("diploma", "Diploma / Associate degree"),
        ("bachelors", "Bachelor's degree"), ("masters", "Master's degree"), ("phd", "PhD")], default="bachelors")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["department", "title"]

    def __str__(self):
        return self.title

    @staticmethod
    def _lines(text):
        return [ln.strip(" -\u2022\t") for ln in (text or "").splitlines() if ln.strip()]

    @property
    def responsibilities_list(self):
        return self._lines(self.responsibilities)

    @property
    def requirements_list(self):
        return self._lines(self.requirements)

    @property
    def skills_list(self):
        return [x.strip() for x in self.required_skills.replace("\n", ",").split(",") if x.strip()]

    @property
    def application_count(self):
        return CandidateApplication.objects.filter(position=self.title).count()


def active_position_titles():
    """Titles candidates may apply for: active jobs, plus the General application option."""
    titles = list(Job.objects.filter(is_active=True).values_list("title", flat=True))
    return titles + ["General application"]


class CandidateApplication(models.Model):
    class Status(models.TextChoices):
        RECEIVED = "received", "Received"
        UNDER_REVIEW = "under_review", "Under Review"
        SHORTLISTED = "shortlisted", "Shortlisted"
        INTERVIEW = "interview_scheduled", "Interview Scheduled"
        REJECTED = "rejected", "Rejected"
        HIRED = "hired", "Hired"

    class AckStatus(models.TextChoices):
        PENDING = "pending", "Pending"
        DRAFT = "draft", "Draft (not delivered)"
        SENT = "sent", "Sent"
        FAILED = "failed", "Failed"

    class Qualification(models.TextChoices):
        INTERMEDIATE = "intermediate", "Intermediate / High school"
        DIPLOMA = "diploma", "Diploma / Associate degree"
        BACHELORS = "bachelors", "Bachelor's degree"
        MASTERS = "masters", "Master's degree"
        PHD = "phd", "PhD"
        OTHER = "other", "Other"

    application_reference = models.CharField(max_length=20, unique=True, editable=False)
    full_name = models.CharField(max_length=100, validators=[v.validate_full_name])
    email = models.EmailField()
    phone = models.CharField(max_length=25, validators=[v.validate_phone])
    city = models.CharField(max_length=80, validators=[MinLengthValidator(2)])
    linkedin_url = models.URLField(blank=True, validators=[v.validate_linkedin])

    position = models.CharField(max_length=80, validators=[v.validate_position])
    experience = models.PositiveSmallIntegerField("years of experience", validators=[MaxValueValidator(50)])
    qualification = models.CharField(max_length=20, choices=Qualification.choices)
    skills = models.TextField(validators=[MinLengthValidator(3), MaxLengthValidator(500)])
    introduction = models.TextField(validators=[MinLengthValidator(30), MaxLengthValidator(1000)])
    cover_letter = models.TextField(blank=True, validators=[MaxLengthValidator(3000)])
    resume = models.FileField(upload_to=resume_upload_path, blank=True, validators=[v.validate_resume])

    consent_given = models.BooleanField(default=False)
    consent_at = models.DateTimeField(null=True, blank=True)

    application_status = models.CharField(max_length=24, choices=Status.choices, default=Status.RECEIVED)
    hr_notes = models.TextField(blank=True, help_text="Internal only. Never shown to candidates.")

    # Transparent, rule-based match against the job applied for (0-100). Advisory only; HR decides.
    match_score = models.PositiveSmallIntegerField(null=True, blank=True)
    score_breakdown = models.JSONField(default=dict, blank=True)

    acknowledgement_status = models.CharField(max_length=10, choices=AckStatus.choices, default=AckStatus.PENDING)
    acknowledgement_subject = models.CharField(max_length=200, blank=True)
    acknowledgement_body = models.TextField(blank=True)
    acknowledgement_source = models.CharField(max_length=10, blank=True, help_text="template or ai")
    acknowledgement_error = models.TextField(blank=True)
    acknowledgement_sent_at = models.DateTimeField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        indexes = [models.Index(fields=["application_status"]), models.Index(fields=["position"]), models.Index(fields=["-match_score"])]
        constraints = [
            # One *active* application per email and position. Rejected/hired applications may be re-submitted.
            models.UniqueConstraint(
                fields=["email", "position"],
                condition=~Q(application_status__in=["rejected", "hired"]),
                name="unique_active_application_per_position",
            )
        ]

    TERMINAL = (Status.REJECTED, Status.HIRED)

    def save(self, *args, **kwargs):
        self.email = (self.email or "").strip().lower()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.application_reference} - {self.full_name}"

    @property
    def is_terminal(self):
        return self.application_status in self.TERMINAL

    @property
    def skills_list(self):
        return [s.strip() for s in self.skills.replace("\n", ",").split(",") if s.strip()]

    @property
    def score_band(self):
        if self.match_score is None:
            return "na"
        return "high" if self.match_score >= 75 else "mid" if self.match_score >= 50 else "low"

    @property
    def job(self):
        return Job.objects.filter(title=self.position).first()


class StatusChange(models.Model):
    application = models.ForeignKey(CandidateApplication, on_delete=models.CASCADE, related_name="status_changes")
    from_status = models.CharField(max_length=24, blank=True)
    to_status = models.CharField(max_length=24)
    changed_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)
    note = models.CharField(max_length=300, blank=True)
    changed_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-changed_at", "-id"]
