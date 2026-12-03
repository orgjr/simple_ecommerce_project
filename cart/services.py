from django.http import HttpRequest

from customer.models import Customer
from product.models import Product

from .models import Cart, CartItem


def get_cart(request: HttpRequest) -> Cart:
    if request.user.is_authenticated:
        cart, _ = Cart.objects.get_or_create(customer=request.user)
    else:
        if not request.session.session_key:
            request.session.create()
        session_key = request.session.session_key
        assert session_key is not None
        cart, _ = Cart.objects.get_or_create(session_key=session_key)
    return cart


def add_product(cart: Cart, product: Product) -> CartItem:
    cart_item, created = CartItem.objects.get_or_create(cart=cart, product=product)
    if not created:
        cart_item.quantity += 1
        cart_item.save()
    return cart_item


def merge_session_cart(session_key: str, user: Customer) -> None:
    try:
        session_cart = Cart.objects.get(session_key=session_key)
    except Cart.DoesNotExist:
        return

    user_cart, _ = Cart.objects.get_or_create(customer=user)
    for item in session_cart.items.all():
        user_cart_item, created = CartItem.objects.get_or_create(
            cart=user_cart, product=item.product
        )
        if created:
            user_cart_item.quantity = item.quantity
        else:
            user_cart_item.quantity += item.quantity
        user_cart_item.save()

    session_cart.delete()
