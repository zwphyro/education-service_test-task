from unittest.mock import Mock, patch

from django.test import TransactionTestCase
from django.urls import reverse
from rest_framework.test import APIClient

from lessons.models import InteractionRecord


class InteractionApiTests(TransactionTestCase):
    reset_sequences = True

    def setUp(self) -> None:
        self.client = APIClient()

    @patch("lessons.tasks.interaction_tasks.check_interaction_answer.delay")
    @patch("lessons.tasks.timeout_tasks.timeout_unanswered_question.apply_async")
    def test_submit_manual_answer_creates_pending_interaction(
        self,
        apply_async: Mock,
        delay: Mock,
    ) -> None:
        start_response = self.client.post(reverse("lesson-start"), data={}, format="json")
        session_id = start_response.data["session_id"]
        question_id = start_response.data["question"]["id"]

        response = self.client.post(
            reverse("interaction-create"),
            data={
                "session_id": session_id,
                "question_id": question_id,
                "user_answer": "4",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["interaction"]["answer_source"], "manual")
        self.assertEqual(response.data["interaction"]["ml_status"], "pending")
        delay.assert_called_once()
        self.assertEqual(InteractionRecord.objects.count(), 1)
        apply_async.assert_called_once()
