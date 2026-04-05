from unittest.mock import Mock, patch

from django.test import SimpleTestCase

from lessons.tasks.interaction_tasks import check_interaction_answer
from lessons.tasks.timeout_tasks import timeout_unanswered_question


class TaskEntrypointTests(SimpleTestCase):
    @patch("lessons.tasks.interaction_tasks.check_interaction")
    def test_check_interaction_task_is_thin_wrapper(self, check_interaction_mock: Mock) -> None:
        check_interaction_answer(10)
        check_interaction_mock.assert_called_once_with(10)

    @patch("lessons.tasks.timeout_tasks.timeout_question")
    def test_timeout_task_is_thin_wrapper(self, timeout_question_mock: Mock) -> None:
        timeout_unanswered_question("session-id", 3)
        timeout_question_mock.assert_called_once_with("session-id", 3)
