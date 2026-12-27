from celery import shared_task

from .models import Order
from .notify import order_created


@shared_task
def send_order_messages(order_id):
    # Pass the id, not the object: the worker reads the fresh row.
    order_created(Order.objects.select_related("user").get(pk=order_id))
