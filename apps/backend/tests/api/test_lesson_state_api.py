from unittest.mock import Mock, patch

from django.test import TransactionTestCase
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APIClient

from lessons.models import InteractionRecord, LessonSession


class LessonStateApiTests(TransactionTestCase):
    reset_sequences = True

    def setUp(self) -> None:
        self.client = APIClient()

    @patch("lessons.tasks.timeout_tasks.timeout_unanswered_question.apply_async")
    def test_state_returns_current_question_for_active_lesson(self, apply_async: Mock) -> None:
        start_response = self.client.post(reverse("lesson-start"), data={}, format="json")
        session_id = start_response.data["session_id"]

        response = self.client.get(reverse("lesson-state", kwargs={"session_id": session_id}))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["status"], "awaiting_answer")
        self.assertEqual(response.data["question"]["order"], 1)
        self.assertIsNotNone(response.data["current_question_asked_at"])
        self.assertIsNone(response.data["current_interaction"])
        self.assertEqual(response.data["interaction_history"], [])
        apply_async.assert_called_once()

    @patch("lessons.tasks.timeout_tasks.timeout_unanswered_question.apply_async")
    def test_state_returns_history_and_current_interaction(self, apply_async: Mock) -> None:
        start_response = self.client.post(reverse("lesson-start"), data={}, format="json")
        session_id = start_response.data["session_id"]
        session = LessonSession.objects.get(id=session_id)
        session.awaiting_answer = False
        session.save(update_fields=["awaiting_answer", "updated_at"])
        interaction = InteractionRecord.objects.create(
            lesson_session=session,
            question_id=1,
            question_text="Сколько будет 2 + 2?",
            question_order=1,
            correct_answer="4",
            user_answer="4",
            asked_at=timezone.now(),
            answered_at=timezone.now(),
            answer_source=InteractionRecord.AnswerSource.MANUAL,
            ml_status=InteractionRecord.MLStatus.SUCCESS,
            ml_result=1,
            ml_responded_at=timezone.now(),
        )

        response = self.client.get(reverse("lesson-state", kwargs={"session_id": session_id}))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["status"], "ready_for_next_question")
        self.assertIsNotNone(response.data["current_question_asked_at"])
        self.assertEqual(response.data["current_interaction"]["id"], interaction.id)
        self.assertEqual(len(response.data["interaction_history"]), 1)
        self.assertEqual(response.data["interaction_history"][0]["id"], interaction.id)
        self.assertFalse(response.data["lesson_completed"])
        apply_async.assert_called_once()
