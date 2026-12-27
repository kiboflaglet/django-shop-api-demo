import json
from decimal import Decimal

from django.db import IntegrityError, transaction
from django.shortcuts import get_object_or_404
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from . import payments
from .models import Order, Payment
from .serializers import CheckoutSerializer, OrderSerializer
from .services import change_status, create_order


class OrderViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = []

    def get_queryset(self):
        orders = Order.objects.prefetch_related("items")
        return orders if self.request.user.is_staff else orders.filter(user=self.request.user)

    def create(self, request):
        data = CheckoutSerializer(data=request.data)
        data.is_valid(raise_exception=True)
        order = create_order(request.user, data.validated_data["address"], data.validated_data["items"])
        return Response(OrderSerializer(order).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"])
    def cancel(self, request, pk=None):
        return Response(OrderSerializer(change_status(self.get_object(), Order.Status.CANCELLED)).data)

    @action(detail=True, methods=["post"], url_path="status", permission_classes=[permissions.IsAdminUser])
    def set_status(self, request, pk=None):
        order = change_status(self.get_object(), request.data.get("status", ""))
        return Response(OrderSerializer(order).data)


@csrf_exempt  # the provider has no cookie of ours; the signature is the check
@require_POST
def payment_webhook(request):
    if not payments.is_genuine(request.body, request.headers.get("Payment-Signature", "")):
        return JsonResponse({"detail": "bad signature"}, status=400)
    event = json.loads(request.body)
    if event["type"] != "payment.succeeded":
        return JsonResponse({"received": True})
    order = get_object_or_404(Order, pk=event["order"])
    if Decimal(event["amount"]) != order.total:
        return JsonResponse({"detail": "wrong amount"}, status=400)
    try:
        with transaction.atomic():
            Payment.objects.create(order=order, event_id=event["id"], amount=order.total)
            change_status(order, Order.Status.PAID)
    except IntegrityError:
        pass  # this event was already handled
    return JsonResponse({"received": True})
