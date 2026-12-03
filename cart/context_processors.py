from django.http import HttpRequest

from .models import Cart


def cart_total(request: HttpRequest) -> dict[str, int]:
    cart: Cart | None
    if request.user.is_authenticated:
        cart = Cart.objects.filter(customer=request.user).first()
    else:
        session_key = request.session.session_key
        cart = (
            Cart.objects.filter(session_key=session_key).first()
            if session_key
            else None
        )
    return {"cart_total": cart.total_items() if cart else 0}
