from django.test import SimpleTestCase

from lessons.models import InteractionRecord, LessonSession
from lessons.realtime.events import (
    build_interaction_payload,
    build_next_question_available_payload,
)


class RealtimeEventTests(SimpleTestCase):
    def test_build_interaction_payload_contains_expected_fields(self) -> None:
        session = LessonSession(id="00000000-0000-0000-0000-000000000001")
        interaction = InteractionRecord(
            id=7,
            lesson_session=session,
            question_id=2,
            question_text="Столица Франции?",
            question_order=2,
            correct_answer="Париж",
            user_answer="Париж",
            answer_source=InteractionRecord.AnswerSource.MANUAL,
            ml_status=InteractionRecord.MLStatus.SUCCESS,
            ml_result=1,
        )

        payload = build_interaction_payload(interaction)

        self.assertEqual(payload["interaction_id"], 7)
        self.assertEqual(payload["question_id"], 2)
        self.assertEqual(payload["ml_result"], 1)

    def test_build_next_question_available_payload_marks_completion(self) -> None:
        session = LessonSession(
            id="00000000-0000-0000-0000-000000000001",
            current_question_order=5,
        )

        payload = build_next_question_available_payload(session)

        self.assertTrue(payload["lesson_completed"])
        self.assertFalse(payload["has_next_question"])
