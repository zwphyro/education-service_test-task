from django.db import transaction
from django.utils import timezone

from lessons.domain.services import resolve_timeout_submission
from lessons.infrastructure.repositories import (
    get_session_for_update_or_none,
    save_session,
    save_interaction,
    save_submission_interaction,
)
from lessons.infrastructure.transactions import (
    broadcast_lesson_event_after_commit,
)
from lessons.realtime.events import build_interaction_payload
from lessons.domain.constants import (
    EVENT_INTERACTION_COMPLETED,
    EVENT_INTERACTION_CREATED,
    EVENT_LESSON_NEXT_QUESTION_AVAILABLE,
)
from lessons.realtime.events import build_next_question_available_payload


def timeout_question(session_id: str, question_order: int) -> None:
    with transaction.atomic():
        session = get_session_for_update_or_none(session_id)
        if session is None:
            return

        resolution = resolve_timeout_submission(
            session=session,
            question_order=question_order,
        )
        if resolution is None:
            return

        question, resolved_answer, answer_source, answered_at = resolution
        interaction, created = save_submission_interaction(
            session=session,
            question=question,
            user_answer=resolved_answer,
            answer_source=answer_source,
            answered_at=answered_at,
        )
        if not created:
            return

        session.awaiting_answer = False
        save_session(session, update_fields=["awaiting_answer", "updated_at"])
        interaction.ml_status = interaction.MLStatus.SUCCESS
        interaction.ml_result = 0
        interaction.ml_error_code = ""
        interaction.ml_error_message = ""
        interaction.ml_requested_at = timezone.now()
        interaction.ml_responded_at = interaction.ml_requested_at
        save_interaction(
            interaction,
            update_fields=[
                "ml_status",
                "ml_result",
                "ml_error_code",
                "ml_error_message",
                "ml_requested_at",
                "ml_responded_at",
                "updated_at",
            ],
        )
        broadcast_lesson_event_after_commit(
            str(session.id),
            EVENT_INTERACTION_CREATED,
            build_interaction_payload(interaction),
        )
        broadcast_lesson_event_after_commit(
            str(session.id),
            EVENT_INTERACTION_COMPLETED,
            build_interaction_payload(interaction),
        )
        broadcast_lesson_event_after_commit(
            str(session.id),
            EVENT_LESSON_NEXT_QUESTION_AVAILABLE,
            build_next_question_available_payload(session),
        )
