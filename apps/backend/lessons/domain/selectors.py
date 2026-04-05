from lessons.infrastructure.repositories import get_current_interaction
from lessons.models import LessonSession


def get_session_current_interaction(session: LessonSession):
    return get_current_interaction(session)
