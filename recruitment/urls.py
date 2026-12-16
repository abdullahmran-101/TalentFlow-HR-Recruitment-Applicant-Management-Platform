from django.contrib.auth.views import LogoutView
from django.urls import path

from . import api_views as api
from . import views

urlpatterns = [
    # candidate portal
    path("", views.careers, name="careers"),
    path("jobs/", views.jobs_list, name="jobs"),
    path("jobs/<slug:slug>/", views.job_detail, name="job_detail"),
    path("apply/", views.apply, name="apply"),
    path("apply/success/<str:reference>/", views.application_success, name="application_success"),
    path("track/", views.track, name="track"),
    # HR area
    path("hr/login/", views.HRLoginView.as_view(), name="hr_login"),
    path("hr/logout/", LogoutView.as_view(), name="hr_logout"),
    path("hr/", views.dashboard, name="hr_dashboard"),
    path("hr/applications/<int:pk>/", views.application_detail, name="hr_application_detail"),
    path("hr/applications/<int:pk>/email/", views.compose_email, name="hr_compose_email"),
    path("hr/jobs/", views.hr_jobs, name="hr_jobs"),
    path("hr/applications/<int:pk>/resume/", views.resume_download, name="hr_resume"),
    path("hr/notifications/read/", views.notifications_read, name="hr_notifications_read"),
    # REST API
    path("api/applications/", api.ApplicationListCreateView.as_view(), name="api_applications"),
    path("api/applications/track/<str:reference>/", api.ApplicationTrackView.as_view(), name="api_track"),
    path("api/applications/<int:pk>/", api.ApplicationDetailView.as_view(), name="api_application_detail"),
    path("api/applications/<int:pk>/status/", api.ApplicationStatusView.as_view(), name="api_status"),
    path("api/applications/<int:pk>/acknowledgement/", api.ApplicationAcknowledgementView.as_view(), name="api_ack"),
    path("api/notifications/", api.NotificationListView.as_view(), name="api_notifications"),
]
