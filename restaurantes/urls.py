from django.urls import path
from django.views.generic import RedirectView
from django.conf import settings

from . import views

app_name = "restaurantes"

# ==================================================
# URLS PRINCIPALES DEL SISTEMA
# ==================================================
urlpatterns = [

    # --------------------------
    # MENÚ (CLIENTE / MESERO)
    # --------------------------
    path(
        "menu/",
        views.menu,
        name="menu",
    ),

    # --------------------------
    # DASHBOARD (ADMIN)
    # --------------------------
    path(
        "dashboard/",
        views.dashboard_restaurante,
        name="dashboard",
    ),

    # --------------------------
    # POS - MESERO
    # --------------------------
    path(
        "pos/mesas/",
        views.vista_mesas,
        name="vista_mesas",
    ),
    path(
        "pos/mesa/<int:mesa_id>/",
        views.pos_mesa,
        name="pos_mesa",
    ),

    # --------------------------
    # COCINA (KDS)
    # --------------------------
    path(
        "cocina/",
        views.cocina_kds,
        name="cocina",
    ),
    path(
        "cocina/item/<int:item_id>/listo/",
        views.marcar_item_preparado,
        name="item_preparado",
    ),

    # --------------------------
    # FAVICON (ESTÉTICO)
    # --------------------------
    path(
        "favicon.ico",
        RedirectView.as_view(
            url=settings.STATIC_URL + "favicon.ico",
            permanent=False,
        ),
    ),
]
