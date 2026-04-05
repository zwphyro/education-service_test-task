from celery import shared_task

from lessons.application.use_cases.check_interaction import check_interaction


@shared_task(ignore_result=True)
def check_interaction_answer(interaction_id: int) -> None:
    check_interaction(interaction_id)
