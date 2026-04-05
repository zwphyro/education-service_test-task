from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer

from lessons.domain.constants import (
    EVENT_INTERACTION_COMPLETED,
    EVENT_INTERACTION_CREATED,
    EVENT_INTERACTION_FAILED,
    EVENT_INTERACTION_PROCESSING,
    EVENT_LESSON_NEXT_QUESTION_AVAILABLE,
)
from lessons.domain.questions import get_next_question
from lessons.models import InteractionRecord, LessonSession


def lesson_group_name(session_id: str) -> str:
    return f"lesson_{session_id}"


def build_interaction_payload(interaction: InteractionRecord) -> dict:
    return {
        "interaction_id": interaction.id,
        "question_id": interaction.question_id,
        "question_order": interaction.question_order,
        "user_answer": interaction.user_answer,
        "answer_source": interaction.answer_source,
        "ml_status": interaction.ml_status,
        "ml_result": interaction.ml_result,
        "ml_error_code": interaction.ml_error_code,
        "ml_error_message": interaction.ml_error_message,
    }


def build_next_question_available_payload(session: LessonSession) -> dict:
    next_question = get_next_question(session.current_question_order)
    return {
        "session_id": str(session.id),
        "has_next_question": next_question is not None,
        "next_question_order": next_question.order if next_question else None,
        "next_question_id": next_question.id if next_question else None,
        "lesson_completed": next_question is None,
    }


def broadcast_lesson_event(session_id: str, event: str, data: dict) -> None:
    channel_layer = get_channel_layer()
    if channel_layer is None:
        return

    async_to_sync(channel_layer.group_send)(
        lesson_group_name(session_id),
        {"type": "lesson.event", "event": event, "data": data},
    )


def notify_interaction_created(session_id: str, interaction: InteractionRecord) -> None:
    broadcast_lesson_event(
        session_id,
        EVENT_INTERACTION_CREATED,
        build_interaction_payload(interaction),
    )


def notify_interaction_processing(session_id: str, interaction: InteractionRecord) -> None:
    broadcast_lesson_event(
        session_id,
        EVENT_INTERACTION_PROCESSING,
        build_interaction_payload(interaction),
    )


def notify_interaction_completed(session_id: str, interaction: InteractionRecord) -> None:
    broadcast_lesson_event(
        session_id,
        EVENT_INTERACTION_COMPLETED,
        build_interaction_payload(interaction),
    )


def notify_interaction_failed(session_id: str, interaction: InteractionRecord) -> None:
    broadcast_lesson_event(
        session_id,
        EVENT_INTERACTION_FAILED,
        build_interaction_payload(interaction),
    )


def notify_next_question_available(session_id: str, session: LessonSession) -> None:
    broadcast_lesson_event(
        session_id,
        EVENT_LESSON_NEXT_QUESTION_AVAILABLE,
        build_next_question_available_payload(session),
    )
