from django.db.models import ProtectedError
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.parsers import MultiPartParser
from rest_framework.response import Response

from accounts.permissions import IsAdminOrReadOnly

from .filters import ProductFilter
from .models import Category, Product
from .serializers import CategorySerializer, ProductSerializer
from .storage import delete_image, upload_image


class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.order_by("name")
    serializer_class = CategorySerializer
    permission_classes = [IsAdminOrReadOnly]

    def destroy(self, request, *args, **kwargs):
        try:
            return super().destroy(request, *args, **kwargs)
        except ProtectedError:
            return Response({"detail": "Bu kateqoriyada məhsul var."}, status=status.HTTP_409_CONFLICT)


class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.select_related("category")
    serializer_class = ProductSerializer
    filterset_class = ProductFilter
    search_fields = ["name", "tags__name"]
    ordering_fields = ["price", "name", "created_at"]
    permission_classes = [IsAdminOrReadOnly]

    @action(detail=True, methods=["post", "delete"], parser_classes=[MultiPartParser])
    def image(self, request, pk=None):
        product = self.get_object()
        old = product.image_key
        if request.method == "POST":
            if "image" not in request.FILES:
                return Response({"image": "Fayl göndərilməyib."}, status=status.HTTP_400_BAD_REQUEST)
            product.image_key = upload_image(request.FILES["image"])
        else:
            product.image_key = ""
        product.save(update_fields=["image_key"])
        if old:
            delete_image(old)
        return Response(self.get_serializer(product).data)
