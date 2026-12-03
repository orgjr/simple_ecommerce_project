from django.http import HttpRequest, HttpResponse
from django.shortcuts import render

from cart.services import get_cart

from .forms import PaymentForm


def payment(request: HttpRequest) -> HttpResponse:
    cart = get_cart(request)
    items = cart.items.select_related("product")

    if request.method == "POST":
        form = PaymentForm(request.POST)
        if form.is_valid():
            payment_method = form.payment_method_label
            cart.delete()
            return render(
                request,
                "order/completed.html",
                {
                    "success": True,
                    "message": (
                        f"Seu pagamento via {payment_method} foi processado "
                        "com sucesso!"
                    ),
                },
            )
        return render(
            request,
            "order/completed.html",
            {
                "success": False,
                "message": (
                    "Nenhum método de pagamento foi selecionado. "
                    "Por favor, tente novamente."
                ),
            },
        )

    return render(request, "order/payment.html", {"cart": cart, "items": items})
