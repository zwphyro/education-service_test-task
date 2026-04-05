from channels.generic.websocket import AsyncJsonWebsocketConsumer

from lessons.realtime.events import lesson_group_name


class LessonEventsConsumer(AsyncJsonWebsocketConsumer):
    async def connect(self) -> None:
        self.session_id = self.scope["url_route"]["kwargs"]["session_id"]
        self.group_name = lesson_group_name(self.session_id)
        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code: int) -> None:
        await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def lesson_event(self, event: dict) -> None:
        await self.send_json({"event": event["event"], "data": event["data"]})
