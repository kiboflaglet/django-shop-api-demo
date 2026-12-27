from channels.db import database_sync_to_async
from channels.testing import WebsocketCommunicator
from django.contrib.auth.models import User
from django.test import TransactionTestCase

from orders.models import Order

from .consumers import OrderConsumer


def socket(user, order):
    communicator = WebsocketCommunicator(OrderConsumer.as_asgi(), f"/ws/orders/{order.pk}/")
    communicator.scope["user"] = user
    communicator.scope["url_route"] = {"kwargs": {"pk": order.pk}}
    return communicator


class LiveOrderTests(TransactionTestCase):
    def setUp(self):
        self.aysel = User.objects.create_user("aysel")
        self.murad = User.objects.create_user("murad")
        self.order = Order.objects.create(user=self.aysel, address="Bakı")

    async def test_chat_and_status_reach_the_owner(self):
        client = socket(self.aysel, self.order)
        self.assertTrue((await client.connect())[0])
        await client.send_json_to({"text": "Salam"})
        self.assertEqual(await client.receive_json_from(), {"kind": "chat", "user": "aysel", "text": "Salam"})
        self.order.status = "paid"
        await database_sync_to_async(self.order.save)()
        self.assertEqual(await client.receive_json_from(), {"kind": "status", "status": "Ödənilib"})
        await client.disconnect()

    async def test_stranger_is_refused(self):
        client = socket(self.murad, self.order)
        self.assertFalse((await client.connect())[0])
