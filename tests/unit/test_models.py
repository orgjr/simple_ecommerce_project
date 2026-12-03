from decimal import Decimal

from django.test import TestCase

from cart.models import Cart, CartItem
from customer.models import Customer
from order.models import Order, OrderItem
from product.models import Product
from stock.models import Stock
from tests.factories import create_customer, create_product


class ProductModelTests(TestCase):
    def test_str_returns_product_name(self):
        product = create_product(name="Notebook")

        self.assertEqual(str(product), "Notebook")

    def test_default_verbose_names(self):
        self.assertEqual(Product._meta.verbose_name, "Produto")
        self.assertEqual(Product._meta.verbose_name_plural, "Produtos")


class CustomerModelTests(TestCase):
    def test_str_returns_full_name_when_available(self):
        customer = create_customer(first_name="Maria", last_name="Silva")

        self.assertEqual(str(customer), "Maria Silva")

    def test_str_falls_back_to_username(self):
        customer = create_customer(username="maria")

        self.assertEqual(str(customer), "maria")

    def test_department_defaults_to_comum(self):
        customer = create_customer()

        self.assertEqual(customer.department, "comum")

    def test_default_verbose_names(self):
        self.assertEqual(Customer._meta.verbose_name, "Cliente")
        self.assertEqual(Customer._meta.verbose_name_plural, "Clientes")


class CartModelTests(TestCase):
    def setUp(self):
        self.customer = create_customer()
        self.cart = Cart.objects.create(customer=self.customer)
        self.product_a = create_product(name="Produto A", price="10.00")
        self.product_b = create_product(name="Produto B", price="5.50")

    def test_total_items_is_zero_for_empty_cart(self):
        self.assertEqual(self.cart.total_items(), 0)

    def test_total_items_sums_item_quantities(self):
        CartItem.objects.create(cart=self.cart, product=self.product_a, quantity=2)
        CartItem.objects.create(cart=self.cart, product=self.product_b, quantity=3)

        self.assertEqual(self.cart.total_items(), 5)

    def test_total_price_is_zero_for_empty_cart(self):
        self.assertEqual(self.cart.total_price(), 0)

    def test_total_price_sums_products_prices(self):
        CartItem.objects.create(cart=self.cart, product=self.product_a, quantity=2)
        CartItem.objects.create(cart=self.cart, product=self.product_b, quantity=3)

        self.assertEqual(self.cart.total_price(), Decimal("36.50"))


class CartItemModelTests(TestCase):
    def setUp(self):
        self.customer = create_customer()
        self.cart = Cart.objects.create(customer=self.customer)
        self.product = create_product(price="12.50")

    def test_quantity_defaults_to_one(self):
        item = CartItem.objects.create(cart=self.cart, product=self.product)

        self.assertEqual(item.quantity, 1)

    def test_unit_price_is_filled_from_product_on_save(self):
        item = CartItem.objects.create(cart=self.cart, product=self.product)

        self.assertEqual(item.unit_price, Decimal("12.50"))

    def test_explicit_unit_price_is_preserved(self):
        item = CartItem.objects.create(
            cart=self.cart, product=self.product, unit_price=Decimal("9.99")
        )

        self.assertEqual(item.unit_price, Decimal("9.99"))

    def test_item_total_price_uses_product_price(self):
        item = CartItem.objects.create(cart=self.cart, product=self.product, quantity=3)

        self.assertEqual(item.item_total_price(), Decimal("37.50"))


class OrderModelTests(TestCase):
    def setUp(self):
        self.customer = create_customer()
        self.order = Order.objects.create(customer=self.customer)
        self.product = create_product(price="20.00")

    def test_total_price_is_zero_for_empty_order(self):
        self.assertEqual(self.order.total_price, 0)

    def test_total_price_aggregates_items(self):
        OrderItem.objects.create(
            order=self.order,
            product=self.product,
            quantity=2,
            unit_price=Decimal("20.00"),
        )
        OrderItem.objects.create(
            order=self.order,
            product=self.product,
            quantity=1,
            unit_price=Decimal("15.00"),
        )

        self.assertEqual(self.order.total_price, Decimal("55.00"))


class OrderItemModelTests(TestCase):
    def setUp(self):
        self.customer = create_customer()
        self.order = Order.objects.create(customer=self.customer)
        self.product = create_product(price="8.75")

    def test_unit_price_is_filled_from_product_on_save(self):
        item = OrderItem.objects.create(
            order=self.order, product=self.product, quantity=2
        )

        self.assertEqual(item.unit_price, Decimal("8.75"))

    def test_explicit_unit_price_is_preserved(self):
        item = OrderItem.objects.create(
            order=self.order,
            product=self.product,
            quantity=2,
            unit_price=Decimal("7.00"),
        )

        self.assertEqual(item.unit_price, Decimal("7.00"))


class StockModelTests(TestCase):
    def test_stock_keeps_product_quantity_and_last_update(self):
        product = create_product()
        stock = Stock.objects.create(
            product=product, quantity=15, last_update="2026-01-10"
        )

        self.assertEqual(stock.product, product)
        self.assertEqual(stock.quantity, 15)
        self.assertEqual(str(stock.last_update), "2026-01-10")
