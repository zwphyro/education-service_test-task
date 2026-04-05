from rest_framework import serializers

from lessons.api.serializers.shared import QuestionSerializer


class LessonStartResponseSerializer(serializers.Serializer):
    session_id = serializers.UUIDField()
    question_timeout_seconds = serializers.IntegerField()
    question = QuestionSerializer()


class NextQuestionResponseSerializer(serializers.Serializer):
    session_id = serializers.UUIDField()
    status = serializers.CharField()
    question_timeout_seconds = serializers.IntegerField(required=False)
    question = QuestionSerializer(allow_null=True)
