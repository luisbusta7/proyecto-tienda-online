from decimal import Decimal

from django.test import TestCase
from django.urls import reverse

from usuarios.models import User

from .models import Category, Order, Product

DATOS_ENVIO = {
    "full_name": "Luis Prueba",
    "address": "Calle Mayor 1",
    "city": "Madrid",
    "postal_code": "28001",
}


class TiendaTestCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.categoria = Category.objects.create(name="Camisetas", slug="camisetas")
        cls.producto = Product.objects.create(
            category=cls.categoria,
            name="Camiseta roja",
            slug="camiseta-roja",
            price=Decimal("19.99"),
            stock=5,
        )
        cls.oculto = Product.objects.create(
            category=cls.categoria,
            name="Camiseta oculta",
            slug="camiseta-oculta",
            price=Decimal("9.99"),
            stock=5,
            available=False,
        )
        cls.cliente = User.objects.create_user(username="cliente", password="ClaveSegura123")
        cls.otro = User.objects.create_user(username="otro", password="ClaveSegura123")

    def anadir_al_carrito(self, cantidad):
        return self.client.post(
            reverse("carrito:cart_add", args=[self.producto.id]),
            {"quantity": cantidad},
        )


class CatalogoTests(TiendaTestCase):
    def test_listado_muestra_solo_productos_disponibles(self):
        respuesta = self.client.get(reverse("tienda:product_list"))
        self.assertContains(respuesta, "Camiseta roja")
        self.assertNotContains(respuesta, "Camiseta oculta")

    def test_detalle_de_producto_oculto_da_404(self):
        respuesta = self.client.get(self.oculto.get_absolute_url())
        self.assertEqual(respuesta.status_code, 404)

    def test_categoria_inexistente_da_404(self):
        respuesta = self.client.get(reverse("tienda:product_list_by_category", args=["no-existe"]))
        self.assertEqual(respuesta.status_code, 404)


class PedidoTests(TiendaTestCase):
    def test_crear_pedido_exige_iniciar_sesion(self):
        url = reverse("tienda:order_create")
        respuesta = self.client.get(url)
        self.assertRedirects(respuesta, f"{reverse('usuarios:login')}?next={url}")

    def test_crear_pedido_descuenta_stock_y_congela_el_precio(self):
        self.client.force_login(self.cliente)
        self.anadir_al_carrito(2)

        respuesta = self.client.post(reverse("tienda:order_create"), DATOS_ENVIO)

        pedido = Order.objects.get(user=self.cliente)
        self.assertRedirects(respuesta, reverse("pagos:process", args=[pedido.id]))
        linea = pedido.items.get()
        self.assertEqual(linea.quantity, 2)
        self.assertEqual(linea.price, Decimal("19.99"))
        self.producto.refresh_from_db()
        self.assertEqual(self.producto.stock, 3)

    def test_sin_stock_suficiente_no_se_crea_el_pedido(self):
        self.client.force_login(self.cliente)
        self.anadir_al_carrito(3)
        Product.objects.filter(id=self.producto.id).update(stock=1)

        respuesta = self.client.post(reverse("tienda:order_create"), DATOS_ENVIO)

        self.assertRedirects(respuesta, reverse("carrito:cart_detail"))
        self.assertFalse(Order.objects.exists())

    def test_codigo_postal_invalido_muestra_error(self):
        self.client.force_login(self.cliente)
        self.anadir_al_carrito(1)
        datos = {**DATOS_ENVIO, "postal_code": "123"}

        respuesta = self.client.post(reverse("tienda:order_create"), datos)

        self.assertContains(respuesta, "5 dígitos")
        self.assertFalse(Order.objects.exists())

    def test_cliente_no_puede_ver_pedidos_ajenos(self):
        pedido_ajeno = Order.objects.create(user=self.otro, **DATOS_ENVIO)
        self.client.force_login(self.cliente)

        respuesta = self.client.get(reverse("tienda:order_detail", args=[pedido_ajeno.id]))

        self.assertEqual(respuesta.status_code, 404)