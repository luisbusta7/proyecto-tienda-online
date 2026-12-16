# Tienda Online Minimalista

E-commerce básico sin pasarela de pago real, desarrollado con Django como tarea del módulo de Django del máster Full Stack (propuesta 11: Tienda Online Minimalista).

## Demo online

🔗 https://luisbusta7tienda.pythonanywhere.com

| Usuario | Contraseña | Rol |
|---|---|---|
| cliente1 | DemoTienda2026 | Cliente: compra, paga y ve sus pedidos |
| administrador1 | DemoTienda2026 | Administrador: gestiona todos los pedidos desde el panel |

Pago simulado: tarjeta `4242 4242 4242 4242` (aprobado) o `4000 0000 0000 0002` (denegado), cualquier fecha futura y cualquier CVC de 3 dígitos.

Desplegado en PythonAnywhere.

## Funcionalidades

- **Catálogo de productos** con filtro por categoría y página de detalle.
- **Carga de imágenes** de productos.
- **Carrito** guardado en la sesión: añadir, cambiar cantidades y quitar, con control de stock.
- **Registro, inicio y cierre de sesión** de clientes.
- **Creación de pedidos** desde el carrito y página "Mis pedidos".
- **Pasarela de pago simulada** con validación de tarjeta (algoritmo de Luhn, caducidad y CVC).
- **Panel de gestión de pedidos con roles:**
  - Los clientes solo ven y pagan sus propios pedidos.
  - Los administradores ven todos los pedidos, los filtran, los buscan y cambian su estado.

## Tecnologías

- Python 3.12 y Django 6.1
- SQLite
- Bootstrap 5.3 y django-crispy-forms
- Pillow (imágenes)
- python-dotenv (variables de entorno)

## Modelos

- **User**: usuario personalizado con el campo `role` (cliente o administrador).
- **Category**: categoría de productos.
- **Product**: producto con precio, stock, imagen y disponibilidad.
- **Order**: pedido de un cliente con datos de envío y estado.
- **OrderItem**: línea de un pedido, con el precio del momento de la compra.
- **Payment**: intento de pago de un pedido; solo guarda los 4 últimos dígitos de la tarjeta.

## Instalación

```bash
git clone https://github.com/luisbusta7/proyecto-tienda-online.git
cd proyecto-tienda-online
python3 -m venv venv
source venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Pega la clave generada en `SECRET_KEY` dentro de `.env` y después:

```bash
python manage.py migrate
python manage.py cargar_demo
python manage.py createsuperuser
python manage.py runserver
```

Abre http://127.0.0.1:8000/. El admin de Django está en `/admin/` y el panel de pedidos en `/panel/`.

Para crear administradores de la tienda, entra en `/admin/` y cambia el **rol** del usuario a Administrador.

## Tests

Para ejecutar los tests:

```bash
python manage.py test
```

## Decisiones de diseño

- **Precio congelado en OrderItem**: cada línea guarda el precio del momento de la compra, así el historial no cambia si cambia el precio del producto.
- **Carrito en la sesión**: funciona sin iniciar sesión y no llena la base de datos de carritos abandonados. El precio se lee siempre del producto, nunca de la sesión.
- **Transacciones atómicas**: crear un pedido (líneas y descuento de stock) y registrar un pago se hacen con `transaction.atomic()`; si algo falla, no queda nada a medias.
- **Máquina de estados en el modelo**: las transiciones permitidas de un pedido están en `Order`, y al cancelar se devuelve el stock con expresiones `F()`.
- **Pasarela aislada**: la simulación está en `pagos/gateway.py`; para usar una pasarela real solo habría que cambiar ese archivo.
- **404 frente a 403**: un pedido ajeno devuelve 404 para no revelar su existencia; entrar al panel sin el rol administrador devuelve 403.
- **Optimización de consultas** con `select_related` y `prefetch_related` para evitar el problema N+1.

## Mejoras posibles

- Reembolso automático al cancelar un pedido ya pagado.
- Bloqueo del pedido con `select_for_update` durante el pago para evitar cobros duplicados simultáneos.
- Integración con una pasarela real (por ejemplo Stripe).
- PostgreSQL en producción.