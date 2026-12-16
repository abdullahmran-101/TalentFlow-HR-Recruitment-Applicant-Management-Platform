import logging

from rest_framework import status
from rest_framework.exceptions import APIException
from rest_framework.generics import RetrieveAPIView, get_object_or_404
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from notifications import services as notify
from notifications.models import Notification

from . import services
from .models import CandidateApplication
from .permissions import IsHRUser
from .queries import filter_applications
from .serializers import (AcknowledgementRequestSerializer, ApplicationCreateSerializer,
                          ApplicationDetailSerializer, ApplicationListSerializer, NotificationSerializer,
                          StatusUpdateSerializer, TrackSerializer)

logger = logging.getLogger(__name__)


class DuplicateConflict(APIException):
    status_code = status.HTTP_409_CONFLICT
    default_detail = "An active application for this email and position already exists."
    default_code = "duplicate_application"


class ApplicationListCreateView(APIView):
    """POST: public submission. GET: HR-only list (?q=, ?position=, ?status=)."""
    throttle_scope = "apply"

    def get_throttles(self):
        return [ScopedRateThrottle()] if self.request.method == "POST" else []

    def get_permissions(self):
        return [AllowAny()] if self.request.method == "POST" else [IsHRUser()]

    def get(self, request):
        qs = filter_applications(CandidateApplication.objects.all(), request.query_params)
        return Response(ApplicationListSerializer(qs, many=True).data)

    def post(self, request):
        serializer = ApplicationCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data, resume = serializer.submission_data()
        try:
            application = services.submit_application(data, resume)
        except services.DuplicateApplication:
            raise DuplicateConflict()
        return Response({
            "application_reference": application.application_reference,
            "acknowledgement_status": application.acknowledgement_status,
            "message": "Your application has been received.",
        }, status=status.HTTP_201_CREATED)


class ApplicationDetailView(RetrieveAPIView):
    queryset = CandidateApplication.objects.prefetch_related("status_changes", "notifications")
    serializer_class = ApplicationDetailSerializer
    permission_classes = [IsHRUser]


class ApplicationStatusView(APIView):
    permission_classes = [IsHRUser]

    def patch(self, request, pk):
        application = get_object_or_404(CandidateApplication, pk=pk)
        serializer = StatusUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            services.change_status(application, serializer.validated_data["status"], request.user,
                                   serializer.validated_data.get("note", ""))
        except services.InvalidTransition as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(ApplicationListSerializer(application).data)


class ApplicationTrackView(APIView):
    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "track"

    def get(self, request, reference):
        application = get_object_or_404(CandidateApplication, application_reference=reference.strip().upper())
        return Response(TrackSerializer(application).data)


class ApplicationAcknowledgementView(APIView):
    """Generate (default) or generate-and-send the acknowledgement. Only 'delivered' is true if really sent."""
    permission_classes = [IsHRUser]

    def post(self, request, pk):
        application = get_object_or_404(CandidateApplication, pk=pk)
        opts = AcknowledgementRequestSerializer(data=request.data)
        opts.is_valid(raise_exception=True)
        notify.prepare_acknowledgement(application, use_ai=opts.validated_data["use_ai"])
        delivered = False
        if opts.validated_data["send"]:
            delivered = notify.send_acknowledgement(application)
        application.refresh_from_db()
        code = status.HTTP_200_OK
        return Response({
            "acknowledgement_status": application.acknowledgement_status,
            "delivered": delivered,
            "source": application.acknowledgement_source,
            "subject": application.acknowledgement_subject,
            "body": application.acknowledgement_body,
            "error": application.acknowledgement_error,
        }, status=code)


class NotificationListView(APIView):
    permission_classes = [IsHRUser]

    def get(self, request):
        qs = Notification.objects.select_related("application")
        if request.query_params.get("unread") == "1":
            qs = qs.filter(is_read=False)
        return Response(NotificationSerializer(qs[:50], many=True).data)
