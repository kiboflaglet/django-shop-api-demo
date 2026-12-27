from io import StringIO

from django.core.management import call_command
from rest_framework.test import APITestCase


class ProductListTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed", stdout=StringIO())

    def get(self, query=""):
        return self.client.get(f"/api/products/{query}")

    def test_pages_of_five(self):
        data = self.get().data
        self.assertEqual((data["count"], len(data["results"])), (12, 5))

    def test_search(self):
        self.assertEqual(self.get("?search=nar").data["count"], 2)

    def test_price_range_and_order(self):
        names = [p["name"] for p in self.get("?min_price=20&ordering=-price").data["results"]]
        self.assertEqual(names, ["Şalvar", "Köynək"])

    def test_missing_page(self):
        self.assertEqual(self.get("?page=99").status_code, 404)
