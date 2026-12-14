from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render

from tienda.models import Order

from .forms import PaymentForm
from .gateway import procesar_pago
from .models import Payment


@login_required
def payment_process(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)

    if order.status != Order.Status.PENDIENTE:
        messages.info(request, "Este pedido ya no está pendiente de pago.")
        return redirect("tienda:order_detail", order_id=order.id)

    total = order.get_total_cost()

    if request.method == "POST":
        form = PaymentForm(request.POST)
        if form.is_valid():
            card_number = form.cleaned_data["card_number"]
            resultado = procesar_pago(card_number, total)

            with transaction.atomic():
                Payment.objects.create(
                    order=order,
                    amount=total,
                    card_last4dig=card_number[-4:],
                    status=Payment.Status.APROBADO if resultado["aprobado"] else Payment.Status.DENEGADO,
                    transaction_id=resultado["transaction_id"],
                )
                if resultado["aprobado"]:
                    order.status = Order.Status.PAGADO
                    order.save(update_fields=["status", "updated_at"])

            if resultado["aprobado"]:
                messages.success(request, resultado["mensaje"])
                return redirect("tienda:order_detail", order_id=order.id)

            messages.error(request, resultado["mensaje"])
            return redirect("pagos:process", order_id=order.id)
    else:
        form = PaymentForm()

    return render(request, "pagos/process.html", {"order": order, "total": total, "form": form})