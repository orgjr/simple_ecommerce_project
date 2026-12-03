from django.urls import URLPattern, path

from . import views

app_name = "product"

urlpatterns: list[URLPattern] = [
    path("", views.index, name="index"),
]
