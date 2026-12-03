from django.http import HttpRequest, HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render

from product.models import Product

from .services import add_product, get_cart


def add(request: HttpRequest, product_id: int) -> JsonResponse:
    product = get_object_or_404(Product, id=product_id)
    cart = get_cart(request)
    add_product(cart, product)
    return JsonResponse(
        {"cart_count": cart.total_items(), "cart_total": float(cart.total_price())}
    )


def detail(request: HttpRequest) -> HttpResponse:
    cart = get_cart(request)
    items = cart.items.select_related("product")
    return render(request, "cart/cart.html", {"cart": cart, "items": items})


def user_detail(request: HttpRequest) -> HttpResponse:
    if not request.user.is_authenticated:
        return redirect("customer:login")
    return detail(request)


def clean(request: HttpRequest) -> HttpResponse:
    if request.method == "POST":
        cart = get_cart(request)
        cart.delete()
        if request.user.is_authenticated:
            return redirect("cart:user_detail")
        return redirect("cart:detail")
    return redirect("cart:detail")
