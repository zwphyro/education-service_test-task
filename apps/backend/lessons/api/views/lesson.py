from django.conf import settings
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from lessons.api.serializers.lesson import (
    LessonStateResponseSerializer,
    LessonStartResponseSerializer,
    NextQuestionResponseSerializer,
)
from lessons.api.serializers.shared import QuestionSerializer
from lessons.application.use_cases.get_lesson_state import get_lesson_state
from lessons.application.use_cases.issue_next_question import issue_next_question
from lessons.application.use_cases.start_lesson import start_lesson
from lessons.domain.exceptions import LessonSessionNotFoundError
from lessons.api.serializers.interaction import InteractionRecordSerializer


class LessonStartAPIView(APIView):
    @extend_schema(
        operation_id="startLesson",
        request=None,
        responses={201: LessonStartResponseSerializer},
    )
    def post(self, request):
        result = start_lesson()
        payload = {
            "session_id": result.session.id,
            "question_timeout_seconds": settings.BACKEND_QUESTION_TIMEOUT_SECONDS,
            "current_question_asked_at": result.session.current_question_asked_at,
            "question": QuestionSerializer.from_question(result.question),
        }
        return Response(
            LessonStartResponseSerializer(payload).data,
            status=status.HTTP_201_CREATED,
        )


class LessonNextQuestionAPIView(APIView):
    @extend_schema(
        operation_id="getNextLessonQuestion",
        responses={200: NextQuestionResponseSerializer},
    )
    def get(self, request, session_id):
        try:
            result = issue_next_question(session_id=session_id)
        except LessonSessionNotFoundError:
            return Response(
                {"detail": "Lesson session not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        payload = {
            "session_id": result.session.id,
            "status": result.status,
            "question": (
                QuestionSerializer.from_question(result.question)
                if result.question is not None
                else None
            ),
        }
        if result.question is not None:
            payload["question_timeout_seconds"] = (
                settings.BACKEND_QUESTION_TIMEOUT_SECONDS
            )
            payload["current_question_asked_at"] = result.session.current_question_asked_at

        return Response(
            NextQuestionResponseSerializer(payload).data,
            status=status.HTTP_200_OK,
        )


class LessonStateAPIView(APIView):
    @extend_schema(
        operation_id="getLessonState",
        responses={200: LessonStateResponseSerializer},
    )
    def get(self, request, session_id):
        try:
            result = get_lesson_state(session_id=session_id)
        except LessonSessionNotFoundError:
            return Response(
                {"detail": "Lesson session not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        payload = {
            "session_id": result.session.id,
            "status": result.status,
            "question_timeout_seconds": settings.BACKEND_QUESTION_TIMEOUT_SECONDS,
            "current_question_asked_at": result.session.current_question_asked_at,
            "lesson_completed": result.lesson_completed,
            "question": (
                QuestionSerializer.from_question(result.question)
                if result.question is not None
                else None
            ),
            "current_interaction": (
                InteractionRecordSerializer(result.current_interaction).data
                if result.current_interaction is not None
                else None
            ),
            "interaction_history": InteractionRecordSerializer(
                result.interaction_history,
                many=True,
            ).data,
        }
        return Response(
            LessonStateResponseSerializer(payload).data,
            status=status.HTTP_200_OK,
        )
