"""Messages about a new order: email, and Telegram when a bot token is set."""

import logging
import os

import requests
from django.core.mail import send_mail

logger = logging.getLogger(__name__)


def order_text(order):
    lines = [f"{item.name} × {item.quantity} = {item.price * item.quantity} AZN" for item in order.items.all()]
    return f"Sifariş #{order.pk}\n" + "\n".join(lines) + f"\nCəmi: {order.total} AZN"


def send_telegram(text):
    token, chat = os.environ.get("TELEGRAM_BOT_TOKEN"), os.environ.get("TELEGRAM_CHAT_ID")
    if not token or not chat:
        return
    response = requests.post(
        f"https://api.telegram.org/bot{token}/sendMessage", json={"chat_id": chat, "text": text}, timeout=5
    )
    response.raise_for_status()


def order_created(order):
    # A failed message must not fail the order.
    try:
        if order.user.email:
            send_mail(f"Sifarişiniz qəbul edildi: #{order.pk}", order_text(order), None, [order.user.email])
        send_telegram("Yeni sifariş!\n" + order_text(order))
    except Exception:
        # Not logger.exception: a requests error message contains the bot token.
        logger.error("Could not send the notification for order %s", order.pk)
