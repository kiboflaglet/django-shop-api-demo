"""A practice payment provider: the webhook is signed with a shared secret, as Stripe does."""

import hashlib
import hmac
import os
import time

SECRET = os.environ.get("PAYMENT_WEBHOOK_SECRET", "practice-only-secret")
TOLERANCE = 300  # seconds


def sign(body: bytes, timestamp: int) -> str:
    return hmac.new(SECRET.encode(), f"{timestamp}.".encode() + body, hashlib.sha256).hexdigest()


def header(body: bytes) -> str:
    now = int(time.time())
    return f"t={now},v1={sign(body, now)}"


def is_genuine(body: bytes, value: str) -> bool:
    try:
        parts = dict(part.split("=", 1) for part in value.split(","))
        timestamp = int(parts["t"])
        given = parts["v1"]
    except (KeyError, ValueError):
        return False
    fresh = abs(time.time() - timestamp) <= TOLERANCE
    return fresh and hmac.compare_digest(sign(body, timestamp), given)
