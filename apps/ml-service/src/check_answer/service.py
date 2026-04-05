import asyncio
from random import random

from src.check_answer.enums import CheckEnum
from src.check_answer.exceptions import LLMUnavailableException
from src.check_answer.schemas import SystemQuestionSchema


class CheckAnswerService:
    async def check_response(
        self, system_question: SystemQuestionSchema, user_response: str
    ):
        await asyncio.sleep(5)

        if random() < (1 / 3):
            raise LLMUnavailableException("Something went wrong")

        if (
            system_question.correct_answer.lower().strip()
            != user_response.lower().strip()
        ):
            return CheckEnum.INCORRECT

        return CheckEnum.CORRECT
