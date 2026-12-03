from typing import ClassVar

from django.contrib.auth.models import AbstractUser
from django.db import models


class Customer(AbstractUser):
    DEPARTMENT_CHOICES: ClassVar[list[tuple[str, str]]] = [
        ("comum", "Comum"),
        ("membro", "Membro"),
    ]

    department = models.CharField(
        max_length=10,
        choices=DEPARTMENT_CHOICES,
        default="comum",
        blank=True,
    )

    def __str__(self) -> str:
        return self.get_full_name() or self.username

    class Meta:
        verbose_name = "Cliente"
        verbose_name_plural = "Clientes"
