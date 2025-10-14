from django.conf import settings
from django.conf.urls.static import static
from django.contrib.auth.views import LogoutView
from django.urls import path

from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("login/", views.login, name="login"),
    path("password_reset/", views.password_reset, name="password_reset"),
    path("cart/", views.cart, name="cart"),
    path("user_cart/", views.user_cart, name="user_cart"),
    path("add-to-cart/<int:product_id>/", views.add_to_cart, name="add_to_cart"),
    path(
        "logout/", LogoutView.as_view(template_name="core/logout.html"), name="logout"
    ),
    path("menu/", views.menu, name="menu"),
    path("clean/", views.clean, name="clean"),
    path("payment/", views.payment, name="payment"),
]

urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
