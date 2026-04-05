from lessons.domain.exceptions import LessonSessionNotFoundError
from lessons.domain.questions import QuestionDefinition
from lessons.models import InteractionRecord, LessonSession


def create_lesson_session() -> LessonSession:
    return LessonSession.objects.create()


def get_session_for_update(session_id) -> LessonSession:
    session = get_session_for_update_or_none(session_id)
    if session is None:
        raise LessonSessionNotFoundError(f"Lesson session {session_id} not found.")
    return session


def get_session_for_update_or_none(session_id) -> LessonSession | None:
    return LessonSession.objects.select_for_update().filter(id=session_id).first()


def get_session_or_none(session_id) -> LessonSession | None:
    return LessonSession.objects.filter(id=session_id).first()


def get_session_or_raise(session_id) -> LessonSession:
    session = get_session_or_none(session_id)
    if session is None:
        raise LessonSessionNotFoundError(f"Lesson session {session_id} not found.")
    return session


def save_session(session: LessonSession, update_fields: list[str]) -> None:
    session.save(update_fields=update_fields)


def get_current_interaction(session: LessonSession) -> InteractionRecord | None:
    return session.interaction_records.filter(
        question_order=session.current_question_order
    ).first()


def get_interaction_history(session: LessonSession) -> list[InteractionRecord]:
    return list(session.interaction_records.order_by("question_order", "created_at"))


def save_submission_interaction(
    session: LessonSession,
    question: QuestionDefinition,
    user_answer: str,
    answer_source: str,
    answered_at,
) -> tuple[InteractionRecord, bool]:
    return InteractionRecord.objects.get_or_create(
        lesson_session=session,
        question_order=question.order,
        defaults={
            "question_id": question.id,
            "question_text": question.question,
            "correct_answer": question.correct_answer,
            "user_answer": user_answer,
            "asked_at": session.current_question_asked_at,
            "answered_at": answered_at,
            "answer_source": answer_source,
            "ml_status": InteractionRecord.MLStatus.PENDING,
        },
    )


def get_interaction_for_update_or_none(interaction_id: int) -> InteractionRecord | None:
    return (
        InteractionRecord.objects.select_for_update()
        .select_related("lesson_session")
        .filter(id=interaction_id)
        .first()
    )


def save_interaction(interaction: InteractionRecord, update_fields: list[str]) -> None:
    interaction.save(update_fields=update_fields)
