from django.urls import URLPattern, path

from . import views

app_name = "order"

urlpatterns: list[URLPattern] = [
    path("payment/", views.payment, name="payment"),
]
