from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from lessons.api.serializers.interaction import (
    InteractionCreateResponseSerializer,
    InteractionCreateSerializer,
    InteractionRecordSerializer,
)
from lessons.application.use_cases.submit_answer import submit_answer
from lessons.domain.exceptions import LessonSessionNotFoundError


class InteractionCreateAPIView(APIView):
    @extend_schema(
        operation_id="createInteraction",
        request=InteractionCreateSerializer,
        responses={200: InteractionCreateResponseSerializer, 201: InteractionCreateResponseSerializer},
    )
    def post(self, request):
        serializer = InteractionCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            result = submit_answer(
                session_id=serializer.validated_data["session_id"],
                question_id=serializer.validated_data["question_id"],
                user_answer=serializer.validated_data["user_answer"],
            )
        except LessonSessionNotFoundError:
            return Response(
                {"detail": "Lesson session not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        payload = {
            "interaction": InteractionRecordSerializer(result.interaction).data,
            "status": result.interaction.ml_status,
            "checking_started": result.checking_started,
        }
        return Response(
            InteractionCreateResponseSerializer(payload).data,
            status=status.HTTP_201_CREATED
            if result.checking_started
            else status.HTTP_200_OK,
        )
