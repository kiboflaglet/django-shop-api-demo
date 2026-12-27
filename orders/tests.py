import json
from unittest import mock

from django.contrib.auth.models import User
from django.core import mail
from rest_framework.test import APITestCase

from catalog.models import Category, Product

from . import payments
from .models import Order


class OrderTests(APITestCase):
    def setUp(self):
        fruit = Category.objects.create(name="Meyvə")
        self.apple = Product.objects.create(category=fruit, name="Alma", price="2.50", stock=5)
        self.user = User.objects.create_user("aysel", "aysel@example.com")
        self.client.force_authenticate(self.user)

    def buy(self, quantity):
        data = {"address": "Bakı", "items": [{"product": self.apple.pk, "quantity": quantity}]}
        with self.captureOnCommitCallbacks(execute=True):
            return self.client.post("/api/orders/", data, format="json")

    def stock(self):
        self.apple.refresh_from_db()
        return self.apple.stock

    def test_order_takes_stock_and_sends_email(self):
        response = self.buy(2)
        self.assertEqual((response.status_code, response.data["total"]), (201, "5.00"))
        self.assertEqual(self.stock(), 3)
        self.assertIn("Alma × 2 = 5.00 AZN", mail.outbox[0].body)

    def test_not_enough_stock_changes_nothing(self):
        self.assertEqual(self.buy(9).status_code, 400)
        self.assertEqual((self.stock(), Order.objects.count(), len(mail.outbox)), (5, 0, 0))

    def test_cancel_returns_stock_once(self):
        order = self.buy(2).data["id"]
        self.assertEqual(self.client.post(f"/api/orders/{order}/cancel/").status_code, 200)
        self.assertEqual(self.client.post(f"/api/orders/{order}/cancel/").status_code, 400)
        self.assertEqual(self.stock(), 5)

    def test_others_cannot_see_it(self):
        order = self.buy(1).data["id"]
        self.client.force_authenticate(User.objects.create_user("murad"))
        self.assertEqual(self.client.get(f"/api/orders/{order}/").status_code, 404)

    def webhook(self, event, signature=None):
        body = json.dumps(event).encode()
        return self.client.post(
            "/api/payments/webhook/", body, content_type="application/json",
            headers={"Payment-Signature": signature or payments.header(body)},
        )

    def test_webhook_marks_paid_once(self):
        order = self.buy(2).data["id"]
        event = {"id": "evt_1", "type": "payment.succeeded", "order": order, "amount": "5.00"}
        self.assertEqual(self.webhook(event).status_code, 200)
        self.assertEqual(self.webhook(event).status_code, 200)  # sent twice
        self.assertEqual(Order.objects.get(pk=order).status, "paid")
        self.assertEqual(Order.objects.get(pk=order).payments.count(), 1)

    def test_forged_webhook_is_refused(self):
        order = self.buy(2).data["id"]
        event = {"id": "evt_2", "type": "payment.succeeded", "order": order, "amount": "5.00"}
        self.assertEqual(self.webhook(event, "t=1,v1=abc").status_code, 400)
        self.assertEqual(Order.objects.get(pk=order).status, "new")

    @mock.patch.dict("os.environ", {"TELEGRAM_BOT_TOKEN": "test-token", "TELEGRAM_CHAT_ID": "1"})
    @mock.patch("orders.notify.requests.post")
    def test_telegram_message(self, post):
        self.buy(1)
        self.assertIn("Yeni sifariş!", post.call_args.kwargs["json"]["text"])

    @mock.patch("orders.notify.send_mail", side_effect=OSError)
    def test_broken_mail_does_not_lose_the_order(self, send):
        with self.assertLogs("orders.notify", "ERROR"):
            self.assertEqual(self.buy(1).status_code, 201)
