from django.contrib import admin

from .models import EmailRecord, Notification


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ["message", "delivery_status", "is_read", "created_at"]
    list_filter = ["delivery_status", "is_read"]


@admin.register(EmailRecord)
class EmailRecordAdmin(admin.ModelAdmin):
    list_display = ["subject", "application", "kind", "status", "created_at"]
    list_filter = ["kind", "status"]
