from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, render

from orders.models import Order


@login_required
def order_page(request, pk):
    orders = Order.objects.all() if request.user.is_staff else request.user.orders.all()
    return render(request, "live/order.html", {"order": get_object_or_404(orders, pk=pk)})
