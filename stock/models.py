from django.db import models

from product.models import Product


class Stock(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField()
    last_update = models.DateField()

    def __str__(self) -> str:
        return f"{self.product.name}: {self.quantity}"
