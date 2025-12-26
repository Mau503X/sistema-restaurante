from django.shortcuts import render, redirect, get_object_or_404
from django.utils.timezone import now
from django.db.models import Sum

from .models import (
    Restaurante,
    Categoria,
    Mesa,
    Pedido,
    PedidoItem,
    Cuenta,
    Propina,
    ranking_productos,
    ranking_meseros,
)

# ======================================================
# MENÚ (CLIENTE / MESERO)
# ======================================================
def menu(request):
    categorias = Categoria.objects.all()
    return render(
        request,
        "restaurantes/menu/menu.html",
        {
            "categorias": categorias,
        },
    )


# ======================================================
# DASHBOARD (ADMIN)
# ======================================================
def dashboard_restaurante(request):
    restaurante = Restaurante.objects.first()

    if not restaurante:
        return render(
            request,
            "restaurantes/dashboard/dashboard.html",
            {
                "productos": [],
                "meseros": [],
                "total_ventas": 0,
                "total_propinas": 0,
            },
        )

    productos = ranking_productos(restaurante)
    meseros = ranking_meseros(restaurante)

    hoy = now().date()

    cuentas = Cuenta.objects.filter(
        pedido__restaurante=restaurante,
        cerrada=True,
        pedido__creado__date=hoy,
    )

    total_ventas = sum(c.total() for c in cuentas)

    total_propinas = (
        Propina.objects.filter(cuenta__in=cuentas)
        .aggregate(total=Sum("monto"))
        .get("total") or 0
    )

    return render(
        request,
        "restaurantes/dashboard/dashboard.html",
        {
            "productos": productos,
            "meseros": meseros,
            "total_ventas": total_ventas,
            "total_propinas": total_propinas,
        },
    )


# ======================================================
# POS - VISTA DE MESAS (MESERO)
# ======================================================
def vista_mesas(request):
    """
    Pantalla visual de mesas (POS):
    - Mesas activas
    - Acceso táctil
    """
    restaurante = Restaurante.objects.first()

    mesas = Mesa.objects.filter(
        restaurante=restaurante,
        activa=True
    ).order_by("numero")

    return render(
        request,
        "restaurantes/pos/mesas.html",
        {
            "mesas": mesas,
        },
    )


# ======================================================
# POS - DETALLE DE MESA (AGREGAR PRODUCTOS)
# ======================================================
def pos_mesa(request, mesa_id):
    mesa = get_object_or_404(Mesa, id=mesa_id)

    pedido, _ = Pedido.objects.get_or_create(
        mesa=mesa,
        estado="abierto",
        defaults={
            "restaurante": mesa.restaurante,
            "tipo": "mesa",
        }
    )

    cuenta, _ = Cuenta.objects.get_or_create(
        pedido=pedido,
        nombre="Cuenta principal",
        defaults={"cerrada": False}
    )

    categorias = Categoria.objects.filter(
        restaurante=mesa.restaurante
    ).prefetch_related("productos")

    items = PedidoItem.objects.filter(
        pedido=pedido,
        confirmado=False
    ).select_related("producto")

    total = sum(item.total() for item in items)

    return render(
        request,
        "restaurantes/pos/mesa_detalle.html",
        {
            "mesa": mesa,
            "pedido": pedido,
            "cuenta": cuenta,
            "categorias": categorias,
            "items": items,
            "total": total,
        },
    )


# ======================================================
# COCINA (KDS)
# ======================================================
def cocina_kds(request):
    """
    Pantalla de cocina:
    - Muestra SOLO items confirmados
    - Ordenados por hora
    """

    items = (
        PedidoItem.objects
        .filter(confirmado=True)
        .select_related("pedido", "producto", "pedido__mesa")
        .order_by("creado")
    )

    return render(
        request,
        "restaurantes/cocina/cocina.html",
        {
            "items": items,
        },
    )


# ======================================================
# MARCAR ITEM COMO PREPARADO (COCINA)
# ======================================================
def marcar_item_preparado(request, item_id):
    """
    Acción desde cocina.
    (Luego se puede ampliar a 'listo', 'entregado', etc.)
    """
    if request.method != "POST":
        return redirect("restaurantes:cocina")

    item = get_object_or_404(PedidoItem, id=item_id)
    # Aquí solo ejemplo, luego puedes agregar estados
    item.save()

    return redirect("restaurantes:cocina")
