import io
import os
from unittest import mock

import boto3
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from moto import mock_aws
from PIL import Image
from rest_framework.test import APITestCase

from .models import Category, Product

FAKE_KEYS = {"AWS_ACCESS_KEY_ID": "test", "AWS_SECRET_ACCESS_KEY": "test", "S3_ENDPOINT_URL": ""}


def png():
    buffer = io.BytesIO()
    Image.new("RGB", (40, 40), "red").save(buffer, "PNG")
    return SimpleUploadedFile("alma.png", buffer.getvalue(), "image/png")


@mock.patch.dict(os.environ, FAKE_KEYS)
@mock_aws
class ImageTests(APITestCase):
    def setUp(self):
        boto3.client("s3", region_name="us-east-1").create_bucket(Bucket="shop-images")
        category = Category.objects.create(name="Meyvə")
        self.product = Product.objects.create(category=category, name="Alma", price=2)
        self.url = f"/api/products/{self.product.pk}/image/"
        self.client.force_authenticate(User.objects.create_user("boss", is_staff=True))

    def keys(self):
        files = boto3.client("s3", region_name="us-east-1").list_objects_v2(Bucket="shop-images")
        return [item["Key"] for item in files.get("Contents", [])]

    def test_upload_replace_delete(self):
        self.assertEqual(self.client.post(self.url, {"image": png()}).status_code, 200)
        first = self.keys()
        self.assertEqual(len(first), 1)
        self.client.post(self.url, {"image": png()})
        self.assertNotEqual(self.keys(), first)  # the old file is gone
        self.assertEqual(len(self.keys()), 1)
        self.client.delete(self.url)
        self.assertEqual(self.keys(), [])

    def test_not_an_image(self):
        fake = SimpleUploadedFile("virus.png", b"hello", "image/png")
        self.assertEqual(self.client.post(self.url, {"image": fake}).status_code, 400)
        self.assertEqual(self.keys(), [])

    def test_customer_cannot_upload(self):
        self.client.force_authenticate(User.objects.create_user("aysel"))
        self.assertEqual(self.client.post(self.url, {"image": png()}).status_code, 403)
