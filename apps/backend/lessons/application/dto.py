from dataclasses import dataclass

from lessons.domain.questions import QuestionDefinition
from lessons.models import InteractionRecord, LessonSession


@dataclass(frozen=True)
class StartLessonResult:
    session: LessonSession
    question: QuestionDefinition


@dataclass(frozen=True)
class SubmitAnswerResult:
    interaction: InteractionRecord
    checking_started: bool


@dataclass(frozen=True)
class NextQuestionResult:
    session: LessonSession
    question: QuestionDefinition | None
    status: str
