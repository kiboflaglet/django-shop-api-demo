from channels.db import database_sync_to_async
from channels.generic.websocket import AsyncJsonWebsocketConsumer

from orders.models import Order


class OrderConsumer(AsyncJsonWebsocketConsumer):
    """Status of one order and the chat about it. Only its owner and staff may join."""

    async def connect(self):
        user = self.scope["user"]
        order_id = self.scope["url_route"]["kwargs"]["pk"]
        if not user.is_authenticated or not await self.may_see(user, order_id):
            await self.close(code=4403)
            return
        self.group = f"order_{order_id}"
        await self.channel_layer.group_add(self.group, self.channel_name)
        await self.accept()

    async def disconnect(self, code):
        if hasattr(self, "group"):
            await self.channel_layer.group_discard(self.group, self.channel_name)

    async def receive_json(self, content):
        text = str(content.get("text", "")).strip()[:500]
        if text:
            message = {"type": "chat.message", "user": self.scope["user"].username, "text": text}
            await self.channel_layer.group_send(self.group, message)

    # A group message of type "chat.message" calls chat_message, "order.status" calls order_status.
    async def chat_message(self, event):
        await self.send_json({"kind": "chat", "user": event["user"], "text": event["text"]})

    async def order_status(self, event):
        await self.send_json({"kind": "status", "status": event["status"]})

    @database_sync_to_async
    def may_see(self, user, order_id):
        orders = Order.objects.filter(pk=order_id)
        return (orders if user.is_staff else orders.filter(user=user)).exists()
