from django.db import transaction
from rest_framework.exceptions import ValidationError

from catalog.models import Product

from .models import Order, OrderItem
from .tasks import send_order_messages


@transaction.atomic
def create_order(user, address, lines):
    """lines: [{"product": id, "quantity": n}]. Prices and stock come from the database, never from the browser."""
    wanted = {}
    for line in lines:
        wanted[line["product"]] = wanted.get(line["product"], 0) + line["quantity"]
    # Lock the rows, so two buyers cannot take the last one.
    products = {p.pk: p for p in Product.objects.select_for_update().filter(pk__in=wanted).order_by("pk")}
    if len(products) != len(wanted):
        raise ValidationError({"items": "Məhsul tapılmadı."})
    order = Order.objects.create(user=user, address=address)
    total = 0
    for pk, quantity in wanted.items():
        product = products[pk]
        if product.stock < quantity:
            raise ValidationError({"items": f"{product.name}: stokda yalnız {product.stock} ədəd var."})
        product.stock -= quantity
        product.save(update_fields=["stock"])
        OrderItem.objects.create(order=order, product=product, name=product.name, price=product.price, quantity=quantity)
        total += product.price * quantity
    order.total = total
    order.save(update_fields=["total"])
    # Tell people only after the order is really saved.
    # robust: a stopped broker must not turn a saved order into an error page.
    transaction.on_commit(lambda: send_order_messages.delay(order.pk), robust=True)
    return order


@transaction.atomic
def change_status(order, new_status):
    order = Order.objects.select_for_update().get(pk=order.pk)
    if new_status not in Order.ALLOWED[order.status]:
        raise ValidationError({"status": f"'{order.status}' statusundan '{new_status}' olmaz."})
    order.status = new_status
    order.save(update_fields=["status"])
    if new_status == Order.Status.CANCELLED:
        for item in order.items.all():
            product = Product.objects.select_for_update().get(pk=item.product_id)
            product.stock += item.quantity
            product.save(update_fields=["stock"])
    return order
