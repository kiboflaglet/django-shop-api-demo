from django.urls import path

from . import views

urlpatterns = [
    path("products/<int:pk>/reviews/", views.ReviewList.as_view()),
    path("products/<int:pk>/rating/", views.Rating.as_view()),
    path("products/<int:pk>/related/", views.Related.as_view()),
    path("reviews/<int:pk>/", views.ReviewDetail.as_view()),
    path("wishlist/", views.Wishlist.as_view()),
    path("wishlist/<int:pk>/", views.WishlistToggle.as_view()),
]
