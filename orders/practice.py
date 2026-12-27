"""The "bank page" of the practice provider. It exists only while DEBUG is on."""

import json
import uuid

from django.conf import settings
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.test import RequestFactory

from . import payments
from .models import Order
from .views import payment_webhook


def pay(request, pk):
    if not settings.DEBUG:
        raise Http404
    order = get_object_or_404(Order, pk=pk)
    if request.method == "POST":
        event = {"id": f"evt_{uuid.uuid4().hex}", "type": "payment.succeeded", "order": order.pk, "amount": str(order.total)}
        body = json.dumps(event).encode()
        payment_webhook(RequestFactory().post(
            "/api/payments/webhook/", body, content_type="application/json",
            headers={"Payment-Signature": payments.header(body)},
        ))
        return redirect("practice-pay", pk=pk)
    return render(request, "orders/pay.html", {"order": order})
