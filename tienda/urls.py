from django.urls import path

from . import views

app_name = 'tienda'

urlpatterns = [
    path('', views.product_list, name='product_list'),
    path('categoria/<slug:category_slug>/', views.product_list, name='product_list_by_category'),
    path('producto/<int:id>/<slug:slug>/', views.product_detail, name='product_detail'),
    path('pedido/crear/', views.order_create, name='order_create'),
    path("mis-pedidos/", views.my_orders, name="my_orders"),
    path("pedido/<int:order_id>/", views.order_detail, name="order_detail"),
]