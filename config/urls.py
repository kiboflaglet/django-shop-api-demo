from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from rest_framework.routers import DefaultRouter

from catalog.api import CategoryViewSet, ProductViewSet
from live.views import order_page
from orders.practice import pay

router = DefaultRouter()
router.register("categories", CategoryViewSet)
router.register("products", ProductViewSet)

urlpatterns = [
    path("admin/", admin.site.urls),
    path("orders/<int:pk>/live/", order_page),
    path("pay/<int:pk>/", pay, name="practice-pay"),
    path("accounts/", include("allauth.urls")),
    path("api/", include(router.urls)),
    path("api/auth/", include("accounts.urls")),
    path("api/", include("reviews.urls")),
    path("api/", include("orders.urls")),
    path("api/", include("assistant.urls")),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema")),
    path("", include("catalog.urls")),
]
