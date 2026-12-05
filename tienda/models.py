from decimal import Decimal
from django.core.validators import MinValueValidator
from django.db import models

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