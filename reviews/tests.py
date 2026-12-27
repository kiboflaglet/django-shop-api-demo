from django.contrib.auth.models import User
from django.core.cache import cache
from rest_framework.test import APITestCase

from catalog.models import Category, Product


class ReviewTests(APITestCase):
    def setUp(self):
        cache.clear()
        fruit = Category.objects.create(name="Meyvə")
        self.apple = Product.objects.create(category=fruit, name="Alma", price=2, stock=5)
        Product.objects.create(category=fruit, name="Nar", price=5, stock=3)
        Product.objects.create(category=fruit, name="Heyva", price=4, stock=0)
        self.aysel = User.objects.create_user("aysel")
        self.url = f"/api/products/{self.apple.pk}/reviews/"

    def test_one_review_each_and_the_average(self):
        self.client.force_authenticate(self.aysel)
        self.assertEqual(self.client.post(self.url, {"rating": 2}).status_code, 201)
        self.assertEqual(self.client.post(self.url, {"rating": 4}).status_code, 200)
        self.client.force_authenticate(User.objects.create_user("murad"))
        self.client.post(self.url, {"rating": 5})
        data = self.client.get(f"/api/products/{self.apple.pk}/rating/").data
        self.assertEqual(data, {"average": 4.5, "count": 2})

    def test_rating_out_of_range(self):
        self.client.force_authenticate(self.aysel)
        self.assertEqual(self.client.post(self.url, {"rating": 9}).status_code, 400)

    def test_only_the_owner_deletes(self):
        self.client.force_authenticate(self.aysel)
        review = self.client.post(self.url, {"rating": 3}).data["id"]
        self.client.force_authenticate(User.objects.create_user("murad"))
        self.assertEqual(self.client.delete(f"/api/reviews/{review}/").status_code, 404)

    def test_related_are_in_stock_neighbours(self):
        names = [p["name"] for p in self.client.get(f"/api/products/{self.apple.pk}/related/").data]
        self.assertEqual(names, ["Nar"])

    def test_wishlist(self):
        self.client.force_authenticate(self.aysel)
        for _ in range(2):
            self.client.put(f"/api/wishlist/{self.apple.pk}/")
        self.assertEqual(len(self.client.get("/api/wishlist/").data), 1)
        self.client.delete(f"/api/wishlist/{self.apple.pk}/")
        self.assertEqual(self.client.get("/api/wishlist/").data, [])
