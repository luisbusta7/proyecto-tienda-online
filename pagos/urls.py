from django.urls import path

from . import views

app_name = "pagos"

urlpatterns = [
    path("<int:order_id>/", views.payment_process, name="process"),
]