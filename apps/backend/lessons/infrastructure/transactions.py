from django.conf import settings
from django.db import transaction


def run_after_commit(callback) -> None:
    transaction.on_commit(callback)


def enqueue_question_timeout_after_commit(session_id: str, question_order: int) -> None:
    from lessons.tasks.timeout_tasks import timeout_unanswered_question

    run_after_commit(
        lambda: timeout_unanswered_question.apply_async(
            args=[session_id, question_order],
            countdown=settings.BACKEND_QUESTION_TIMEOUT_SECONDS,
        )
    )


def enqueue_answer_check_after_commit(interaction_id: int) -> None:
    from lessons.tasks.interaction_tasks import check_interaction_answer

    run_after_commit(lambda: check_interaction_answer.delay(interaction_id))


def broadcast_lesson_event_after_commit(
    session_id: str, event: str, data: dict
) -> None:
    from lessons.realtime.events import broadcast_lesson_event

    run_after_commit(lambda: broadcast_lesson_event(session_id, event, data))
