from unittest.mock import Mock, patch

import httpx

from django.test import SimpleTestCase, override_settings

from lessons.infrastructure.ml_client import MLServiceError, check_answer
from lessons.models import InteractionRecord, LessonSession


@override_settings(ML_SERVICE_URL="http://ml-service.test/check", ML_SERVICE_TIMEOUT_SECONDS=12)
class MLClientTests(SimpleTestCase):
    def test_ml_client_sends_expected_payload(self) -> None:
        session = LessonSession(id="00000000-0000-0000-0000-000000000001")
        interaction = InteractionRecord(
            lesson_session=session,
            question_id=1,
            question_text="Сколько будет 2 + 2?",
            correct_answer="4",
            user_answer="4",
            question_order=1,
        )

        response = Mock()
        response.raise_for_status.return_value = None
        response.json.return_value = 1

        with patch("lessons.infrastructure.ml_client.httpx.post", return_value=response) as http_post:
            result = check_answer(interaction)

        self.assertEqual(result, 1)
        http_post.assert_called_once_with(
            "http://ml-service.test/check",
            json={
                "system_question": {
                    "id": 1,
                    "question": "Сколько будет 2 + 2?",
                    "correct_answer": "4",
                },
                "user_answer": "4",
            },
            timeout=12,
        )

    def test_ml_client_wraps_http_error(self) -> None:
        session = LessonSession(id="00000000-0000-0000-0000-000000000001")
        interaction = InteractionRecord(
            lesson_session=session,
            question_id=1,
            question_text="Сколько будет 2 + 2?",
            correct_answer="4",
            user_answer="5",
            question_order=1,
        )

        with patch(
            "lessons.infrastructure.ml_client.httpx.post",
            side_effect=httpx.ConnectError("network"),
        ):
            with self.assertRaises(MLServiceError):
                check_answer(interaction)
