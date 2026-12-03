from decimal import Decimal
from typing import TYPE_CHECKING, Any

from django.db import models

from customer.models import Customer
from product.models import Product

if TYPE_CHECKING:
    from django.db.models.manager import RelatedManager


class Cart(models.Model):
    customer = models.OneToOneField(
        Customer, on_delete=models.CASCADE, null=True, blank=True
    )
    session_key = models.CharField(max_length=40, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    items: "RelatedManager[CartItem]"

    def __str__(self) -> str:
        return f"Carrinho {self.pk}"

    def total_items(self) -> int:
        return sum(item.quantity for item in self.items.all())

    def total_price(self) -> Decimal:
        return sum(
            (item.product.price * item.quantity for item in self.items.all()),
            Decimal("0"),
        )


class CartItem(models.Model):
    cart = models.ForeignKey(Cart, related_name="items", on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    unit_price = models.DecimalField(
        max_digits=10, decimal_places=2, blank=True, null=True
    )

    def __str__(self) -> str:
        return f"{self.quantity}x {self.product.name}"

    def save(self, *args: Any, **kwargs: Any) -> None:
        if not self.unit_price:
            self.unit_price = self.product.price
        super().save(*args, **kwargs)

    def item_total_price(self) -> Decimal:
        return self.product.price * self.quantity
