from django.db import models
from django.conf import settings
from django.db.models import Sum, Count
from django.core.exceptions import ValidationError

# =========================
#  RESTAURANTE
# =========================
class Restaurante(models.Model):
    nombre = models.CharField(max_length=100)
    dominio = models.CharField(max_length=100, unique=True)
    activo = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Restaurante"
        verbose_name_plural = "Restaurantes"

    def __str__(self):
        return self.nombre


# =========================
#  CATEGORÍAS
# =========================
class Categoria(models.Model):
    restaurante = models.ForeignKey(
        Restaurante,
        on_delete=models.CASCADE,
        related_name="categorias"
    )
    nombre = models.CharField(max_length=100)

    class Meta:
        unique_together = ("restaurante", "nombre")
        ordering = ["nombre"]
        verbose_name = "Categoría"
        verbose_name_plural = "Categorías"

    def __str__(self):
        return self.nombre


# =========================
#  MODIFICADORES
# =========================
class GrupoModificador(models.Model):
    nombre = models.CharField(max_length=100)
    obligatorio = models.BooleanField(default=False)
    multiple = models.BooleanField(default=False)

    class Meta:
        verbose_name = "Grupo de modificadores"
        verbose_name_plural = "Grupos de modificadores"

    def __str__(self):
        return self.nombre


class OpcionModificador(models.Model):
    grupo = models.ForeignKey(
        GrupoModificador,
        related_name="opciones",
        on_delete=models.CASCADE
    )
    nombre = models.CharField(max_length=100)
    precio_extra = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        default=0
    )

    class Meta:
        verbose_name = "Opción de modificador"
        verbose_name_plural = "Opciones de modificadores"

    def __str__(self):
        return f"{self.nombre} (+${self.precio_extra})"


# =========================
#  PRODUCTOS
# =========================
class Producto(models.Model):
    restaurante = models.ForeignKey(
        Restaurante,
        on_delete=models.CASCADE,
        related_name="productos"
    )
    categoria = models.ForeignKey(
        Categoria,
        on_delete=models.CASCADE,
        related_name="productos"
    )
    nombre = models.CharField(max_length=100)
    precio = models.DecimalField(max_digits=8, decimal_places=2)
    activo = models.BooleanField(default=True)

    grupos_modificadores = models.ManyToManyField(
        GrupoModificador,
        blank=True,
        related_name="productos"
    )

    class Meta:
        ordering = ["nombre"]
        verbose_name = "Producto"
        verbose_name_plural = "Productos"

    def __str__(self):
        return f"{self.nombre} - ${self.precio}"


# =========================
#  MESAS
# =========================
class Mesa(models.Model):
    restaurante = models.ForeignKey(
        Restaurante,
        on_delete=models.CASCADE,
        related_name="mesas"
    )
    numero = models.PositiveIntegerField()
    activa = models.BooleanField(default=True)

    class Meta:
        unique_together = ("restaurante", "numero")
        ordering = ["numero"]
        verbose_name = "Mesa"
        verbose_name_plural = "Mesas"

    def __str__(self):
        return f"Mesa {self.numero}"


# =========================
#  PEDIDOS
# =========================
class Pedido(models.Model):
    TIPOS = (
        ("mesa", "Mesa"),
        ("rapida", "Venta rápida"),
        ("llevar", "Para llevar"),
        ("delivery", "Delivery"),
    )

    ESTADOS = (
        ("abierto", "Abierto"),
        ("cerrado", "Cerrado"),
    )

    restaurante = models.ForeignKey(
        Restaurante,
        on_delete=models.CASCADE,
        related_name="pedidos"
    )
    tipo = models.CharField(max_length=20, choices=TIPOS, default="mesa")
    mesa = models.ForeignKey(
        Mesa,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    mesero = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    estado = models.CharField(
        max_length=20,
        choices=ESTADOS,
        default="abierto"
    )
    creado = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-creado"]
        verbose_name = "Pedido"
        verbose_name_plural = "Pedidos"

    def __str__(self):
        return f"Pedido #{self.id} - Mesa {self.mesa.numero if self.mesa else 'N/A'}"

    # 🔑 regla POS
    def tiene_items_no_confirmados(self):
        return self.items.filter(confirmado=False).exists()


# =========================
#  CUENTAS
# =========================
class Cuenta(models.Model):
    pedido = models.ForeignKey(
        Pedido,
        on_delete=models.CASCADE,
        related_name="cuentas"
    )
    nombre = models.CharField(max_length=50, default="Cuenta principal")
    cerrada = models.BooleanField(default=False)

    class Meta:
        verbose_name = "Cuenta"
        verbose_name_plural = "Cuentas"

    def total(self):
        return sum(item.total() for item in self.items.all())

    def __str__(self):
        return self.nombre


# =========================
#  ITEMS DEL PEDIDO (POS)
# =========================
class PedidoItem(models.Model):
    pedido = models.ForeignKey(
        Pedido,
        on_delete=models.CASCADE,
        related_name="items"
    )
    cuenta = models.ForeignKey(
        Cuenta,
        related_name="items",
        on_delete=models.CASCADE
    )
    producto = models.ForeignKey(Producto, on_delete=models.CASCADE)

    opciones_modificadores = models.ManyToManyField(
        OpcionModificador,
        blank=True
    )

    cantidad = models.PositiveIntegerField(default=1)
    comentario = models.TextField(blank=True)

    confirmado = models.BooleanField(default=False)
    creado = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["creado"]
        verbose_name = "Item del pedido"
        verbose_name_plural = "Items del pedido"

    # =========================
    #  VALIDACIONES
    # =========================
    def clean(self):
        if self.pk and self.confirmado:
            raise ValidationError(
                "Este producto ya fue enviado a cocina y no puede modificarse."
            )

        for grupo in self.producto.grupos_modificadores.all():
            opciones = self.opciones_modificadores.filter(grupo=grupo)

            if grupo.obligatorio and not opciones.exists():
                raise ValidationError(
                    f"Debe seleccionar una opción en '{grupo.nombre}'"
                )

            if not grupo.multiple and opciones.count() > 1:
                raise ValidationError(
                    f"Solo puede seleccionar una opción en '{grupo.nombre}'"
                )

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    # =========================
    #  NEGOCIO
    # =========================
    def total(self):
        extras = sum(o.precio_extra for o in self.opciones_modificadores.all())
        return (self.producto.precio + extras) * self.cantidad

    def enviar_a_cocina(self):
        self.confirmado = True
        self.save()

    def __str__(self):
        return f"{self.producto.nombre} x{self.cantidad}"


# =========================
#  PROPINAS
# =========================
class Propina(models.Model):
    cuenta = models.OneToOneField(Cuenta, on_delete=models.CASCADE)
    mesero = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    monto = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    porcentaje = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True
    )
    creada = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Propina"
        verbose_name_plural = "Propinas"

    def calcular(self):
        total = self.cuenta.total()
        return (total * self.porcentaje / 100) if self.porcentaje else self.monto

    def save(self, *args, **kwargs):
        self.monto = self.calcular()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Propina ${self.monto}"


# =========================
#  CORTE DE CAJA
# =========================
class CorteCaja(models.Model):
    restaurante = models.ForeignKey(Restaurante, on_delete=models.CASCADE)
    fecha = models.DateField(auto_now_add=True)
    total_ventas = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total_propinas = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    creado = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Corte de caja"
        verbose_name_plural = "Cortes de caja"

    def __str__(self):
        return f"Corte {self.fecha}"


# =========================
#  FUNCIONES DE NEGOCIO
# =========================
def generar_corte(restaurante):
    cuentas = Cuenta.objects.filter(
        pedido__restaurante=restaurante,
        cerrada=True
    )

    total_ventas = sum(c.total() for c in cuentas)
    total_propinas = (
        Propina.objects
        .filter(cuenta__in=cuentas)
        .aggregate(total=Sum("monto"))
        .get("total") or 0
    )

    return CorteCaja.objects.create(
        restaurante=restaurante,
        total_ventas=total_ventas,
        total_propinas=total_propinas,
    )


def ranking_productos(restaurante):
    return (
        PedidoItem.objects
        .filter(pedido__restaurante=restaurante)
        .values("producto__nombre")
        .annotate(total=Count("id"))
        .order_by("-total")
    )


def ranking_meseros(restaurante):
    return (
        PedidoItem.objects
        .filter(
            pedido__restaurante=restaurante,
            pedido__mesero__isnull=False
        )
        .values("pedido__mesero__username")
        .annotate(total=Count("id"))
        .order_by("-total")
    )
