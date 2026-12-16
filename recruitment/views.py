import logging
from functools import wraps

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.views import LoginView
from django.core.paginator import Paginator
from django.db.models import Avg, Count
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from notifications import ai, composer, services as notify
from notifications.models import EmailRecord, Notification

from . import services
from .forms import ApplicationForm, StatusForm, TrackForm
from .models import CandidateApplication as App, Job, active_position_titles
from .scoring import apply_score
from .queries import filter_applications

logger = logging.getLogger(__name__)


def hr_required(view):
    """Only logged-in staff. Anonymous users are redirected to login; non-staff users get a 403 page."""
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            from django.contrib.auth.views import redirect_to_login
            return redirect_to_login(request.get_full_path())
        if not request.user.is_staff:
            return render(request, "403.html", status=403)
        return view(request, *args, **kwargs)
    return wrapper


# ---------------------------------------------------------------- candidate portal
def careers(request):
    jobs = Job.objects.filter(is_active=True)
    return render(request, "careers.html", {"jobs": jobs, "departments": sorted({j.department for j in jobs})})


def jobs_list(request):
    jobs = Job.objects.filter(is_active=True)
    dept = request.GET.get("department", "")
    q = request.GET.get("q", "").strip()
    if dept:
        jobs = jobs.filter(department=dept)
    if q:
        jobs = jobs.filter(title__icontains=q) | jobs.filter(summary__icontains=q)
    return render(request, "jobs.html", {
        "jobs": jobs.distinct(), "dept": dept, "q": q,
        "departments": Job.objects.filter(is_active=True).values_list("department", flat=True).distinct().order_by("department")})


def job_detail(request, slug):
    job = get_object_or_404(Job, slug=slug, is_active=True)
    others = Job.objects.filter(is_active=True).exclude(pk=job.pk)[:3]
    return render(request, "job_detail.html", {"job": job, "others": others})


def apply(request):
    initial = {"position": request.GET.get("position", "")}
    form = ApplicationForm(request.POST or None, request.FILES or None, initial=initial)
    if request.method == "POST" and form.is_valid():
        data, resume = form.submission_data()
        try:
            application = services.submit_application(data, resume)
        except services.DuplicateApplication:
            form.add_error(None, "You already have an active application for this position with this email address. "
                                 "Use the reference number from your acknowledgement to track it.")
        else:
            return redirect("application_success", reference=application.application_reference)
    job = Job.objects.filter(title=(form["position"].value() or ""), is_active=True).first()
    return render(request, "application_form.html", {"form": form, "job": job})


def application_success(request, reference):
    application = get_object_or_404(App, application_reference=reference)
    return render(request, "application_success.html", {"application": application})


def track(request):
    form = TrackForm(request.GET or None)
    application = None
    searched = False
    if request.GET and form.is_valid():
        searched = True
        application = App.objects.filter(application_reference=form.cleaned_data["reference"]).first()
    stages = None
    if application:
        order = ["received", "under_review", "shortlisted", "interview_scheduled"]
        labels = ["Received", "Under review", "Shortlisted", "Interview", "Decision"]
        st = application.application_status
        idx = 4 if st in ("hired", "rejected") else order.index(st)
        stages = [{"label": l, "state": "done" if i < idx else "now" if i == idx else ""} for i, l in enumerate(labels)]
    return render(request, "track.html", {"form": form, "application": application, "searched": searched, "stages": stages})


# ---------------------------------------------------------------- HR area
class HRLoginView(LoginView):
    template_name = "hr_login.html"
    redirect_authenticated_user = True


@hr_required
def dashboard(request):
    counts = dict(App.objects.values_list("application_status").annotate(n=Count("id")))
    S = App.Status
    stats = [
        ("Total applications", sum(counts.values()), "all"),
        ("New", counts.get(S.RECEIVED, 0), S.RECEIVED),
        ("Under review", counts.get(S.UNDER_REVIEW, 0), S.UNDER_REVIEW),
        ("Shortlisted", counts.get(S.SHORTLISTED, 0), S.SHORTLISTED),
        ("Interview scheduled", counts.get(S.INTERVIEW, 0), S.INTERVIEW),
        ("Rejected", counts.get(S.REJECTED, 0), S.REJECTED),
        ("Hired", counts.get(S.HIRED, 0), S.HIRED),
    ]
    qs = filter_applications(App.objects.all(), request.GET)
    scored = App.objects.exclude(match_score__isnull=True)
    avg = scored.aggregate(a=Avg("match_score"))["a"]
    top = scored.exclude(application_status__in=[App.Status.REJECTED, App.Status.HIRED]).order_by("-match_score", "-created_at")[:5]
    pipeline = list(App.objects.values("position").annotate(n=Count("id"), avg=Avg("match_score")).order_by("-n")[:6])
    page = Paginator(qs, 12).get_page(request.GET.get("page"))
    query = request.GET.copy()
    query.pop("page", None)
    return render(request, "hr_dashboard.html", {
        "stats": stats, "page": page, "querystring": query.urlencode(),
        "filters": {"q": request.GET.get("q", ""), "position": request.GET.get("position", ""),
                    "status": request.GET.get("status", ""), "band": request.GET.get("band", ""),
                    "sort": request.GET.get("sort", "")},
        "positions": [t for t in active_position_titles()] if len(active_position_titles()) > 1 else settings.POSITIONS,
        "statuses": App.Status.choices, "avg_score": round(avg) if avg is not None else None,
        "top_candidates": top, "pipeline": pipeline, "total": sum(counts.values()),
        "open_jobs": Job.objects.filter(is_active=True).count(),
        "notifications": Notification.objects.select_related("application")[:4],
    })


@hr_required
def application_detail(request, pk):
    application = get_object_or_404(App.objects.prefetch_related("status_changes__changed_by", "notifications"), pk=pk)
    if request.method == "POST":
        action = request.POST.get("action")
        if action == "status":
            form = StatusForm(request.POST)
            if form.is_valid():
                try:
                    services.change_status(application, form.cleaned_data["status"], request.user, form.cleaned_data["note"])
                    messages.success(request, f"Status updated to {application.get_application_status_display()}.")
                except services.InvalidTransition as exc:
                    messages.error(request, str(exc))
            else:
                messages.error(request, "Choose a valid status.")
        elif action == "notes":
            application.hr_notes = request.POST.get("hr_notes", "")[:3000]
            application.save(update_fields=["hr_notes", "updated_at"])
            messages.success(request, "Internal notes saved.")
        elif action == "rescore":
            result = apply_score(application)
            messages.success(request, f"Match score recalculated: {result['total']}%." if result else
                             "No matching job found for this position, so there is nothing to score against.")
        elif action == "prepare_ack":
            use_ai = bool(request.POST.get("use_ai"))
            notify.prepare_acknowledgement(application, use_ai=use_ai)
            if use_ai and application.acknowledgement_source != "ai":
                messages.warning(request, "AI wording was unavailable, so the standard template was used.")
            else:
                messages.success(request, "Acknowledgement draft prepared. Nothing has been sent.")
        elif action == "send_ack":
            delivered = notify.send_acknowledgement(application)
            if delivered:
                messages.success(request, "Acknowledgement sent.")
            elif application.acknowledgement_status == App.AckStatus.FAILED:
                messages.error(request, "Sending failed. The application is safe; see the error below and try again.")
            else:
                messages.info(request, "Email backend is in draft mode (console). The email was printed, not delivered.")
        return redirect("hr_application_detail", pk=pk)
    return render(request, "application_detail.html", {
        "application": application, "statuses": App.Status.choices,
        "ai_available": ai.ai_available(), "real_delivery": settings.REAL_EMAIL_DELIVERY,
        "breakdown": application.score_breakdown or None, "job": application.job,
        "emails": application.emails.all()[:5],
    })


@hr_required
def compose_email(request, pk):
    application = get_object_or_404(App, pk=pk)
    K = EmailRecord.Kind
    record = None
    if request.GET.get("draft"):
        record = get_object_or_404(EmailRecord, pk=request.GET["draft"], application=application)
    kind = request.POST.get("kind") or request.GET.get("kind") or (record.kind if record else composer.SUGGESTED.get(application.application_status, K.CUSTOM))
    if kind not in K.values:
        kind = K.CUSTOM
    if request.method == "POST":
        action = request.POST.get("action", "")
        subject, body = request.POST.get("subject", ""), request.POST.get("body", "")
        rec = EmailRecord.objects.filter(pk=request.POST.get("record") or 0, application=application).first()
        if action.startswith("template:"):
            kind = action.split(":", 1)[1]
            kind = kind if kind in K.values else K.CUSTOM
            subject, body = composer.render_template(kind, application)
            return render(request, "compose_email.html", _compose_ctx(application, kind, subject, body, rec, "template"))
        if not subject.strip() or not body.strip():
            messages.error(request, "Subject and message are both required.")
            return render(request, "compose_email.html", _compose_ctx(application, kind, subject, body, rec, "manual"))
        if action == "polish":
            better = composer.polish(application, body)
            if better:
                body = better
                messages.success(request, "Wording improved. Read it through and edit before sending.")
                source = "ai"
            else:
                messages.warning(request, "AI wording is unavailable right now, so your text is unchanged.")
                source = rec.source if rec else "manual"
            return render(request, "compose_email.html", _compose_ctx(application, kind, subject, body, rec, source))
        source = request.POST.get("source") or "manual"
        rec = composer.save_draft(application, kind, subject, body, request.user, source, rec)
        if action == "send":
            if composer.send_record(rec):
                messages.success(request, f"Email sent to {application.email}.")
            elif rec.status == EmailRecord.Status.FAILED:
                messages.error(request, "Sending failed. Your draft is saved; see the error below and try again.")
            else:
                messages.info(request, "Email backend is in draft mode (console): the message was printed, not delivered.")
            return redirect("hr_application_detail", pk=pk)
        messages.success(request, "Draft saved.")
        return redirect(f"{request.path}?draft={rec.pk}")
    if record:
        subject, body, source = record.subject, record.body, record.source
    else:
        subject, body = composer.render_template(kind, application)
        source = "template"
    return render(request, "compose_email.html", _compose_ctx(application, kind, subject, body, record, source))


def _compose_ctx(application, kind, subject, body, record, source):
    return {"application": application, "kind": kind, "kinds": EmailRecord.Kind.choices, "subject": subject,
            "body": body, "record": record, "source": source, "ai_available": ai.ai_available(),
            "real_delivery": settings.REAL_EMAIL_DELIVERY, "history": application.emails.all()[:6]}


@hr_required
def hr_jobs(request):
    if request.method == "POST":
        job = get_object_or_404(Job, pk=request.POST.get("job"))
        job.is_active = not job.is_active
        job.save(update_fields=["is_active"])
        messages.success(request, f"{job.title} is now {'open' if job.is_active else 'closed'}.")
        return redirect("hr_jobs")
    jobs = Job.objects.all()
    stats = {r["position"]: r for r in App.objects.values("position").annotate(n=Count("id"), avg=Avg("match_score"))}
    rows = [{"job": j, "n": stats.get(j.title, {}).get("n", 0),
             "avg": round(stats[j.title]["avg"]) if stats.get(j.title, {}).get("avg") is not None else None} for j in jobs]
    return render(request, "hr_jobs.html", {"rows": rows})


@hr_required
def resume_download(request, pk):
    application = get_object_or_404(App, pk=pk)
    if not application.resume:
        raise Http404("No resume uploaded.")
    return FileResponse(application.resume.open("rb"), as_attachment=True,
                        filename=f"{application.application_reference}-resume{application.resume.name[application.resume.name.rfind('.'):]}")


@hr_required
@require_POST
def notifications_read(request):
    Notification.objects.filter(is_read=False).update(is_read=True)
    return redirect("hr_dashboard")
