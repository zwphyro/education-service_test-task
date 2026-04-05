from django.db import transaction
from django.utils import timezone

from lessons.infrastructure.ml_client import MLServiceError, check_answer
from lessons.infrastructure.repositories import (
    get_interaction_for_update_or_none,
    save_interaction,
)
from lessons.realtime.events import (
    notify_interaction_completed,
    notify_interaction_failed,
    notify_interaction_processing,
    notify_next_question_available,
)


def check_interaction(interaction_id: int) -> None:
    with transaction.atomic():
        interaction = get_interaction_for_update_or_none(interaction_id)
        if interaction is None or interaction.is_terminal:
            return

        interaction.ml_status = interaction.MLStatus.PROCESSING
        interaction.ml_requested_at = timezone.now()
        save_interaction(
            interaction,
            update_fields=["ml_status", "ml_requested_at", "updated_at"],
        )
        session = interaction.lesson_session

    notify_interaction_processing(str(session.id), interaction)

    try:
        result = check_answer(interaction)
    except MLServiceError as exc:
        with transaction.atomic():
            interaction = get_interaction_for_update_or_none(interaction_id)
            if interaction is None or interaction.is_terminal:
                return

            interaction.ml_status = interaction.MLStatus.FAILED
            interaction.ml_error_code = "llm_unavailable"
            interaction.ml_error_message = str(exc)
            interaction.ml_responded_at = timezone.now()
            save_interaction(
                interaction,
                update_fields=[
                    "ml_status",
                    "ml_error_code",
                    "ml_error_message",
                    "ml_responded_at",
                    "updated_at",
                ],
            )
            session = interaction.lesson_session

        notify_interaction_failed(str(session.id), interaction)
        notify_next_question_available(str(session.id), session)
        return

    with transaction.atomic():
        interaction = get_interaction_for_update_or_none(interaction_id)
        if interaction is None or interaction.is_terminal:
            return

        interaction.ml_status = interaction.MLStatus.SUCCESS
        interaction.ml_result = result
        interaction.ml_error_code = ""
        interaction.ml_error_message = ""
        interaction.ml_responded_at = timezone.now()
        save_interaction(
            interaction,
            update_fields=[
                "ml_status",
                "ml_result",
                "ml_error_code",
                "ml_error_message",
                "ml_responded_at",
                "updated_at",
            ],
        )
        session = interaction.lesson_session

    notify_interaction_completed(str(session.id), interaction)
    notify_next_question_available(str(session.id), session)
