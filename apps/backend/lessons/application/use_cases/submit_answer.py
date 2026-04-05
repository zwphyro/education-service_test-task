from django.db import transaction

from lessons.application.dto import SubmitAnswerResult
from lessons.domain.services import resolve_manual_submission
from lessons.infrastructure.repositories import (
    get_current_interaction,
    get_session_for_update,
    save_session,
    save_submission_interaction,
)
from lessons.infrastructure.transactions import (
    broadcast_lesson_event_after_commit,
    enqueue_answer_check_after_commit,
)
from lessons.realtime.events import build_interaction_payload


def submit_answer(session_id, question_id: int, user_answer: str) -> SubmitAnswerResult:
    with transaction.atomic():
        session = get_session_for_update(session_id)
        question, resolved_answer, answer_source, answered_at = resolve_manual_submission(
            session=session,
            question_id=question_id,
            user_answer=user_answer,
        )

        interaction, created = save_submission_interaction(
            session=session,
            question=question,
            user_answer=resolved_answer,
            answer_source=answer_source,
            answered_at=answered_at,
        )

        if created:
            session.awaiting_answer = False
            save_session(session, update_fields=["awaiting_answer", "updated_at"])
            enqueue_answer_check_after_commit(interaction.id)
            broadcast_lesson_event_after_commit(
                str(session.id),
                "interaction.created",
                build_interaction_payload(interaction),
            )

    if not created:
        interaction = get_current_interaction(session)

    return SubmitAnswerResult(interaction=interaction, checking_started=created)
