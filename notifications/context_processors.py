from django.conf import settings


def hexaclicks(request):
    unread = 0
    user = getattr(request, "user", None)
    if user is not None and user.is_authenticated and user.is_staff:
        from .models import Notification
        unread = Notification.objects.filter(is_read=False).count()
    return {"HR_PHONE": settings.HR_PHONE, "unread_notifications": unread}
