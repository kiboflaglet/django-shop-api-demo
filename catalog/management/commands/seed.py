from django.core.management.base import BaseCommand

from catalog.models import Category, Product, Tag

PRODUCTS = [
    ("Meyvə", "Alma", "2.50", 40, "yerli"),
    ("Meyvə", "Armud", "3.20", 15, "yerli"),
    ("Meyvə", "Nar", "5.00", 12, "yerli"),
    ("Meyvə", "Banan", "3.80", 30, "idxal"),
    ("Meyvə", "Kivi", "6.50", 0, "idxal"),
    ("Meyvə", "Heyva", "4.00", 7, "yerli"),
    ("Geyim", "Köynək", "25.00", 0, "yeni"),
    ("Geyim", "Şalvar", "45.00", 8, "yeni"),
    ("Geyim", "Papaq", "12.00", 20, "yeni"),
    ("Geyim", "Corab", "3.00", 100, "yerli"),
    ("İçki", "Nar şirəsi", "4.50", 25, "yerli"),
    ("İçki", "Alma şirəsi", "3.00", 18, "yerli"),
]


class Command(BaseCommand):
    help = "Adds practice products"

    def handle(self, *args, **options):
        for category_name, name, price, stock, tag_name in PRODUCTS:
            category, _ = Category.objects.get_or_create(name=category_name)
            product, _ = Product.objects.get_or_create(
                name=name, defaults={"category": category, "price": price, "stock": stock}
            )
            product.tags.add(Tag.objects.get_or_create(name=tag_name)[0])
        self.stdout.write(f"{Product.objects.count()} products")
