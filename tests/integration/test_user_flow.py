from django.test import TestCase
from django.urls import reverse

from cart.models import Cart
from tests.factories import create_customer, create_product


class UserFlowIntegrationTests(TestCase):
    def setUp(self):
        self.password = "senha-segura-123"
        self.customer = create_customer(password=self.password)
        self.product = create_product(name="Cafeteira", price="150.00")

    def test_user_flow_login_adds_item_and_completes_checkout(self):
        index = self.client.get(reverse("product:index"))
        self.assertContains(index, self.product.name)

        login = self.client.post(
            reverse("customer:login"),
            {"username": self.customer.username, "password": self.password},
        )
        self.assertRedirects(login, reverse("product:index"))

        add = self.client.post(reverse("cart:add", args=[self.product.pk]))
        self.assertEqual(add.json()["cart_count"], 1)

        cart_page = self.client.get(reverse("cart:user_detail"))
        self.assertContains(cart_page, self.product.name)

        completed = self.client.post(
            reverse("order:payment"), {"payment_method": "pix"}
        )
        self.assertTrue(completed.context["success"])
        self.assertFalse(Cart.objects.filter(customer=self.customer).exists())

    def test_user_flow_logout_ends_session(self):
        self.client.force_login(self.customer)

        response = self.client.post(reverse("customer:logout"))

        self.assertEqual(response.status_code, 200)
        self.assertNotIn("_auth_user_id", self.client.session)
