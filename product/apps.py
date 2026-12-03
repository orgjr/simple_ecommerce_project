from django.apps import AppConfig


class ProductConfig(AppConfig):
    default_auto_field: str = "django.db.models.BigAutoField"
    name: str = "product"
