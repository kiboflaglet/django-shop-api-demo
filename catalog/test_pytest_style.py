import pytest

from catalog.models import Category, Product


@pytest.fixture
def apple(db):
    fruit = Category.objects.create(name="Meyvə")
    return Product.objects.create(category=fruit, name="Alma", price="2.50", stock=5)


def test_product_is_listed(client, apple):
    response = client.get("/api/products/")
    assert response.json()["results"][0]["name"] == "Alma"


@pytest.mark.parametrize("price", ["0", "-1"])
def test_price_must_be_positive(admin_client, apple, price):
    response = admin_client.patch(f"/api/products/{apple.pk}/", {"price": price}, content_type="application/json")
    assert response.status_code == 400
