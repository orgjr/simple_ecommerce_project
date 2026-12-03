from django.test import TestCase
from django.urls import reverse

from cart.models import Cart, CartItem
from tests.factories import create_customer, create_product


class AddToCartViewTests(TestCase):
    def setUp(self):
        self.product = create_product(price="25.50")

    def test_add_returns_json_with_count_and_total(self):
        response = self.client.post(reverse("cart:add", args=[self.product.pk]))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "application/json")
        self.assertEqual(response.json(), {"cart_count": 1, "cart_total": 25.5})

    def test_add_creates_session_cart_for_anonymous_user(self):
        self.client.post(reverse("cart:add", args=[self.product.pk]))

        cart = Cart.objects.get()
        self.assertEqual(cart.session_key, self.client.session.session_key)
        self.assertEqual(cart.items.get().product, self.product)

    def test_add_twice_increments_quantity(self):
        self.client.post(reverse("cart:add", args=[self.product.pk]))
        response = self.client.post(reverse("cart:add", args=[self.product.pk]))

        self.assertEqual(response.json()["cart_count"], 2)
        self.assertEqual(CartItem.objects.get().quantity, 2)

    def test_add_unknown_product_returns_404(self):
        response = self.client.post(reverse("cart:add", args=[999999]))

        self.assertEqual(response.status_code, 404)

    def test_add_to_authenticated_user_cart(self):
        customer = create_customer()
        self.client.force_login(customer)

        response = self.client.post(reverse("cart:add", args=[self.product.pk]))

        self.assertEqual(response.json()["cart_count"], 1)
        cart = Cart.objects.get(customer=customer)
        self.assertEqual(cart.items.get().product, self.product)


class CartDetailViewTests(TestCase):
    def setUp(self):
        self.product = create_product(name="Cadeira Gamer", price="800.00")

    def test_empty_cart_renders_empty_state(self):
        response = self.client.get(reverse("cart:detail"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "cart/cart.html")
        self.assertEqual(list(response.context["items"]), [])
        self.assertContains(response, "Seu carrinho está vazio.")

    def test_cart_with_items_renders_products_and_total(self):
        self.client.post(reverse("cart:add", args=[self.product.pk]))

        response = self.client.get(reverse("cart:detail"))

        self.assertContains(response, "Cadeira Gamer")
        self.assertContains(response, "800,00")
        self.assertEqual(response.context["cart"].total_items(), 1)

    def test_cart_total_is_exposed_to_templates(self):
        self.client.post(reverse("cart:add", args=[self.product.pk]))
        self.client.post(reverse("cart:add", args=[self.product.pk]))

        response = self.client.get(reverse("cart:detail"))

        self.assertEqual(response.context["cart_total"], 2)


class UserCartViewTests(TestCase):
    def test_anonymous_user_is_redirected_to_login(self):
        response = self.client.get(reverse("cart:user_detail"))

        self.assertRedirects(response, reverse("customer:login"))

    def test_authenticated_user_sees_own_cart(self):
        customer = create_customer()
        self.client.force_login(customer)
        product = create_product(name="Monitor", price="1200.00")
        self.client.post(reverse("cart:add", args=[product.pk]))

        response = self.client.get(reverse("cart:user_detail"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Monitor")
        self.assertEqual(response.context["cart"].customer, customer)


class CleanCartViewTests(TestCase):
    def setUp(self):
        self.product = create_product()

    def test_post_clears_anonymous_cart_and_redirects(self):
        self.client.post(reverse("cart:add", args=[self.product.pk]))
        self.assertTrue(CartItem.objects.exists())

        response = self.client.post(reverse("cart:clean"))

        self.assertRedirects(
            response, reverse("cart:detail"), fetch_redirect_response=False
        )
        self.assertFalse(Cart.objects.exists())

    def test_post_clears_authenticated_cart_and_redirects(self):
        customer = create_customer()
        self.client.force_login(customer)
        self.client.post(reverse("cart:add", args=[self.product.pk]))

        response = self.client.post(reverse("cart:clean"))

        self.assertRedirects(
            response, reverse("cart:user_detail"), fetch_redirect_response=False
        )
        self.assertFalse(Cart.objects.filter(customer=customer).exists())

    def test_get_does_not_clear_cart(self):
        self.client.post(reverse("cart:add", args=[self.product.pk]))

        response = self.client.get(reverse("cart:clean"))

        self.assertRedirects(response, reverse("cart:detail"))
        self.assertEqual(CartItem.objects.count(), 1)

    def test_clearing_empty_cart_creates_then_deletes_it(self):
        response = self.client.post(reverse("cart:clean"))

        self.assertRedirects(
            response, reverse("cart:detail"), fetch_redirect_response=False
        )
        self.assertFalse(Cart.objects.exists())
