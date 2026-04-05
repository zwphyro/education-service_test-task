from django.urls import path

from lessons.api.views.interaction import InteractionCreateAPIView
from lessons.api.views.lesson import (
    LessonNextQuestionAPIView,
    LessonStartAPIView,
    LessonStateAPIView,
)


urlpatterns = [
    path("lessons/start/", LessonStartAPIView.as_view(), name="lesson-start"),
    path(
        "lessons/<uuid:session_id>/state/",
        LessonStateAPIView.as_view(),
        name="lesson-state",
    ),
    path(
        "lessons/<uuid:session_id>/next-question/",
        LessonNextQuestionAPIView.as_view(),
        name="lesson-next-question",
    ),
    path("interactions/", InteractionCreateAPIView.as_view(), name="interaction-create"),
]
