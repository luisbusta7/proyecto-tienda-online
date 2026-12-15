from django.contrib import messages
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import F, Q
from django.shortcuts import get_object_or_404, redirect, render

from tienda.models import Order, Product
from usuarios.decorators import administrador_required

from .forms import OrderFilterForm, OrderStatusForm


@administrador_required
def order_list(request):
    orders = Order.objects.select_related("user").prefetch_related("items")
    form = OrderFilterForm(request.GET)

    if form.is_valid():
        query = form.cleaned_data["q"].strip()
        status = form.cleaned_data["status"]
        if query:
            orders = orders.filter(
                Q(full_name__icontains=query) | Q(user__username__icontains=query)
            )
        if status:
            orders = orders.filter(status=status)

    paginator = Paginator(orders, 20)
    page = paginator.get_page(request.GET.get("page"))

    filtros = request.GET.copy()
    filtros.pop("page", None)

    return render(request, "panel/order_list.html", {
        "form": form,
        "page": page,
        "filtros": filtros.urlencode(),
    })


@administrador_required
def order_detail(request, order_id):
    order = get_object_or_404(
        Order.objects.select_related("user").prefetch_related("items__product", "payments"),
        id=order_id,
    )

    if request.method == "POST":
        form = OrderStatusForm(request.POST, order=order)
        if form.is_valid():
            nuevo_estado = form.cleaned_data["status"]
            with transaction.atomic():
                if nuevo_estado == Order.Status.CANCELADO:
                    for item in order.items.all():
                        Product.objects.filter(id=item.product_id).update(
                            stock=F("stock") + item.quantity
                        )
                order.status = nuevo_estado
                order.save(update_fields=["status", "updated_at"])

            messages.success(request, f"Pedido {order.id} actualizado a {order.get_status_display()}.")
            return redirect("panel:order_detail", order_id=order.id)
    else:
        form = OrderStatusForm(order=order)

    return render(request, "panel/order_detail.html", {"order": order, "form": form})