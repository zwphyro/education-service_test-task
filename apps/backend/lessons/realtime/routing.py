from django.urls import re_path

from lessons.realtime.consumers import LessonEventsConsumer


websocket_urlpatterns = [
    re_path(
        r"^ws/lessons/(?P<session_id>[0-9a-f-]+)/$",
        LessonEventsConsumer.as_asgi(),
    ),
]
