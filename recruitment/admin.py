from django.contrib import admin

from .models import CandidateApplication, Job, StatusChange


class StatusChangeInline(admin.TabularInline):
    model = StatusChange
    extra = 0
    readonly_fields = ["from_status", "to_status", "changed_by", "note", "changed_at"]
    can_delete = False


@admin.register(CandidateApplication)
class CandidateApplicationAdmin(admin.ModelAdmin):
    list_display = ["application_reference", "full_name", "position", "match_score", "application_status", "acknowledgement_status", "created_at"]
    list_filter = ["application_status", "position", "acknowledgement_status"]
    search_fields = ["full_name", "email", "application_reference"]
    readonly_fields = ["application_reference", "created_at", "updated_at"]
    inlines = [StatusChangeInline]


@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = ["title", "department", "location", "job_type", "min_experience", "is_active"]
    list_filter = ["department", "job_type", "is_active"]
    prepopulated_fields = {"slug": ("title",)}
