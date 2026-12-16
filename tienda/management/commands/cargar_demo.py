import uuid
from decimal import Decimal

from django.conf import settings
from django.core.files import File
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils.text import slugify

from pagos.models import Payment
from tienda.models import Category, Order, OrderItem, Product
from usuarios.models import User

CARPETA_IMAGENES = settings.BASE_DIR / "demo" / "imagenes"
CONTRASENA_DEMO = "DemoTienda2026"

CATALOGO = {
    "Construcción": [
        ("Bloques de madera", "50 bloques de madera natural en colores y formas variadas. Para construir torres, casas y todo lo que imagines.", "24.90", 15),
        ("Construcción magnética", "Set de 60 piezas magnéticas para crear figuras en 2D y 3D. Las piezas se unen solas.", "39.90", 8),
        ("Tren de madera", "Locomotora, dos vagones y 20 piezas de vía para montar circuitos.", "34.50", 6),
    ],
    "Juegos de mesa": [
        ("Ajedrez de madera", "Tablero plegable con piezas de madera talladas. Las piezas se guardan dentro del tablero.", "29.90", 10),
        ("Puzle de 1000 piezas", "Puzle de paisaje de montaña con 1000 piezas. Tamaño montado: 68 x 48 cm.", "14.95", 20),
        ("Dominó clásico", "28 fichas con caja de madera. Un clásico para jugar en familia.", "9.90", 0),
    ],
    "Peluches": [
        ("Oso de peluche", "Oso de peluche de 30 cm, suave y lavable a máquina.", "19.90", 12),
        ("Conejo de peluche", "Conejo de orejas largas de 25 cm, con tejido extrasuave.", "17.50", 9),
        ("Dinosaurio de peluche", "Dinosaurio verde de 35 cm, ideal para los más pequeños.", "22.00", 7),
    ],
}


class Command(BaseCommand):
    help = "Carga datos de demostración: categorías, productos con foto, usuarios y pedidos."

    def add_arguments(self, parser):
        parser.add_argument(
            "--borrar",
            action="store_true",
            help="Borra pedidos, pagos, productos y categorías antes de cargar la demo.",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        if options["borrar"]:
            self.borrar_datos()

        self.crear_catalogo()
        cliente = self.crear_usuario("cliente1", User.Role.CLIENTE, first_name="Lucía", last_name="García")
        self.crear_usuario("administrador1", User.Role.ADMINISTRADOR, first_name="Admin", last_name="Tienda")
        self.crear_pedidos(cliente)

        self.stdout.write(self.style.SUCCESS("Demo cargada correctamente."))

    def borrar_datos(self):
        Payment.objects.all().delete()
        OrderItem.objects.all().delete()
        Order.objects.all().delete()
        Product.objects.all().delete()
        Category.objects.all().delete()
        self.stdout.write("Datos anteriores borrados.")

    def crear_catalogo(self):
        for nombre_categoria, productos in CATALOGO.items():
            categoria, _ = Category.objects.get_or_create(
                slug=slugify(nombre_categoria),
                defaults={"name": nombre_categoria},
            )
            for nombre, descripcion, precio, stock in productos:
                producto, creado = Product.objects.get_or_create(
                    slug=slugify(nombre),
                    defaults={
                        "category": categoria,
                        "name": nombre,
                        "description": descripcion,
                        "price": Decimal(precio),
                        "stock": stock,
                    },
                )
                if creado:
                    self.poner_imagen(producto)
                    self.stdout.write(f"  Producto creado: {nombre}")

    def poner_imagen(self, producto):
        ruta = CARPETA_IMAGENES / f"{producto.slug}.jpg"
        if not ruta.exists():
            self.stdout.write(self.style.WARNING(f"  Falta la imagen {ruta.name}"))
            return
        with ruta.open("rb") as archivo:
            producto.image.save(ruta.name, File(archivo), save=True)

    def crear_usuario(self, username, role, **datos):
        usuario, creado = User.objects.get_or_create(
            username=username,
            defaults={"role": role, "email": f"{username}@example.com", **datos},
        )
        if creado:
            usuario.set_password(CONTRASENA_DEMO)
            usuario.save()
            self.stdout.write(f"  Usuario creado: {username}")
        return usuario

    def crear_pedidos(self, cliente):
        if cliente.orders.exists():
            return

        productos = Product.objects.filter(stock__gt=0)[:4]
        estados = [
            Order.Status.ENTREGADO,
            Order.Status.ENVIADO,
            Order.Status.PAGADO,
            Order.Status.PENDIENTE,
        ]

        for producto, estado in zip(productos, estados):
            pedido = Order.objects.create(
                user=cliente,
                full_name=cliente.get_full_name(),
                address="Calle de la Demo 1",
                city="Madrid",
                postal_code="28001",
                status=estado,
            )
            OrderItem.objects.create(order=pedido, product=producto, price=producto.price, quantity=1)
            producto.stock -= 1
            producto.save(update_fields=["stock"])

            if estado != Order.Status.PENDIENTE:
                Payment.objects.create(
                    order=pedido,
                    amount=producto.price,
                    card_last4dig="4242",
                    status=Payment.Status.APROBADO,
                    transaction_id=uuid.uuid4().hex,
                )
        self.stdout.write("  Pedidos de ejemplo creados.")