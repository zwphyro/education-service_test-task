from unittest.mock import Mock, patch

from django.test import TransactionTestCase
from django.utils import timezone

from lessons.application.use_cases.check_interaction import check_interaction
from lessons.infrastructure.ml_client import MLServiceError
from lessons.models import InteractionRecord, LessonSession


class CheckInteractionUseCaseTests(TransactionTestCase):
    reset_sequences = True

    @patch("lessons.application.use_cases.check_interaction.notify_next_question_available")
    @patch("lessons.application.use_cases.check_interaction.notify_interaction_completed")
    @patch("lessons.application.use_cases.check_interaction.notify_interaction_processing")
    @patch("lessons.application.use_cases.check_interaction.check_answer", return_value=1)
    def test_check_task_marks_success(
        self,
        check_answer_mock: Mock,
        notify_processing: Mock,
        notify_completed: Mock,
        notify_next_question: Mock,
    ) -> None:
        session = LessonSession.objects.create(current_question_id=1, current_question_order=1)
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
        )

        check_interaction(interaction.id)

        interaction.refresh_from_db()
        self.assertEqual(interaction.ml_status, InteractionRecord.MLStatus.SUCCESS)
        self.assertEqual(interaction.ml_result, 1)
        check_answer_mock.assert_called_once()
        notify_processing.assert_called_once()
        notify_completed.assert_called_once()
        notify_next_question.assert_called_once()

    @patch("lessons.application.use_cases.check_interaction.notify_next_question_available")
    @patch("lessons.application.use_cases.check_interaction.notify_interaction_failed")
    @patch("lessons.application.use_cases.check_interaction.notify_interaction_processing")
    @patch(
        "lessons.application.use_cases.check_interaction.check_answer",
        side_effect=MLServiceError("network"),
    )
    def test_check_task_marks_failure_on_ml_error(
        self,
        check_answer_mock: Mock,
        notify_processing: Mock,
        notify_failed: Mock,
        notify_next_question: Mock,
    ) -> None:
        session = LessonSession.objects.create(current_question_id=1, current_question_order=1)
        interaction = InteractionRecord.objects.create(
            lesson_session=session,
            question_id=1,
            question_text="Сколько будет 2 + 2?",
            question_order=1,
            correct_answer="4",
            user_answer="5",
            asked_at=timezone.now(),
            answered_at=timezone.now(),
            answer_source=InteractionRecord.AnswerSource.MANUAL,
        )

        check_interaction(interaction.id)

        interaction.refresh_from_db()
        self.assertEqual(interaction.ml_status, InteractionRecord.MLStatus.FAILED)
        self.assertEqual(interaction.ml_error_code, "llm_unavailable")
        check_answer_mock.assert_called_once()
        notify_processing.assert_called_once()
        notify_failed.assert_called_once()
        notify_next_question.assert_called_once()
