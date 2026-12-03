from django.test import TestCase
from django.urls import reverse

from cart.models import Cart
from tests.factories import create_customer, create_product


class PaymentViewGetTests(TestCase):
    def test_get_renders_payment_template_with_cart_items(self):
        product = create_product(name="Fone Bluetooth", price="150.00")
        self.client.post(reverse("cart:add", args=[product.pk]))

        response = self.client.get(reverse("order:payment"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "order/payment.html")
        self.assertContains(response, "Fone Bluetooth")
        self.assertEqual(len(response.context["items"]), 1)

    def test_get_with_empty_cart_shows_warning(self):
        response = self.client.get(reverse("order:payment"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Seu carrinho está vazio.")


class PaymentViewPostTests(TestCase):
    def setUp(self):
        self.product = create_product(price="99.90")

    def test_valid_payment_renders_success_and_deletes_cart(self):
        self.client.post(reverse("cart:add", args=[self.product.pk]))
        cart_pk = Cart.objects.get().pk

        response = self.client.post(reverse("order:payment"), {"payment_method": "pix"})

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "order/completed.html")
        self.assertTrue(response.context["success"])
        self.assertIn("PIX", response.context["message"])
        self.assertFalse(Cart.objects.filter(pk=cart_pk).exists())

    def test_valid_payment_uses_choice_label_in_message(self):
        self.client.post(reverse("cart:add", args=[self.product.pk]))

        response = self.client.post(
            reverse("order:payment"), {"payment_method": "boleto"}
        )

        self.assertIn("Boleto Bancário", response.context["message"])

    def test_missing_payment_method_renders_error_and_keeps_cart(self):
        self.client.post(reverse("cart:add", args=[self.product.pk]))
        cart_pk = Cart.objects.get().pk

        response = self.client.post(reverse("order:payment"), {})

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "order/completed.html")
        self.assertFalse(response.context["success"])
        self.assertTrue(Cart.objects.filter(pk=cart_pk).exists())

    def test_invalid_payment_method_renders_error(self):
        self.client.post(reverse("cart:add", args=[self.product.pk]))

        response = self.client.post(
            reverse("order:payment"), {"payment_method": "cheque"}
        )

        self.assertFalse(response.context["success"])

    def test_authenticated_user_cart_is_deleted_after_payment(self):
        customer = create_customer()
        self.client.force_login(customer)
        self.client.post(reverse("cart:add", args=[self.product.pk]))

        response = self.client.post(
            reverse("order:payment"), {"payment_method": "credit_card"}
        )

        self.assertTrue(response.context["success"])
        self.assertFalse(Cart.objects.filter(customer=customer).exists())
