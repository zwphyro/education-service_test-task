from datetime import datetime, timedelta

from django.conf import settings
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from lessons.domain.exceptions import QuestionBankEmptyError
from lessons.domain.questions import (
    QuestionDefinition,
    get_next_question,
    get_question_by_order,
)
from lessons.domain.selectors import get_session_current_interaction
from lessons.models import InteractionRecord, LessonSession


def get_first_question() -> QuestionDefinition:
    question = get_question_by_order(1)
    if question is None:
        raise QuestionBankEmptyError("Question bank is empty.")
    return question


def activate_question(session: LessonSession, question: QuestionDefinition) -> None:
    session.current_question_id = question.id
    session.current_question_order = question.order
    session.current_question_asked_at = timezone.now()
    session.awaiting_answer = True
    session.save(
        update_fields=[
            "current_question_id",
            "current_question_order",
            "current_question_asked_at",
            "awaiting_answer",
            "updated_at",
        ]
    )


def get_current_question(session: LessonSession) -> QuestionDefinition:
    question = get_question_by_order(session.current_question_order)
    if question is None:
        raise ValidationError("Current question is missing from the question bank.")
    return question


def resolve_manual_submission(
    session: LessonSession,
    question_id: int,
    user_answer: str,
) -> tuple[QuestionDefinition, str, str, datetime | None]:
    if not session.awaiting_answer:
        existing = get_session_current_interaction(session)
        if existing is None:
            raise ValidationError("Current question is not active.")
        return (
            get_current_question(session),
            existing.user_answer,
            existing.answer_source,
            existing.answered_at,
        )

    if session.current_question_id != question_id:
        raise ValidationError("Question does not match the active session question.")

    question = get_current_question(session)
    if session.current_question_asked_at and timezone.now() >= (
        session.current_question_asked_at
        + timedelta(seconds=settings.BACKEND_QUESTION_TIMEOUT_SECONDS)
    ):
        return (
            question,
            "",
            InteractionRecord.AnswerSource.TIMEOUT,
            None,
        )

    return (
        question,
        user_answer,
        InteractionRecord.AnswerSource.MANUAL,
        timezone.now(),
    )


def resolve_timeout_submission(
    session: LessonSession,
    question_order: int,
) -> tuple[QuestionDefinition, str, str, None] | None:
    if not session.awaiting_answer or session.current_question_order != question_order:
        return None

    question = get_question_by_order(question_order)
    if question is None:
        return None

    return (
        question,
        "",
        InteractionRecord.AnswerSource.TIMEOUT,
        None,
    )


def get_next_question_for_session(session: LessonSession) -> QuestionDefinition | None:
    if session.awaiting_answer:
        raise ValidationError("Current question is still waiting for an answer.")

    if session.current_question_order is None:
        return None

    current_interaction = get_session_current_interaction(session)
    if current_interaction is None or not current_interaction.is_terminal:
        raise ValidationError("Current interaction is not finished yet.")

    return get_next_question(session.current_question_order)
