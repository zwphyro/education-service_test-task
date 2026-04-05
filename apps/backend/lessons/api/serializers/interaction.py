from rest_framework import serializers

from lessons.models import InteractionRecord


class InteractionCreateSerializer(serializers.Serializer):
    session_id = serializers.UUIDField()
    question_id = serializers.IntegerField()
    user_answer = serializers.CharField(
        allow_blank=True,
        allow_null=True,
        required=False,
        default="",
    )

    def validate_user_answer(self, value: str | None) -> str:
        return value or ""


class InteractionRecordSerializer(serializers.ModelSerializer):
    session_id = serializers.UUIDField(source="lesson_session_id", read_only=True)

    class Meta:
        model = InteractionRecord
        fields = (
            "id",
            "session_id",
            "question_id",
            "question_order",
            "question_text",
            "user_answer",
            "answer_source",
            "ml_status",
            "ml_result",
            "ml_error_code",
            "ml_error_message",
            "asked_at",
            "answered_at",
            "ml_requested_at",
            "ml_responded_at",
            "created_at",
            "updated_at",
        )


class InteractionCreateResponseSerializer(serializers.Serializer):
    interaction = InteractionRecordSerializer()
    status = serializers.CharField()
    checking_started = serializers.BooleanField()
