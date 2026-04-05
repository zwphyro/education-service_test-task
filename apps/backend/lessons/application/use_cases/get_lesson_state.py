from lessons.application.dto import LessonStateResult
from lessons.domain.questions import get_next_question, get_question_by_order
from lessons.infrastructure.repositories import (
    get_current_interaction,
    get_interaction_history,
    get_session_or_raise,
)


def get_lesson_state(session_id) -> LessonStateResult:
    session = get_session_or_raise(session_id)
    current_interaction = get_current_interaction(session)
    interaction_history = get_interaction_history(session)

    current_question = None
    if session.awaiting_answer and session.current_question_id and session.current_question_order:
        current_question = get_question_by_order(session.current_question_order)

    lesson_completed = False
    if (
        not session.awaiting_answer
        and session.current_question_order is not None
        and current_interaction is not None
        and current_interaction.is_terminal
        and get_next_question(session.current_question_order) is None
    ):
        lesson_completed = True

    if lesson_completed:
        status = "completed"
    elif session.awaiting_answer:
        status = "awaiting_answer"
    elif current_interaction is None:
        status = "idle"
    elif current_interaction.is_terminal:
        status = "ready_for_next_question"
    else:
        status = "checking_answer"

    return LessonStateResult(
        session=session,
        status=status,
        question=current_question,
        current_interaction=current_interaction,
        interaction_history=interaction_history,
        lesson_completed=lesson_completed,
    )
