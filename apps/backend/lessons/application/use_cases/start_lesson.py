from django.db import transaction

from lessons.application.dto import StartLessonResult
from lessons.domain.services import activate_question, get_first_question
from lessons.infrastructure.repositories import create_lesson_session
from lessons.infrastructure.transactions import enqueue_question_timeout_after_commit


def start_lesson() -> StartLessonResult:
    with transaction.atomic():
        session = create_lesson_session()
        question = get_first_question()
        activate_question(session, question)
        enqueue_question_timeout_after_commit(str(session.id), question.order)

    return StartLessonResult(session=session, question=question)
