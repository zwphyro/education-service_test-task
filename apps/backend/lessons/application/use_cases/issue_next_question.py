from django.db import transaction

from lessons.application.dto import NextQuestionResult
from lessons.domain.services import activate_question, get_next_question_for_session
from lessons.infrastructure.repositories import get_session_for_update
from lessons.infrastructure.transactions import enqueue_question_timeout_after_commit


def issue_next_question(session_id) -> NextQuestionResult:
    with transaction.atomic():
        session = get_session_for_update(session_id)
        next_question = get_next_question_for_session(session)
        if next_question is None:
            return NextQuestionResult(
                session=session,
                question=None,
                status="completed",
            )

        activate_question(session, next_question)
        enqueue_question_timeout_after_commit(str(session.id), next_question.order)

    return NextQuestionResult(
        session=session,
        question=next_question,
        status="question_issued",
    )
