from django.contrib.auth.models import AnonymousUser
from django.contrib.sessions.backends.db import SessionStore
from django.test import RequestFactory, TestCase

from cart.context_processors import cart_total
from cart.models import CartItem
from cart.services import get_cart
from tests.factories import create_customer, create_product


class CartTotalContextProcessorTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()
        self.product = create_product(price="10.00")

    def test_authenticated_user_without_cart_gets_zero(self):
        request = self.factory.get("/")
        request.user = create_customer()
        request.session = SessionStore()

        self.assertEqual(cart_total(request), {"cart_total": 0})

    def test_authenticated_user_with_cart_gets_item_count(self):
        customer = create_customer()
        cart = get_cart(_request_for_user(self.factory, customer))
        CartItem.objects.create(cart=cart, product=self.product, quantity=3)
        request = self.factory.get("/")
        request.user = customer
        request.session = SessionStore()

        self.assertEqual(cart_total(request), {"cart_total": 3})

    def test_anonymous_user_without_session_gets_zero(self):
        request = self.factory.get("/")
        request.user = AnonymousUser()
        request.session = SessionStore()

        self.assertEqual(cart_total(request), {"cart_total": 0})

    def test_anonymous_user_with_session_cart_gets_item_count(self):
        request = self.factory.get("/")
        request.user = AnonymousUser()
        request.session = SessionStore()
        cart = get_cart(request)
        CartItem.objects.create(cart=cart, product=self.product, quantity=2)

        self.assertEqual(cart_total(request), {"cart_total": 2})


def _request_for_user(factory, user):
    request = factory.get("/")
    request.user = user
    request.session = SessionStore()
    return request
