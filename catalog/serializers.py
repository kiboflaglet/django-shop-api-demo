from rest_framework import serializers

from .models import Category, Product
from .storage import image_url


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name"]


class ProductSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)
    image_url = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = ["id", "name", "price", "stock", "category", "category_name", "image_url"]

    def get_image_url(self, product) -> str | None:
        return image_url(product.image_key)

    def validate_price(self, value):
        if value <= 0:
            raise serializers.ValidationError("Qiymət müsbət olmalıdır.")
        return value
