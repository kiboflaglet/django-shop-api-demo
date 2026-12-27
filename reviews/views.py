from django.db.models import Avg, Count
from django.shortcuts import get_object_or_404
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from catalog.models import Product
from catalog.serializers import ProductSerializer

from .models import Review, WishlistItem
from .serializers import ReviewSerializer


class ReviewList(generics.ListCreateAPIView):
    serializer_class = ReviewSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    filter_backends = []

    def get_queryset(self):
        return Review.objects.filter(product_id=self.kwargs["pk"]).select_related("user")

    def create(self, request, *args, **kwargs):
        product = get_object_or_404(Product, pk=self.kwargs["pk"])
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        # One review per user: sending again changes the old one.
        review, created = Review.objects.update_or_create(
            product=product, user=request.user, defaults=serializer.validated_data
        )
        code = status.HTTP_201_CREATED if created else status.HTTP_200_OK
        return Response(self.get_serializer(review).data, status=code)


class ReviewDetail(generics.DestroyAPIView):
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        return Review.objects.all() if user.is_staff else Review.objects.filter(user=user)


class Rating(APIView):
    def get(self, request, pk):
        get_object_or_404(Product, pk=pk)
        return Response(Review.objects.filter(product_id=pk).aggregate(average=Avg("rating"), count=Count("id")))


class Related(generics.ListAPIView):
    serializer_class = ProductSerializer
    pagination_class = None
    filter_backends = []

    def get_queryset(self):
        product = get_object_or_404(Product, pk=self.kwargs["pk"])
        return (
            Product.objects.filter(category=product.category, stock__gt=0)
            .exclude(pk=product.pk)
            .select_related("category")[:4]
        )


class Wishlist(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        products = Product.objects.filter(wishlistitem__user=request.user).select_related("category")
        return Response(ProductSerializer(products, many=True).data)


class WishlistToggle(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def put(self, request, pk):
        WishlistItem.objects.get_or_create(user=request.user, product=get_object_or_404(Product, pk=pk))
        return Response(status=status.HTTP_204_NO_CONTENT)

    def delete(self, request, pk):
        WishlistItem.objects.filter(user=request.user, product_id=pk).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
