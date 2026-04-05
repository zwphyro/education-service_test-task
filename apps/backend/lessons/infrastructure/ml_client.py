import httpx
from django.conf import settings

from lessons.models import InteractionRecord


class MLServiceError(Exception):
    pass


def check_answer(interaction: InteractionRecord) -> int:
    try:
        response = httpx.post(
            settings.ML_SERVICE_URL,
            json={
                "system_question": {
                    "id": interaction.question_id,
                    "question": interaction.question_text,
                    "correct_answer": interaction.correct_answer,
                },
                "user_answer": interaction.user_answer,
            },
            timeout=settings.ML_SERVICE_TIMEOUT_SECONDS,
        )
        response.raise_for_status()
        return int(response.json())
    except (httpx.HTTPError, ValueError) as exc:
        raise MLServiceError(str(exc)) from exc
