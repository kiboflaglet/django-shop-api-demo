"""Product pictures in S3-compatible storage (Cloudflare R2 or AWS S3)."""

import os
import uuid

import boto3
from PIL import Image, UnidentifiedImageError
from rest_framework.exceptions import ValidationError

BUCKET = os.environ.get("S3_BUCKET", "shop-images")
MAX_BYTES = 2 * 1024 * 1024
TYPES = {"JPEG": ("jpg", "image/jpeg"), "PNG": ("png", "image/png"), "WEBP": ("webp", "image/webp")}


def client():
    # S3_ENDPOINT_URL is needed for R2; leave it empty for AWS S3.
    return boto3.client(
        "s3",
        endpoint_url=os.environ.get("S3_ENDPOINT_URL") or None,
        region_name=os.environ.get("S3_REGION", "auto" if os.environ.get("S3_ENDPOINT_URL") else "us-east-1"),
    )


def check_image(file):
    if file.size > MAX_BYTES:
        raise ValidationError({"image": "Şəkil 2 MB-dan böyük olmamalıdır."})
    try:
        picture = Image.open(file)
        picture.verify()
    except (UnidentifiedImageError, OSError, SyntaxError):
        raise ValidationError({"image": "Bu fayl şəkil deyil."})
    if picture.format not in TYPES:
        raise ValidationError({"image": "Yalnız JPG, PNG və WebP."})
    file.seek(0)
    return TYPES[picture.format]


def upload_image(file):
    extension, content_type = check_image(file)
    key = f"products/{uuid.uuid4().hex}.{extension}"  # never the name the user sent
    client().upload_fileobj(file, BUCKET, key, ExtraArgs={"ContentType": content_type})
    return key


def delete_image(key):
    client().delete_object(Bucket=BUCKET, Key=key)


def image_url(key):
    return f"{os.environ.get('S3_PUBLIC_URL', '').rstrip('/')}/{key}" if key else None
