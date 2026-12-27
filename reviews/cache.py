from django.core.cache import cache
from django.db.models import Avg, Count
from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

from .models import Review


def key(product_id):
    return f"rating:{product_id}"


def rating(product_id):
    """The average is counted once and then read from the cache."""
    return cache.get_or_set(
        key(product_id),
        lambda: Review.objects.filter(product_id=product_id).aggregate(average=Avg("rating"), count=Count("id")),
        timeout=600,
    )


@receiver([post_save, post_delete], sender=Review)
def forget(sender, instance, **kwargs):
    cache.delete(key(instance.product_id))
