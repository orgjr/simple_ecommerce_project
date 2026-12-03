from django.test import TestCase
from django.urls import reverse

from cart.models import Cart, CartItem
from tests.factories import create_customer, create_product


class GuestCartMergeOnLoginTests(TestCase):
    def setUp(self):
        self.password = "senha-segura-123"
        self.customer = create_customer(password=self.password)
        self.keyboard = create_product(name="Teclado", price="200.00")
        self.monitor = create_product(name="Monitor", price="900.00")

    def test_guest_cart_is_merged_with_existing_user_cart_on_login(self):
        user_cart = Cart.objects.create(customer=self.customer)
        CartItem.objects.create(cart=user_cart, product=self.keyboard, quantity=1)

        self.client.post(reverse("cart:add", args=[self.keyboard.pk]))
        self.client.post(reverse("cart:add", args=[self.keyboard.pk]))
        self.client.post(reverse("cart:add", args=[self.monitor.pk]))
        session_key = self.client.session.session_key
        self.assertTrue(Cart.objects.filter(session_key=session_key).exists())

        response = self.client.post(
            reverse("customer:login"),
            {"username": self.customer.username, "password": self.password},
        )

        self.assertRedirects(response, reverse("product:index"))
        self.assertFalse(Cart.objects.filter(session_key=session_key).exists())

        user_cart.refresh_from_db()
        merged_items = {
            item.product_id: item.quantity for item in user_cart.items.all()
        }
        self.assertEqual(merged_items[self.keyboard.pk], 3)
        self.assertEqual(merged_items[self.monitor.pk], 1)
        self.assertEqual(user_cart.total_items(), 4)

    def test_guest_cart_is_preserved_after_login_redirect_to_cart(self):
        self.client.post(reverse("cart:add", args=[self.monitor.pk]))
        session_key = self.client.session.session_key

        response = self.client.post(
            reverse("customer:login"),
            {
                "username": self.customer.username,
                "password": self.password,
                "next": reverse("cart:user_detail"),
            },
        )

        self.assertRedirects(response, reverse("cart:user_detail"))
        self.assertFalse(Cart.objects.filter(session_key=session_key).exists())
        user_cart = Cart.objects.get(customer=self.customer)
        self.assertEqual(user_cart.items.get(product=self.monitor).quantity, 1)

        cart_page = self.client.get(reverse("cart:user_detail"))
        self.assertContains(cart_page, "Monitor")

    def test_login_with_invalid_credentials_keeps_guest_cart(self):
        self.client.post(reverse("cart:add", args=[self.keyboard.pk]))
        session_key = self.client.session.session_key

        response = self.client.post(
            reverse("customer:login"),
            {"username": self.customer.username, "password": "senha-errada"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(Cart.objects.filter(session_key=session_key).exists())
