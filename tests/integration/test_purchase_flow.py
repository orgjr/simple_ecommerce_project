from decimal import Decimal

from django.test import TestCase
from django.urls import reverse

from cart.models import Cart
from tests.factories import create_customer, create_product


class GuestPurchaseFlowTests(TestCase):
    def setUp(self):
        self.notebook = create_product(name="Notebook", price="3000.00")
        self.mouse = create_product(name="Mouse", price="100.00")

    def test_guest_browses_adds_to_cart_and_pays(self):
        response = self.client.get(reverse("product:index"))
        self.assertContains(response, "Notebook")
        self.assertContains(response, "Mouse")

        first_add = self.client.post(reverse("cart:add", args=[self.notebook.pk]))
        self.assertEqual(first_add.json()["cart_count"], 1)

        second_add = self.client.post(reverse("cart:add", args=[self.mouse.pk]))
        third_add = self.client.post(reverse("cart:add", args=[self.mouse.pk]))
        self.assertEqual(second_add.json()["cart_count"], 2)
        self.assertEqual(third_add.json()["cart_count"], 3)

        cart = Cart.objects.get()
        self.assertEqual(cart.total_items(), 3)
        self.assertEqual(cart.total_price(), Decimal("3200.00"))

        cart_page = self.client.get(reverse("cart:detail"))
        self.assertContains(cart_page, "Notebook")
        self.assertContains(cart_page, "Mouse")
        self.assertContains(cart_page, "3200,00")

        payment_page = self.client.get(reverse("order:payment"))
        self.assertContains(payment_page, "Resumo do Pedido")
        self.assertContains(payment_page, "3200,00")

        completed = self.client.post(
            reverse("order:payment"), {"payment_method": "pix"}
        )
        self.assertTrue(completed.context["success"])
        self.assertContains(completed, "Pagamento Confirmado!")
        self.assertFalse(Cart.objects.exists())

        empty_cart = self.client.get(reverse("cart:detail"))
        self.assertContains(empty_cart, "Seu carrinho está vazio.")

    def test_guest_can_clear_cart_and_start_over(self):
        self.client.post(reverse("cart:add", args=[self.notebook.pk]))
        self.client.post(reverse("cart:add", args=[self.mouse.pk]))

        response = self.client.post(reverse("cart:clean"))

        self.assertRedirects(
            response, reverse("cart:detail"), fetch_redirect_response=False
        )
        self.assertFalse(Cart.objects.exists())
        self.assertEqual(
            self.client.get(reverse("cart:detail")).context["cart_total"], 0
        )


class AuthenticatedPurchaseFlowTests(TestCase):
    def setUp(self):
        self.product = create_product(name="Headset", price="250.00")

    def test_user_links_cart_adds_items_and_finishes_checkout(self):
        customer = create_customer()
        self.client.force_login(customer)

        self.client.post(reverse("cart:add", args=[self.product.pk]))
        self.client.post(reverse("cart:add", args=[self.product.pk]))

        cart_page = self.client.get(reverse("cart:user_detail"))
        self.assertContains(cart_page, "Headset")
        self.assertEqual(cart_page.context["cart"].total_items(), 2)

        payment_page = self.client.get(reverse("order:payment"))
        self.assertContains(payment_page, "Headset")

        completed = self.client.post(
            reverse("order:payment"), {"payment_method": "credit_card"}
        )

        self.assertTrue(completed.context["success"])
        self.assertIn("Cartão de Crédito", completed.context["message"])
        self.assertFalse(Cart.objects.filter(customer=customer).exists())
