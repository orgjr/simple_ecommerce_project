from typing import cast

from django.contrib.auth import login as auth_login
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme

from cart.services import merge_session_cart
from customer.models import Customer

from .forms import LoginForm


def login_view(request: HttpRequest) -> HttpResponse:
    if request.user.is_authenticated:
        return redirect("product:index")

    if request.method == "POST":
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = cast(Customer, form.get_user())
            old_session_key = request.session.session_key
            auth_login(request, user)
            if old_session_key:
                merge_session_cart(old_session_key, user)
            next_url = request.POST.get("next") or request.GET.get("next")
            if not next_url or not url_has_allowed_host_and_scheme(
                url=next_url,
                allowed_hosts={request.get_host()},
                require_https=request.is_secure(),
            ):
                next_url = "product:index"
            return redirect(next_url)
    else:
        form = LoginForm(request)

    return render(request, "customer/login.html", {"form": form})


def password_reset(request: HttpRequest) -> HttpResponse:
    return render(request, "customer/password_reset.html")
