from django.contrib.auth import login as auth_login
from django.contrib.auth.forms import AuthenticationForm
from django.http import JsonResponse
from django.shortcuts import redirect, render

from .models import Cart, CartItem, Product


def index(request):
    user = request.user
    product = Product.objects.all()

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

    cart_total = user_cart.total_items()

    return render(
        request,
        "core/index.html",
        {
            "user": user,
            "product": product,
            "cart_total": cart_total,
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
    product = Product.objects.all()
    if request.user.is_authenticated:
        cart, _ = Cart.objects.get_or_create(customer=request.user)
    else:
        if not request.session.session_key:
            request.session.create()
        cart, _ = Cart.objects.get_or_create(session_key=request.session.session_key)

    cart_total = cart.total_items()

    if request.user.is_authenticated:
        return redirect("index")

    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()

            # Salvar a session_key antes do login (pois o login pode alterar a sessão)
            old_session_key = request.session.session_key

            auth_login(request, user)

            # Mesclar carrinho da sessão com carrinho do usuário logado
            if old_session_key:
                try:
                    session_cart = Cart.objects.get(session_key=old_session_key)
                    user_cart, _ = Cart.objects.get_or_create(customer=user)

                    # Mesclar os itens do carrinho da sessão com o carrinho do usuário
                    for item in session_cart.cartitem_set.all():
                        user_cart_item, created = CartItem.objects.get_or_create(
                            cart=user_cart, product=item.product
                        )
                        if not created:
                            # Se o item já existe no carrinho do usuário, somar as quantidades
                            user_cart_item.quantity += item.quantity
                            user_cart_item.save()
                        else:
                            # Se é um item novo, definir a quantidade do carrinho da sessão
                            user_cart_item.quantity = item.quantity
                            user_cart_item.save()

                    # Deletar o carrinho da sessão após a mesclagem
                    session_cart.delete()
                except Cart.DoesNotExist:
                    pass

            # Redirecionar para a página de origem ou para index por padrão
            next_url = request.POST.get("next") or request.GET.get("next") or "index"
            return redirect(next_url)
    else:
        form = AuthenticationForm()

    return render(
        request,
        "core/login.html",
        {"form": form, "product": product, "cart_total": cart_total},
    )


def cart(request):
    if request.user.is_authenticated:
        cart, _ = Cart.objects.get_or_create(customer=request.user)
    else:
        if not request.session.session_key:
            request.session.create()
        cart, _ = Cart.objects.get_or_create(session_key=request.session.session_key)

    cart_total = cart.total_items()

    items = cart.cartitem_set.select_related("product")
    return render(
        request,
        "core/cart.html",
        {
            "cart": cart,
            "items": items,
            "cart_total": cart_total,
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

    cart_total = user_cart.total_items()

    cart, _ = Cart.objects.get_or_create(customer=request.user)
    items = cart.cartitem_set.select_related("product")
    return render(
        request,
        "core/cart.html",
        {
            "cart": cart,
            "items": items,
            "cart_total": cart_total,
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
    if request.user.is_authenticated:
        cart, _ = Cart.objects.get_or_create(customer=request.user)
    else:
        if not request.session.session_key:
            request.session.create()
        cart, _ = Cart.objects.get_or_create(session_key=request.session.session_key)

    cart_total = cart.total_items()
    items = cart.cartitem_set.select_related("product")

    if request.method == "POST":
        payment_method = request.POST.get("payment_method")

        if payment_method:
            # Aqui você pode processar o pagamento
            # Por exemplo: criar um pedido, processar com gateway de pagamento, etc.

            # Pagamento processado com sucesso
            cart.delete()
            return render(
                request,
                "core/completed.html",
                {
                    "success": True,
                    "message": f"Seu pagamento via {payment_method.upper().replace('_', ' ')} foi processado com sucesso!",
                },
            )
        else:
            # Erro: nenhum método de pagamento selecionado
            return render(
                request,
                "core/completed.html",
                {
                    "success": False,
                    "message": "Nenhum método de pagamento foi selecionado. Por favor, tente novamente.",
                },
            )

    return render(
        request,
        "core/payment.html",
        {
            "cart": cart,
            "items": items,
            "cart_total": cart_total,
        },
    )
