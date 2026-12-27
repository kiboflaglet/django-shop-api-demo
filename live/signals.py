from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from django.db import transaction
from django.db.models.signals import post_save
from django.dispatch import receiver

from orders.models import Order


@receiver(post_save, sender=Order)
def tell_watchers(sender, instance, **kwargs):
    message = {"type": "order.status", "status": instance.get_status_display()}
    send = lambda: async_to_sync(get_channel_layer().group_send)(f"order_{instance.pk}", message)
    transaction.on_commit(send, robust=True)
