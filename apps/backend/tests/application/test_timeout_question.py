from unittest.mock import Mock, patch

from django.test import TransactionTestCase
from django.utils import timezone

from lessons.application.use_cases.timeout_question import timeout_question
from lessons.models import InteractionRecord, LessonSession


class TimeoutQuestionUseCaseTests(TransactionTestCase):
    reset_sequences = True

    @patch("lessons.tasks.interaction_tasks.check_interaction_answer.delay")
    def test_timeout_task_creates_empty_answer_record(self, delay: Mock) -> None:
        session = LessonSession.objects.create(
            current_question_id=1,
            current_question_order=1,
            current_question_asked_at=timezone.now(),
            awaiting_answer=True,
        )

        timeout_question(str(session.id), 1)

        interaction = InteractionRecord.objects.get()
        self.assertEqual(interaction.answer_source, InteractionRecord.AnswerSource.TIMEOUT)
        self.assertEqual(interaction.user_answer, "")
        self.assertEqual(interaction.ml_status, InteractionRecord.MLStatus.PENDING)
        delay.assert_called_once_with(interaction.id)
