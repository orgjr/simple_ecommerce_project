from decimal import Decimal
from typing import TYPE_CHECKING, Any, cast

from django.db import models
from django.db.models import F, Sum

from customer.models import Customer
from product.models import Product

if TYPE_CHECKING:
    from django.db.models.manager import RelatedManager


class Order(models.Model):
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE)
    order_date = models.DateTimeField(
        auto_now_add=True, db_comment="Date and time when the purchase was made."
    )
    items: "RelatedManager[OrderItem]"

    def __str__(self) -> str:
        return f"Pedido {self.pk}"

    @property
    def total_price(self) -> Decimal:
        aggregate = self.items.aggregate(total=Sum(F("unit_price") * F("quantity")))
        total = cast(Decimal | None, aggregate["total"])
        return total if total is not None else Decimal("0")


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField()
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self) -> str:
        return f"{self.quantity}x {self.product.name}"

    def save(self, *args: Any, **kwargs: Any) -> None:
        if not self.unit_price:
            self.unit_price = self.product.price
        super().save(*args, **kwargs)
