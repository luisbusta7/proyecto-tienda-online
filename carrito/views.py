from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from tienda.models import Product

from .cart import Cart
from .forms import CartAddProductForm


@require_POST
def cart_add(request, product_id):
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id, available=True)
    form = CartAddProductForm(request.POST)

    if form.is_valid():
        quantity = form.cleaned_data["quantity"]
        override = form.cleaned_data["override"]
        new_total = quantity if override else cart.get_quantity(product) + quantity

        if new_total > product.stock:
            messages.error(request, f"Solo quedan {product.stock} unidades de {product.name}.")
        else:
            cart.add(product, quantity, override_quantity=override)
            messages.success(request, f"{product.name} añadido al carrito.")
    else:
        messages.error(request, "Cantidad no válida.")

    return redirect("carrito:cart_detail")


@require_POST
def cart_remove(request, product_id):
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id)
    cart.remove(product)
    return redirect("carrito:cart_detail")


def cart_detail(request):
    cart = Cart(request)
    items = []
    for item in cart:
        item["update_form"] = CartAddProductForm(
            initial={"quantity": item["quantity"], "override": True}
        )
        items.append(item)
    return render(request, "carrito/detail.html", {"cart": cart, "items": items})