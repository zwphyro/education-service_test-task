from pydantic import BaseModel


class SystemQuestionSchema(BaseModel):
    id: int
    question: str
    correct_answer: str


class CheckResponseRequestSchema(BaseModel):
    system_question: SystemQuestionSchema
    user_answer: str
