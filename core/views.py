from django.contrib.auth import login as auth_login
from django.contrib.auth.forms import AuthenticationForm
from django.db.models import Sum
from django.http import HttpResponse, JsonResponse
from django.shortcuts import redirect, render

from .models import Cart, CartItem, Product


def index(request):
    user = request.user
    my_prod = Product.objects.all()
    cart_items = CartItem.objects.aggregate(total=Sum("quantity"))["total"] or 0

    if request.user.is_authenticated:
        # Carrinho do usuário logado
        user_cart, _ = Cart.objects.get_or_create(customer=request.user)
    else:
        # Carrinho de visitante via session_key
        if not request.session.session_key:
            request.session.create()
        user_cart, _ = Cart.objects.get_or_create(
            session_key=request.session.session_key
        )

    user_cart_total = user_cart.total_items()

    return render(
        request,
        "core/index.html",
        {
            "user": user,
            "product": my_prod,
            "cart_items": cart_items,
            "user_cart_items": user_cart_total,
        },
    )


def add_to_cart(request, product_id):
    product = Product.objects.get(id=product_id)

    if request.user.is_authenticated:
        cart, _ = Cart.objects.get_or_create(customer=request.user)
    else:
        if not request.session.session_key:
            request.session.create()
        cart, _ = Cart.objects.get_or_create(session_key=request.session.session_key)

    cart_item, created = CartItem.objects.get_or_create(cart=cart, product=product)

    if not created:
        cart_item.quantity += 1
        cart_item.save()

    return JsonResponse(
        {"cart_count": cart.total_items(), "cart_total": float(cart.total_price())}
    )


def login(request):
    if request.user.is_authenticated:
        return redirect("index")

    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            auth_login(request, user)

            # Opcional: mesclar carrinho da sessão com carrinho do usuário logado
            if request.session.session_key:
                try:
                    session_cart = Cart.objects.get(
                        session_key=request.session.session_key
                    )
                    user_cart, _ = Cart.objects.get_or_create(customer=user)
                    for item in session_cart.cartitem_set.all():
                        user_item, created = CartItem.objects.get_or_create(
                            cart=user_cart, product=item.product
                        )
                        if not created:
                            user_item.quantity += item.quantity
                            user_item.save()
                        else:
                            user_item.quantity = item.quantity
                            user_item.save()
                    session_cart.delete()
                except Cart.DoesNotExist:
                    pass

            return redirect("index")
    else:
        form = AuthenticationForm()

    return render(request, "core/login.html", {"form": form})


def cart(request):
    if request.user.is_authenticated:
        cart, _ = Cart.objects.get_or_create(customer=request.user)
    else:
        if not request.session.session_key:
            request.session.create()
        cart, _ = Cart.objects.get_or_create(session_key=request.session.session_key)

    items = cart.cartitem_set.select_related("product")
    return render(
        request,
        "core/cart.html",
        {
            "cart": cart,
            "items": items,
        },
    )


def user_cart(request):
    if not request.user.is_authenticated:
        return redirect("login")

    if request.user.is_authenticated:
        # Carrinho do usuário logado
        user_cart, _ = Cart.objects.get_or_create(customer=request.user)
    else:
        # Carrinho de visitante via session_key
        if not request.session.session_key:
            request.session.create()
        user_cart, _ = Cart.objects.get_or_create(
            session_key=request.session.session_key
        )

    user_cart_total = user_cart.total_items()

    cart, _ = Cart.objects.get_or_create(customer=request.user)
    items = cart.cartitem_set.select_related("product")
    return render(
        request,
        "core/cart.html",
        {
            "cart": cart,
            "items": items,
            "user_cart_total": user_cart_total,
        },
    )


def password_reset(request):
    return render(request, "core/password_reset.html")


def logout(request):
    return render(request, "core/logout.html")


def menu(request):
    return render(request, "core/menu_bar.html")


def clean(request):
    if request.method == "POST":
        if request.user.is_authenticated:
            cart = Cart.objects.get(customer=request.user)
            cart.delete()
            return redirect("user_cart")
        else:
            cart = Cart.objects.get(session_key=request.session.session_key)
            cart.delete()
            return redirect("cart")


def payment(request):
    return HttpResponse("payment page")
