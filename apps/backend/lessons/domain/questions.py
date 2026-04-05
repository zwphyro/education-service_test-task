from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class QuestionDefinition:
    id: int
    order: int
    question: str
    correct_answer: str


QUESTION_BANK = [
    QuestionDefinition(
        id=1,
        order=1,
        question="Сколько будет 2 + 2?",
        correct_answer="4",
    ),
    QuestionDefinition(
        id=2,
        order=2,
        question="Столица Франции?",
        correct_answer="Париж",
    ),
    QuestionDefinition(
        id=3,
        order=3,
        question="Какой язык программирования используется в Django по умолчанию?",
        correct_answer="Python",
    ),
    QuestionDefinition(
        id=4,
        order=4,
        question="Сколько дней в неделе?",
        correct_answer="7",
    ),
    QuestionDefinition(
        id=5,
        order=5,
        question="Как называется ближайшая к Земле звезда?",
        correct_answer="Солнце",
    ),
]

QUESTIONS_BY_ORDER = {question.order: question for question in QUESTION_BANK}
QUESTIONS_BY_ID = {question.id: question for question in QUESTION_BANK}


def get_question_by_order(order: int) -> QuestionDefinition | None:
    return QUESTIONS_BY_ORDER.get(order)


def get_question_by_id(question_id: int) -> QuestionDefinition | None:
    return QUESTIONS_BY_ID.get(question_id)


def get_next_question(order: int | None) -> QuestionDefinition | None:
    next_order = 1 if order is None else order + 1
    return get_question_by_order(next_order)


def serialize_question(question: QuestionDefinition) -> dict[str, int | str]:
    payload = asdict(question)
    payload["question_text"] = payload.pop("question")
    return payload
