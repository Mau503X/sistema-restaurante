from pathlib import Path

# =========================
#  BASE
# =========================

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = "django-insecure-dev-key"

DEBUG = True

ALLOWED_HOSTS = [
    "127.0.0.1",
    "localhost",
]

# =========================
#  APPLICATIONS
# =========================

INSTALLED_APPS = [
    "jazzmin",  # 👈 SIEMPRE PRIMERO
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",

    "restaurantes",
]

# =========================
#  MIDDLEWARE
# =========================

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

# =========================
#  URLS
# =========================

ROOT_URLCONF = "core.urls"

# =========================
#  TEMPLATES
# =========================

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

# =========================
#  WSGI
# =========================

WSGI_APPLICATION = "core.wsgi.application"

# =========================
#  DATABASE
# =========================

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

# =========================
#  STATIC FILES
# =========================

STATIC_URL = "static/"

STATICFILES_DIRS = [
    BASE_DIR / "static",
]

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# =========================
#  JAZZMIN (ADMIN VISUAL)
# =========================

JAZZMIN_SETTINGS = {

    # =========================
    #  BRANDING
    # =========================
    "site_title": "Sistema Restaurante",
    "site_header": "Sistema Restaurante",
    "site_brand": "Sistema Restaurante",

    "site_logo": "img/logo.png",
    "login_logo": "img/logo.png",
    "login_logo_dark": "img/logo.png",

    "welcome_sign": "Bienvenido al Panel",

    # =========================
    #  APARIENCIA
    # =========================
    "theme": "default",
    "dark_mode_theme": "darkly",

    # ❌ QUITAMOS EL BUILDER (causa desorden)
    "show_ui_builder": False,

    # =========================
    #  UX / NAVEGACIÓN
    # =========================
    "show_sidebar": True,
    "navigation_expanded": True,

    # =========================
    #  CSS PERSONALIZADO
    # =========================
    "custom_css": "css/custom.css",

    # =========================
    #  ICONOS
    # =========================
    "icons": {

        # --- ADMINISTRACIÓN ---
        "auth.user": "fas fa-users",
        "auth.Group": "fas fa-user-shield",

        # --- RESTAURANTE ---
        "restaurantes.Restaurante": "fas fa-store",

        # --- PRODUCTOS ---
        "restaurantes.Categoria": "fas fa-tags",
        "restaurantes.Producto": "fas fa-utensils",
        "restaurantes.GrupoModificador": "fas fa-sliders-h",

        # --- MESAS / PEDIDOS ---
        "restaurantes.Mesa": "fas fa-chair",
        "restaurantes.Pedido": "fas fa-receipt",

        # --- CAJA ---
        "restaurantes.Cuenta": "fas fa-cash-register",
        "restaurantes.CorteCaja": "fas fa-file-invoice-dollar",
    },

    # =========================
    #  ORDENAR EL MENÚ (CLAVE 🔑)
    # =========================
    "order_with_respect_to": [
        "restaurantes",

        "restaurantes.Mesa",
        "restaurantes.Pedido",

        "restaurantes.Cuenta",
        "restaurantes.CorteCaja",

        "restaurantes.Categoria",
        "restaurantes.Producto",
        "restaurantes.GrupoModificador",

        "auth.user",
        "auth.Group",
    ],

    # =========================
    #  ETIQUETAS CLARAS
    # =========================
    "changeform_format": "horizontal_tabs",
    "changeform_format_overrides": {
        "restaurantes.producto": "collapsible",
        "restaurantes.cuenta": "tabs",
    },
}
