from decimal import Decimal
from django.core.validators import MinValueValidator
from django.db import models
from django.conf import settings
from django.urls import reverse

class Category(models.Model):
    name = models.CharField("nombre", max_length=100, unique=True)
    slug = models.SlugField(max_length=100, unique=True)
    
    class Meta:
        verbose_name = "categoría"
        verbose_name_plural = "categorías"
        ordering = ["name"]

    def __str__(self):
        return self.name
    
class Product(models.Model):
        category = models.ForeignKey(
            Category, 
            on_delete=models.PROTECT, 
            related_name="products",
            verbose_name="categoría"
        )
        name = models.CharField("nombre", max_length=200, unique=True)
        slug = models.SlugField(max_length=200, unique=True)
        description = models.TextField("descripción", blank=True)
        image = models.ImageField("imagen", upload_to="productos/%Y/%m/", blank=True)
        price = models.DecimalField(
            "precio", 
            max_digits=10, 
            decimal_places=2, 
            validators=[MinValueValidator(Decimal("0.01"))]
        )
        stock = models.PositiveIntegerField(default=0)
        available = models.BooleanField("disponible", default=True)
        created_at = models.DateTimeField("creado el", auto_now_add=True)
        updated_at = models.DateTimeField("actualizado el", auto_now=True)

        class Meta:
            verbose_name = "producto"
            verbose_name_plural = "productos"
            ordering = ["name"]

        def __str__(self):
            return self.name
        
        def get_absolute_url(self):
            return reverse("tienda:product_detail", args=[self.id, self.slug])
        
        
class Order(models.Model):
    class Status(models.TextChoices):
        PENDIENTE = "pendiente", "Pendiente de pago"
        PAGADO = "pagado", "Pagado"
        ENVIADO = "enviado", "Enviado"
        ENTREGADO = "entregado", "Entregado"
        CANCELADO = "cancelado", "Cancelado"
    
    TRANSICIONES = {
            Status.PENDIENTE: [Status.CANCELADO],
            Status.PAGADO: [Status.ENVIADO, Status.CANCELADO],
            Status.ENVIADO: [Status.ENTREGADO],
            Status.ENTREGADO: [],
            Status.CANCELADO: [],
        }

    def estados_permitidos(self):
            return self.TRANSICIONES.get(self.status, [])
    
    COLORES_ESTADO = {
        Status.PENDIENTE: "warning",
        Status.PAGADO: "primary",
        Status.ENVIADO: "info",
        Status.ENTREGADO: "success",
        Status.CANCELADO: "secondary",
    }

    def get_status_color(self):
        return self.COLORES_ESTADO.get(self.status, "secondary")     
    
        
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="orders",
        verbose_name="cliente"
    )
    full_name = models.CharField("nombre completo", max_length=200)
    address = models.CharField("dirección", max_length=300)
    postal_code = models.CharField("código postal", max_length=10)
    city = models.CharField("ciudad", max_length=100)
    status = models.CharField(
        "estado",
        max_length=20,
        choices=Status.choices,
        default=Status.PENDIENTE,
    )
    created_at = models.DateTimeField("creado el", auto_now_add=True)
    updated_at = models.DateTimeField("actualizado el", auto_now=True)
    
    class Meta:
        verbose_name = "pedido"
        verbose_name_plural = "pedidos"
        ordering = ["-created_at"]
        
    def __str__(self):
        return f"Pedido {self.id}"
    
    def get_total_cost(self):
        return sum(item.get_cost() for item in self.items.all())
    
class OrderItem(models.Model):
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name="items",
        verbose_name="pedido"
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        related_name="order_items",
        verbose_name="producto"
    )
    price = models.DecimalField(
        "precio", 
        max_digits=10, 
        decimal_places=2, 
    )
    quantity = models.PositiveIntegerField(
        "cantidad", 
        default=1,
        validators=[MinValueValidator(1)]
    )

    class Meta:
        verbose_name = "linea de pedido"
        verbose_name_plural = "lineas de pedido"
        constraints = [
            models.UniqueConstraint(
                fields=["order", "product"],
                name="producto_unico_por_pedido"
            )
        ]

    def __str__(self):
        return f"{self.quantity}"

    def get_cost(self):
        return self.price * self.quantity