from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    class Role(models.TextChoices):
        CLIENTE = 'cliente', 'Cliente'
        ADMINISTRADOR = 'administrador', 'Administrador'

    role = models.CharField(
        "rol",
        max_length=20,
        choices=Role.choices,
        default=Role.CLIENTE,
    )
    
    @property
    def es_administrador(self):
        return (
            self.role == self.Role.ADMINISTRADOR 
            or self.is_superuser
        )
            
    def __str__(self):
        return self.username
    
    