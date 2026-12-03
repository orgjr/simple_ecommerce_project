from django.contrib.auth.views import LogoutView
from django.urls import URLPattern, path

from . import views

app_name = "customer"

urlpatterns: list[URLPattern] = [
    path("login/", views.login_view, name="login"),
    path(
        "logout/",
        LogoutView.as_view(template_name="customer/logout.html"),
        name="logout",
    ),
    path("password_reset/", views.password_reset, name="password_reset"),
]
