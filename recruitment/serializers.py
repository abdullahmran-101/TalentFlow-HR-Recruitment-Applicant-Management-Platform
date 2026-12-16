from rest_framework import serializers

from notifications.models import Notification

from .models import CandidateApplication, StatusChange

CREATE_FIELDS = ["full_name", "email", "phone", "city", "linkedin_url", "position", "experience",
                 "qualification", "skills", "introduction", "cover_letter", "resume"]


class ApplicationCreateSerializer(serializers.ModelSerializer):
    consent = serializers.BooleanField(write_only=True)
    resume = serializers.FileField(required=False, allow_empty_file=False,
                                   validators=CandidateApplication._meta.get_field("resume").validators)

    class Meta:
        model = CandidateApplication
        fields = CREATE_FIELDS + ["consent"]
        validators = []  # duplicate policy is handled in services (409 Conflict)

    def validate_consent(self, value):
        if not value:
            raise serializers.ValidationError("Consent is required to submit an application.")
        return value

    def validate_email(self, value):
        return value.strip().lower()

    def submission_data(self):
        data = {k: v for k, v in self.validated_data.items() if k not in ("consent", "resume")}
        return data, self.validated_data.get("resume")


class StatusChangeSerializer(serializers.ModelSerializer):
    changed_by = serializers.StringRelatedField()

    class Meta:
        model = StatusChange
        fields = ["from_status", "to_status", "changed_by", "note", "changed_at"]


class ApplicationListSerializer(serializers.ModelSerializer):
    status_label = serializers.CharField(source="get_application_status_display", read_only=True)

    class Meta:
        model = CandidateApplication
        fields = ["id", "application_reference", "full_name", "email", "position", "experience",
                  "application_status", "status_label", "match_score", "acknowledgement_status", "created_at"]


class NotificationSerializer(serializers.ModelSerializer):
    application_id = serializers.IntegerField(read_only=True)
    reference = serializers.CharField(source="application.application_reference", read_only=True)

    class Meta:
        model = Notification
        fields = ["id", "application_id", "reference", "message", "is_read", "delivery_status",
                  "delivery_error", "created_at"]


class ApplicationDetailSerializer(ApplicationListSerializer):
    resume_uploaded = serializers.SerializerMethodField()
    status_history = StatusChangeSerializer(source="status_changes", many=True, read_only=True)
    notifications = NotificationSerializer(many=True, read_only=True)

    class Meta(ApplicationListSerializer.Meta):
        fields = ApplicationListSerializer.Meta.fields + [
            "phone", "city", "linkedin_url", "qualification", "skills", "introduction", "cover_letter",
            "resume_uploaded", "consent_given", "consent_at", "hr_notes", "acknowledgement_subject",
            "acknowledgement_body", "acknowledgement_source", "acknowledgement_error",
            "acknowledgement_sent_at", "score_breakdown", "updated_at", "status_history", "notifications"]

    def get_resume_uploaded(self, obj):
        return bool(obj.resume)


class StatusUpdateSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=CandidateApplication.Status.choices)
    note = serializers.CharField(required=False, allow_blank=True, max_length=300)


class AcknowledgementRequestSerializer(serializers.Serializer):
    send = serializers.BooleanField(required=False, default=False)
    use_ai = serializers.BooleanField(required=False, default=False)


class TrackSerializer(serializers.ModelSerializer):
    """Candidate-facing: no name, contact details, notes or history."""
    status = serializers.CharField(source="get_application_status_display")
    submitted_on = serializers.DateTimeField(source="created_at", format="%Y-%m-%d")
    last_updated = serializers.DateTimeField(source="updated_at", format="%Y-%m-%d")

    class Meta:
        model = CandidateApplication
        fields = ["application_reference", "position", "status", "submitted_on", "last_updated"]
