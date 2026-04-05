from celery import shared_task

from lessons.application.use_cases.timeout_question import timeout_question


@shared_task(ignore_result=True)
def timeout_unanswered_question(session_id: str, question_order: int) -> None:
    timeout_question(session_id, question_order)
