from django.contrib import admin

from .models import Category, Product, ProductImage, ProductVariant, Tag


class VariantInline(admin.TabularInline):
    model = ProductVariant
    extra = 0


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ["name", "category", "price", "stock"]
    list_filter = ["category"]
    search_fields = ["name"]
    list_editable = ["price", "stock"]
    list_select_related = ["category"]
    inlines = [VariantInline]


admin.site.register([Category, Tag, ProductImage])
