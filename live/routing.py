from django.urls import path

from . import consumers

websocket_urlpatterns = [path("ws/orders/<int:pk>/", consumers.OrderConsumer.as_asgi())]
