from django.shortcuts import render, redirect, get_object_or_404
from .models import Product, Category, Order, OrderItem
from carrito.forms import CartAddProductForm
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction

from carrito.cart import Cart

from .forms import OrderCreateForm


def product_list(request, category_slug=None):
    category = None
    categories = Category.objects.all()
    products = Product.objects.filter(available=True).select_related('category') 
    
    if category_slug:
        category = get_object_or_404(Category, slug=category_slug)
        products = products.filter(category=category)
        
    context = {'category': category, 'categories': categories, 'products': products}
    return render(request, 'tienda/product_list.html', context)

def product_detail(request, id, slug):
    product = get_object_or_404(Product.objects.select_related('category'), id=id, slug=slug, available=True)
    form = CartAddProductForm()
    return render(request, "tienda/product_detail.html", {"product": product, "form": form})


@login_required
def order_create(request):
    cart = Cart(request)
    if len(cart) == 0:
        messages.error(request, "Tu carrito está vacío.")
        return redirect("tienda:product_list")

    if request.method == "POST":
        form = OrderCreateForm(request.POST)
        if form.is_valid():
            try:
                with transaction.atomic():
                    order = form.save(commit=False)
                    order.user = request.user
                    order.save()

                    for item in cart:
                        product = Product.objects.select_for_update().get(id=item["product"].id)
                        if not product.available or item["quantity"] > product.stock:
                            raise ValueError(f"No hay stock suficiente de {product.name}.")

                        OrderItem.objects.create(
                            order=order,
                            product=product,
                            price=product.price,
                            quantity=item["quantity"],
                        )
                        product.stock -= item["quantity"]
                        product.save(update_fields=["stock"])
            except ValueError as error:
                messages.error(request, str(error))
                return redirect("carrito:cart_detail")

            cart.clear()
            messages.success(request, f"Pedido {order.id} creado correctamente.")
            return redirect("tienda:order_detail", order_id=order.id)
    else:
            cart.clear()
            messages.success(request, f"Pedido {order.id} creado. Completa el pago para confirmarlo.")
            return redirect("pagos:process", order_id=order.id)


@login_required
def my_orders(request):
    orders = (
        Order.objects.filter(user=request.user)
        .prefetch_related("items")
    )
    return render(request, "tienda/my_orders.html", {"orders": orders})


@login_required
def order_detail(request, order_id):
    order = get_object_or_404(
        Order.objects.prefetch_related("items__product"),
        id=order_id,
        user=request.user,
    )
    return render(request, "tienda/order_detail.html", {"order": order})