from django.urls import path

from . import views

urlpatterns = [
    path("salam/", views.hello, name="hello"),
    path("", views.product_list, name="product-list"),
]
