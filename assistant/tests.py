from types import SimpleNamespace
from unittest import mock

import anthropic
from django.contrib.auth.models import User
from django.core.cache import cache
from rest_framework.test import APITestCase

from catalog.models import Category, Product

from .models import Usage


def reply(text, stop_reason="end_turn"):
    return SimpleNamespace(
        content=[SimpleNamespace(type="text", text=text)],
        stop_reason=stop_reason,
        usage=SimpleNamespace(input_tokens=200, output_tokens=40),
    )


@mock.patch("assistant.service.anthropic.Anthropic")
class AssistantTests(APITestCase):
    def setUp(self):
        cache.clear()
        fruit = Category.objects.create(name="Meyvə")
        Product.objects.create(category=fruit, name="Alma", price="2.50", stock=5)
        Product.objects.create(category=fruit, name="Heyva", price="4.00", stock=0)
        self.client.force_authenticate(User.objects.create_user("aysel"))

    def ask(self):
        return self.client.post("/api/assistant/", {"message": "Nə var?"})

    def test_answer_and_token_count(self, anthropic_class):
        create = anthropic_class.return_value.beta.messages.create
        create.return_value = reply("Alma var.")
        self.assertEqual(self.ask().data, {"answer": "Alma var."})
        system = create.call_args.kwargs["system"]
        self.assertIn("Alma", system)
        self.assertNotIn("Heyva", system)  # out of stock
        usage = Usage.objects.get()
        self.assertEqual((usage.input_tokens, usage.output_tokens), (200, 40))

    def test_daily_limit(self, anthropic_class):
        with mock.patch("assistant.service.DAILY_TOKEN_LIMIT", 100):
            anthropic_class.return_value.beta.messages.create.return_value = reply("ok")
            self.assertEqual(self.ask().status_code, 200)
            self.assertEqual(self.ask().status_code, 429)

    def test_api_down(self, anthropic_class):
        error = anthropic.APIConnectionError(request=mock.Mock())
        anthropic_class.return_value.beta.messages.create.side_effect = error
        with self.assertLogs("assistant.views", "ERROR"):
            self.assertEqual(self.ask().status_code, 503)
