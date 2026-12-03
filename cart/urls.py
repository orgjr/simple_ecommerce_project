from django.urls import URLPattern, path

from . import views

app_name = "cart"

urlpatterns: list[URLPattern] = [
    path("cart/", views.detail, name="detail"),
    path("user_cart/", views.user_detail, name="user_detail"),
    path("add-to-cart/<int:product_id>/", views.add, name="add"),
    path("clean/", views.clean, name="clean"),
]
