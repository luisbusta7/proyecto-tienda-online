from django import forms
from .models import Order

class OrderCreateForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['full_name', 'address', 'postal_code', 'city']
        
    def clean_postal_code(self):
        postal_code = self.cleaned_data.get('postal_code').strip()

        if not (postal_code.isdigit() and len(postal_code) == 5):
            raise forms.ValidationError("El código postal debe contener 5 dígitos.")
        return postal_code