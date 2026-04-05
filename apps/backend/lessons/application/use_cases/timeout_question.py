from django.db import transaction

from lessons.domain.services import resolve_timeout_submission
from lessons.infrastructure.repositories import (
    get_session_for_update_or_none,
    save_session,
    save_submission_interaction,
)
from lessons.infrastructure.transactions import (
    broadcast_lesson_event_after_commit,
    enqueue_answer_check_after_commit,
)
from lessons.realtime.events import build_interaction_payload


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
        enqueue_answer_check_after_commit(interaction.id)
        broadcast_lesson_event_after_commit(
            str(session.id),
            "interaction.created",
            build_interaction_payload(interaction),
        )
