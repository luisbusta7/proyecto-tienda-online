from decimal import Decimal

from django.test import SimpleTestCase, TestCase
from django.urls import reverse

from tienda.models import Category, Order, OrderItem, Product
from usuarios.models import User

from .forms import luhn_valido

TARJETA_OK = {
    "card_holder": "Luis Prueba",
    "card_number": "4242 4242 4242 4242",
    "expiry": "12/99",
    "cvc": "123",
}


class LuhnTests(SimpleTestCase):
    def test_tarjetas_de_prueba_son_validas(self):
        self.assertTrue(luhn_valido("4242424242424242"))
        self.assertTrue(luhn_valido("4000000000000002"))

    def test_numero_mal_tecleado_no_es_valido(self):
        self.assertFalse(luhn_valido("4242424242424241"))


class PagoTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        categoria = Category.objects.create(name="Camisetas", slug="camisetas")
        producto = Product.objects.create(
            category=categoria, name="Camiseta", slug="camiseta", price=Decimal("19.99"), stock=5
        )
        cls.cliente = User.objects.create_user(username="cliente", password="ClaveSegura123")
        cls.otro = User.objects.create_user(username="otro", password="ClaveSegura123")
        cls.pedido = Order.objects.create(
            user=cls.cliente, full_name="Luis", address="Calle 1", city="Madrid", postal_code="28001"
        )
        OrderItem.objects.create(order=cls.pedido, product=producto, price=Decimal("19.99"), quantity=2)
        cls.url = reverse("pagos:process", args=[cls.pedido.id])

    def test_pago_aprobado_marca_el_pedido_como_pagado(self):
        self.client.force_login(self.cliente)
        self.client.post(self.url, TARJETA_OK)

        self.pedido.refresh_from_db()
        self.assertEqual(self.pedido.status, Order.Status.PAGADO)
        pago = self.pedido.payments.get()
        self.assertEqual(pago.amount, Decimal("39.98"))
        self.assertEqual(pago.card_last4dig, "4242")

    def test_pago_denegado_deja_el_pedido_pendiente(self):
        self.client.force_login(self.cliente)
        self.client.post(self.url, {**TARJETA_OK, "card_number": "4000 0000 0000 0002"})

        self.pedido.refresh_from_db()
        self.assertEqual(self.pedido.status, Order.Status.PENDIENTE)
        self.assertEqual(self.pedido.payments.get().status, "denegado")

    def test_pedido_pagado_no_se_puede_pagar_otra_vez(self):
        Order.objects.filter(id=self.pedido.id).update(status=Order.Status.PAGADO)
        self.client.force_login(self.cliente)

        self.client.post(self.url, TARJETA_OK)

        self.assertFalse(self.pedido.payments.exists())

    def test_no_se_puede_pagar_un_pedido_ajeno(self):
        self.client.force_login(self.otro)
        respuesta = self.client.post(self.url, TARJETA_OK)
        self.assertEqual(respuesta.status_code, 404)