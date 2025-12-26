from django.contrib import admin
from django import forms
from django.core.exceptions import ValidationError

from .models import (
    Restaurante,
    Categoria,
    Producto,
    GrupoModificador,
    OpcionModificador,
    Mesa,
    Pedido,
    Cuenta,
    PedidoItem,
    Propina,
    CorteCaja,
    generar_corte,
)

# =========================
#  INLINES
# =========================
class OpcionModificadorInline(admin.TabularInline):
    model = OpcionModificador
    extra = 1
    verbose_name = "🧂 Opción"
    verbose_name_plural = "🧂 Opciones"


# =========================
#  MODIFICADORES
# =========================
@admin.register(GrupoModificador)
class GrupoModificadorAdmin(admin.ModelAdmin):
    list_display = ("nombre", "icono_obligatorio", "icono_multiple")
    list_filter = ("obligatorio", "multiple")
    search_fields = ("nombre",)
    inlines = [OpcionModificadorInline]

    fieldsets = (
        ("🧩 Grupo de modificadores", {
            "fields": ("nombre",)
        }),
        ("⚙️ Configuración", {
            "fields": ("obligatorio", "multiple"),
            "description": "Define si el cliente debe elegir opciones y si puede seleccionar más de una."
        }),
    )

    def icono_obligatorio(self, obj):
        return "✅" if obj.obligatorio else "❌"
    icono_obligatorio.short_description = "Obligatorio"

    def icono_multiple(self, obj):
        return "🔢" if obj.multiple else "1️⃣"
    icono_multiple.short_description = "Selección"


# =========================
#  PRODUCTOS
# =========================
@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    list_display = ("nombre", "precio", "icono_activo")
    list_filter = ("activo", "categoria")
    search_fields = ("nombre",)
    filter_horizontal = ("grupos_modificadores",)

    fieldsets = (
        ("📦 Información del producto", {
            "fields": ("restaurante", "categoria", "nombre", "precio", "activo")
        }),
        ("🧂 Modificadores (opcional)", {
            "fields": ("grupos_modificadores",),
            "description": "Asigna solo si el producto necesita modificadores"
        }),
    )

    def icono_activo(self, obj):
        return "🟢" if obj.activo else "🔴"
    icono_activo.short_description = "Estado"


# =========================
#  VALIDACIÓN PROFESIONAL
# =========================
class PedidoItemAdminForm(forms.ModelForm):
    class Meta:
        model = PedidoItem
        fields = "__all__"

    def clean(self):
        cleaned_data = super().clean()
        producto = cleaned_data.get("producto")
        opciones = cleaned_data.get("opciones_modificadores")

        if not producto or not opciones:
            return cleaned_data

        for grupo in producto.grupos_modificadores.all():
            seleccionadas = opciones.filter(grupo=grupo)

            # ❌ Más de una opción cuando no es múltiple
            if not grupo.multiple and seleccionadas.count() > 1:
                raise ValidationError(
                    f"❌ El modificador '{grupo.nombre}' solo permite una opción."
                )

            # ❌ Grupo obligatorio sin selección
            if grupo.obligatorio and seleccionadas.count() == 0:
                raise ValidationError(
                    f"❌ El modificador '{grupo.nombre}' es obligatorio."
                )

        return cleaned_data


# =========================
#  ITEMS DEL PEDIDO
# =========================
@admin.register(PedidoItem)
class PedidoItemAdmin(admin.ModelAdmin):
    form = PedidoItemAdminForm
    list_display = ("producto", "cantidad", "cuenta")
    filter_horizontal = ("opciones_modificadores",)


# =========================
#  CORTE DE CAJA
# =========================
@admin.action(description="💰 Generar corte de caja")
def generar_corte_admin(modeladmin, request, queryset):
    for restaurante in queryset:
        generar_corte(restaurante)


@admin.register(Restaurante)
class RestauranteAdmin(admin.ModelAdmin):
    list_display = ("nombre", "dominio", "activo")
    actions = [generar_corte_admin]


# =========================
#  REGISTROS SIMPLES
# =========================
admin.site.register(Categoria)
admin.site.register(Mesa)
admin.site.register(Pedido)
admin.site.register(Cuenta)
admin.site.register(Propina)
admin.site.register(CorteCaja)



