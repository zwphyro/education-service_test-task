from rest_framework import serializers

from lessons.api.serializers.interaction import InteractionRecordSerializer
from lessons.api.serializers.shared import QuestionSerializer


class LessonStartResponseSerializer(serializers.Serializer):
    session_id = serializers.UUIDField()
    question_timeout_seconds = serializers.IntegerField()
    current_question_asked_at = serializers.DateTimeField()
    question = QuestionSerializer()


class NextQuestionResponseSerializer(serializers.Serializer):
    session_id = serializers.UUIDField()
    status = serializers.CharField()
    question_timeout_seconds = serializers.IntegerField(required=False)
    current_question_asked_at = serializers.DateTimeField(required=False)
    question = QuestionSerializer(allow_null=True)


class LessonStateResponseSerializer(serializers.Serializer):
    session_id = serializers.UUIDField()
    status = serializers.CharField()
    question_timeout_seconds = serializers.IntegerField()
    current_question_asked_at = serializers.DateTimeField(allow_null=True)
    lesson_completed = serializers.BooleanField()
    question = QuestionSerializer(allow_null=True)
    current_interaction = InteractionRecordSerializer(allow_null=True)
    interaction_history = InteractionRecordSerializer(many=True)
