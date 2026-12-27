from django.urls import path

from .views import Assistant

urlpatterns = [path("assistant/", Assistant.as_view())]
