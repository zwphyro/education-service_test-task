from fastapi import FastAPI

from src.api import router
from src.check_answer.exception_handlers import register_exception_handlers

app = FastAPI(
    title="ML Service API",
    root_path="/api/v1",
)

register_exception_handlers(app)

app.include_router(router)
