from django.contrib import admin

from .models import Payment


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ("id", "order", "amount", "card_last4dig", "status", "created_at")
    list_filter = ("status", "created_at")
    readonly_fields = ("order", "amount", "card_last4dig", "status", "transaction_id", "created_at")

    def has_add_permission(self, request):
        return False