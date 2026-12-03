from django.test import TestCase
from django.urls import reverse

from tests.factories import create_customer


class LoginViewTests(TestCase):
    def setUp(self):
        self.password = "senha-segura-123"
        self.customer = create_customer(password=self.password)

    def test_get_renders_login_template(self):
        response = self.client.get(reverse("customer:login"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "customer/login.html")
        self.assertIn("form", response.context)

    def test_authenticated_user_is_redirected_to_index(self):
        self.client.force_login(self.customer)

        response = self.client.get(reverse("customer:login"))

        self.assertRedirects(response, reverse("product:index"))

    def test_valid_credentials_authenticate_and_redirect_to_index(self):
        response = self.client.post(
            reverse("customer:login"),
            {"username": self.customer.username, "password": self.password},
        )

        self.assertRedirects(response, reverse("product:index"))
        self.assertEqual(int(self.client.session["_auth_user_id"]), self.customer.pk)

    def test_invalid_credentials_render_form_with_errors(self):
        response = self.client.post(
            reverse("customer:login"),
            {"username": self.customer.username, "password": "senha-errada"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "customer/login.html")
        self.assertTrue(response.context["form"].errors)

    def test_safe_next_url_is_honored(self):
        response = self.client.post(
            reverse("customer:login"),
            {
                "username": self.customer.username,
                "password": self.password,
                "next": reverse("cart:detail"),
            },
        )

        self.assertRedirects(response, reverse("cart:detail"))

    def test_external_next_url_is_ignored(self):
        response = self.client.post(
            reverse("customer:login"),
            {
                "username": self.customer.username,
                "password": self.password,
                "next": "https://evil.example.com/",
            },
        )

        self.assertRedirects(response, reverse("product:index"))


class LogoutViewTests(TestCase):
    def setUp(self):
        self.customer = create_customer()
        self.client.force_login(self.customer)

    def test_post_logs_user_out_and_renders_template(self):
        response = self.client.post(reverse("customer:logout"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "customer/logout.html")
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_get_is_not_allowed(self):
        response = self.client.get(reverse("customer:logout"))

        self.assertEqual(response.status_code, 405)


class PasswordResetViewTests(TestCase):
    def test_get_renders_password_reset_template(self):
        response = self.client.get(reverse("customer:password_reset"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "customer/password_reset.html")
