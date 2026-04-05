from fastapi import FastAPI, status
from fastapi.responses import JSONResponse

from src.check_answer.exceptions import LLMUnavailableException


def register_exception_handlers(app: FastAPI):
    @app.exception_handler(LLMUnavailableException)
    def llm_unavailable_exception_handler(_, exception: LLMUnavailableException):
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"detail": str(exception)},
        )
