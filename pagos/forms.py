from datetime import date

from django import forms


def luhn_valido(numero):
    total = 0
    for posicion, digito in enumerate(reversed(numero)):
        n = int(digito)
        if posicion % 2 == 1:
            n *= 2
            if n > 9:
                n -= 9
        total += n
    return total % 10 == 0


class PaymentForm(forms.Form):
    card_holder = forms.CharField(label="Titular de la tarjeta", max_length=100)
    card_number = forms.CharField(label="Número de tarjeta", max_length=19)
    expiry = forms.CharField(label="Caducidad (MM/AA)", max_length=5)
    cvc = forms.CharField(label="CVC", max_length=4, widget=forms.PasswordInput)

    def clean_card_number(self):
        numero = self.cleaned_data["card_number"].replace(" ", "")
        if not numero.isdigit() or len(numero) != 16 or not luhn_valido(numero):
            raise forms.ValidationError("El número de tarjeta no es válido.")
        return numero

    def clean_expiry(self):
        valor = self.cleaned_data["expiry"]
        try:
            mes, anio = valor.split("/")
            mes = int(mes)
            anio = 2000 + int(anio)
        except ValueError:
            raise forms.ValidationError("Usa el formato MM/AA, por ejemplo 08/28.")

        if not 1 <= mes <= 12:
            raise forms.ValidationError("El mes debe estar entre 01 y 12.")

        hoy = date.today()
        if (anio, mes) < (hoy.year, hoy.month):
            raise forms.ValidationError("La tarjeta está caducada.")
        return valor

    def clean_cvc(self):
        cvc = self.cleaned_data["cvc"]
        if not cvc.isdigit() or len(cvc) not in (3, 4):
            raise forms.ValidationError("El CVC debe tener 3 o 4 dígitos.")
        return cvc