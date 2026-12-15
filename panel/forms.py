from django import forms

from tienda.models import Order


class OrderFilterForm(forms.Form):
    q = forms.CharField(label="Buscar por cliente", required=False)
    status = forms.ChoiceField(
        label="Estado",
        required=False,
        choices=[("", "Todos")] + Order.Status.choices,
    )


class OrderStatusForm(forms.Form):
    status = forms.ChoiceField(label="Nuevo estado")

    def __init__(self, *args, order, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["status"].choices = [
            (estado, Order.Status(estado).label) for estado in order.estados_permitidos()
        ]