from django.db import models

from tienda.models import Order


class Payment(models.Model):
    class Status(models.TextChoices):
        APROBADO = "aprobado", "Aprobado"
        DENEGADO = "denegado", "Denegado"

    order = models.ForeignKey(
        Order,
        on_delete=models.PROTECT,
        related_name="payments",
        verbose_name="pedido",
    )
    amount = models.DecimalField("importe", max_digits=10, decimal_places=2)
    card_last4dig = models.CharField("últimos 4 dígitos", max_length=4)
    status = models.CharField("estado", max_length=20, choices=Status.choices)
    transaction_id = models.CharField("id de transacción", max_length=64, blank=True)
    created_at = models.DateTimeField("fecha", auto_now_add=True)

    class Meta:
        verbose_name = "pago"
        verbose_name_plural = "pagos"
        ordering = ["-created_at"]

    def __str__(self):
        return f"Pago {self.id} del pedido {self.order_id} ({self.get_status_display()})"