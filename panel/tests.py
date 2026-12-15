from decimal import Decimal

from django.test import TestCase
from django.urls import reverse

from tienda.models import Category, Order, OrderItem, Product
from usuarios.models import User


class PanelTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        categoria = Category.objects.create(name="Camisetas", slug="camisetas")
        cls.producto = Product.objects.create(
            category=categoria, name="Camiseta", slug="camiseta", price=Decimal("19.99"), stock=3
        )
        cls.cliente = User.objects.create_user(username="cliente", password="ClaveSegura123")
        cls.admin = User.objects.create_user(
            username="admin", password="ClaveSegura123", role=User.Role.ADMINISTRADOR
        )
        cls.pedido = Order.objects.create(
            user=cls.cliente,
            full_name="Luis",
            address="Calle 1",
            city="Madrid",
            postal_code="28001",
            status=Order.Status.PAGADO,
        )
        OrderItem.objects.create(order=cls.pedido, product=cls.producto, price=Decimal("19.99"), quantity=2)
        cls.url_lista = reverse("panel:order_list")
        cls.url_detalle = reverse("panel:order_detail", args=[cls.pedido.id])

    def test_anonimo_es_enviado_al_login(self):
        respuesta = self.client.get(self.url_lista)
        self.assertEqual(respuesta.status_code, 302)
        self.assertIn(reverse("usuarios:login"), respuesta.url)

    def test_cliente_recibe_403(self):
        self.client.force_login(self.cliente)
        respuesta = self.client.get(self.url_lista)
        self.assertEqual(respuesta.status_code, 403)

    def test_administrador_ve_todos_los_pedidos(self):
        self.client.force_login(self.admin)
        respuesta = self.client.get(self.url_lista)
        self.assertContains(respuesta, f"Pedido {self.pedido.id}")

    def test_cancelar_un_pedido_devuelve_el_stock(self):
        self.client.force_login(self.admin)
        self.client.post(self.url_detalle, {"status": Order.Status.CANCELADO})

        self.pedido.refresh_from_db()
        self.producto.refresh_from_db()
        self.assertEqual(self.pedido.status, Order.Status.CANCELADO)
        self.assertEqual(self.producto.stock, 5)

    def test_transicion_no_permitida_se_rechaza(self):
        self.client.force_login(self.admin)
        self.client.post(self.url_detalle, {"status": Order.Status.ENTREGADO})

        self.pedido.refresh_from_db()
        self.assertEqual(self.pedido.status, Order.Status.PAGADO)