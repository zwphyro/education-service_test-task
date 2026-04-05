from fastapi import APIRouter

from src.check_answer.routes import router as check_answer_router


router = APIRouter()
router.include_router(check_answer_router, prefix="/check_answer")
