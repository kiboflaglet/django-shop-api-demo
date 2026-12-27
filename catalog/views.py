from django.http import HttpResponse
from django.shortcuts import render

PRODUCTS = [
    {"id": 1, "name": "Alma", "price": 2.5},
    {"id": 2, "name": "Nar", "price": 5},
]


def hello(request):
    return HttpResponse("Salam, Django!")


def product_list(request):
    return render(request, "catalog/list.html", {"products": PRODUCTS})
