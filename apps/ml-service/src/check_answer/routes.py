from typing import Annotated
from fastapi import APIRouter, Depends, status

from src.check_answer.enums import CheckEnum
from src.check_answer.schemas import CheckResponseRequestSchema
from src.check_answer.service import CheckAnswerService
from src.schemas import HTTPExceptionSchema


def get_check_answer_service():
    return CheckAnswerService()


CheckAnswerServiceDependency = Annotated[
    CheckAnswerService, Depends(get_check_answer_service)
]

router = APIRouter()


@router.post(
    "/",
    response_model=CheckEnum,
    responses={status.HTTP_500_INTERNAL_SERVER_ERROR: {"model": HTTPExceptionSchema}},
)
async def check_response(
    request: CheckResponseRequestSchema, service: CheckAnswerServiceDependency
):
    return await service.check_response(request.system_question, request.user_answer)
