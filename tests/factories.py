from decimal import Decimal

from customer.models import Customer
from product.models import Product


def create_customer(username="cliente", password="senha-segura-123", **kwargs):
    return Customer.objects.create_user(username=username, password=password, **kwargs)


def create_product(name="Produto Teste", price="10.00", **kwargs):
    return Product.objects.create(
        name=name,
        description=kwargs.pop("description", "Descrição do produto teste"),
        price=Decimal(str(price)),
        **kwargs,
    )
