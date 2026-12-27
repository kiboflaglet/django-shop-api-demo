from django.contrib.auth.models import User
from django.core import mail
from django.core.cache import cache
from rest_framework.test import APITestCase

from catalog.models import Category

PASSWORD = "Qara-Pisik-2026"


class AuthTests(APITestCase):
    def setUp(self):
        cache.clear()  # throttle counters live in the cache

    def login(self, username):
        data = self.client.post("/api/auth/login/", {"username": username, "password": PASSWORD}).data
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {data['access']}")
        return data

    def test_register_stores_a_hash(self):
        response = self.client.post("/api/auth/register/", {"username": "aysel", "email": "aysel@example.com", "password": PASSWORD})
        self.assertEqual(response.status_code, 201)
        self.assertNotIn("password", response.data)
        self.assertTrue(User.objects.get(username="aysel").password.startswith("pbkdf2_sha256$"))

    def test_weak_password_is_refused(self):
        response = self.client.post("/api/auth/register/", {"username": "aysel", "password": "12345678"})
        self.assertEqual(response.status_code, 400)

    def test_me_needs_a_token(self):
        self.assertEqual(self.client.get("/api/auth/me/").status_code, 401)

    def test_roles(self):
        User.objects.create_user("aysel", password=PASSWORD)
        User.objects.create_user("boss", password=PASSWORD, is_staff=True)
        Category.objects.create(name="Meyvə")
        self.login("aysel")
        self.assertEqual(self.client.get("/api/auth/me/").data["role"], "customer")
        self.assertEqual(self.client.post("/api/categories/", {"name": "Tərəvəz"}).status_code, 403)
        self.login("boss")
        self.assertEqual(self.client.post("/api/categories/", {"name": "Tərəvəz"}).status_code, 201)

    def test_logout_ends_the_refresh_token(self):
        User.objects.create_user("aysel", password=PASSWORD)
        refresh = self.login("aysel")["refresh"]
        self.assertEqual(self.client.post("/api/auth/logout/", {"refresh": refresh}).status_code, 200)
        self.assertEqual(self.client.post("/api/auth/refresh/", {"refresh": refresh}).status_code, 401)

    def test_login_is_limited(self):
        codes = [self.client.post("/api/auth/login/", {"username": "x", "password": "y"}).status_code for _ in range(6)]
        self.assertEqual(codes, [401] * 5 + [429])


class AllauthTests(APITestCase):
    def test_signup_sends_a_confirmation_email(self):
        data = {"email": "leyla@example.com", "username": "leyla", "password1": PASSWORD, "password2": PASSWORD}
        response = self.client.post("/accounts/signup/", data)
        self.assertEqual(response.status_code, 302)
        self.assertEqual(mail.outbox[0].to, ["leyla@example.com"])

    def test_password_reset_email(self):
        User.objects.create_user("aysel", "aysel@example.com", PASSWORD)
        self.client.post("/accounts/password/reset/", {"email": "aysel@example.com"})
        self.assertIn("/accounts/password/reset/key/", mail.outbox[0].body)
