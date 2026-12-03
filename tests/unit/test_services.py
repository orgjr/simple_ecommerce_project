from django.contrib.auth.models import AnonymousUser
from django.contrib.sessions.backends.db import SessionStore
from django.test import RequestFactory, TestCase

from cart.models import Cart, CartItem
from cart.services import add_product, get_cart, merge_session_cart
from tests.factories import create_customer, create_product


class GetCartTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    def test_authenticated_user_gets_persisted_cart(self):
        customer = create_customer()
        request = self.factory.get("/")
        request.user = customer

        cart = get_cart(request)

        self.assertEqual(cart.customer, customer)
        self.assertTrue(Cart.objects.filter(pk=cart.pk, customer=customer).exists())

    def test_authenticated_user_reuses_same_cart(self):
        customer = create_customer()
        request = self.factory.get("/")
        request.user = customer

        first_cart = get_cart(request)
        second_cart = get_cart(request)

        self.assertEqual(first_cart.pk, second_cart.pk)
        self.assertEqual(Cart.objects.filter(customer=customer).count(), 1)

    def test_anonymous_user_gets_cart_bound_to_session(self):
        request = self.factory.get("/")
        request.user = AnonymousUser()
        request.session = SessionStore()

        cart = get_cart(request)

        self.assertEqual(cart.session_key, request.session.session_key)
        self.assertIsNone(cart.customer)

    def test_anonymous_user_reuses_session_cart(self):
        request = self.factory.get("/")
        request.user = AnonymousUser()
        request.session = SessionStore()

        first_cart = get_cart(request)
        second_cart = get_cart(request)

        self.assertEqual(first_cart.pk, second_cart.pk)
        self.assertEqual(
            Cart.objects.filter(session_key=request.session.session_key).count(), 1
        )


class AddProductTests(TestCase):
    def setUp(self):
        self.customer = create_customer()
        self.cart = Cart.objects.create(customer=self.customer)
        self.product = create_product(price="19.90")

    def test_creates_new_item_with_quantity_one(self):
        item = add_product(self.cart, self.product)

        self.assertEqual(item.quantity, 1)
        self.assertEqual(item.product, self.product)
        self.assertEqual(item.unit_price, self.product.price)

    def test_increments_quantity_when_product_already_in_cart(self):
        first_item = add_product(self.cart, self.product)
        second_item = add_product(self.cart, self.product)

        self.assertEqual(first_item.pk, second_item.pk)
        self.assertEqual(second_item.quantity, 2)
        self.assertEqual(self.cart.items.count(), 1)


class MergeSessionCartTests(TestCase):
    def setUp(self):
        self.customer = create_customer()
        self.product_a = create_product(name="Produto A", price="10.00")
        self.product_b = create_product(name="Produto B", price="20.00")

    def test_merges_quantities_into_existing_user_cart(self):
        user_cart = Cart.objects.create(customer=self.customer)
        user_item = CartItem.objects.create(
            cart=user_cart, product=self.product_a, quantity=1
        )
        session_cart = Cart.objects.create(session_key="chave-da-sessao")
        CartItem.objects.create(cart=session_cart, product=self.product_a, quantity=2)
        CartItem.objects.create(cart=session_cart, product=self.product_b, quantity=1)

        merge_session_cart("chave-da-sessao", self.customer)

        user_item.refresh_from_db()
        self.assertEqual(user_item.quantity, 3)
        self.assertEqual(user_cart.items.get(product=self.product_b).quantity, 1)
        self.assertFalse(Cart.objects.filter(pk=session_cart.pk).exists())

    def test_creates_user_cart_when_none_exists(self):
        session_cart = Cart.objects.create(session_key="chave-da-sessao")
        CartItem.objects.create(cart=session_cart, product=self.product_a, quantity=4)

        merge_session_cart("chave-da-sessao", self.customer)

        user_cart = Cart.objects.get(customer=self.customer)
        self.assertEqual(user_cart.items.get(product=self.product_a).quantity, 4)
        self.assertFalse(Cart.objects.filter(pk=session_cart.pk).exists())

    def test_does_nothing_when_session_cart_does_not_exist(self):
        merge_session_cart("chave-inexistente", self.customer)

        self.assertFalse(Cart.objects.filter(customer=self.customer).exists())


class GetCartWithoutSessionKeyTests(TestCase):
    def test_anonymous_request_without_session_creates_session_key(self):
        factory = RequestFactory()
        request = factory.get("/")
        request.user = AnonymousUser()
        request.session = SessionStore()

        cart = get_cart(request)

        self.assertIsNotNone(request.session.session_key)
        self.assertEqual(cart.session_key, request.session.session_key)
