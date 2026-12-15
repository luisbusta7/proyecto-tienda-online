from django.urls import path

from . import views

app_name = "panel"

urlpatterns = [
    path("", views.order_list, name="order_list"),
    path("pedido/<int:order_id>/", views.order_detail, name="order_detail"),
]