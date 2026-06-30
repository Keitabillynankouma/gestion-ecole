"""
Configuration Django du projet « Gestion d'école ».

Architecture multi-tenant : django-tenants isole chaque école dans son propre
schéma PostgreSQL. On distingue :
  - SHARED_APPS : tables du schéma PUBLIC (partagées) — notamment la liste des écoles.
  - TENANT_APPS : tables recopiées dans le schéma de CHAQUE école (données isolées).

Chaque école est accessible par un sous-domaine, ex. ecole1.localhost:8000.
"""

import os
from pathlib import Path
from datetime import timedelta

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent

# Charge les variables du fichier .env
load_dotenv(BASE_DIR / ".env")

SECRET_KEY = os.getenv("SECRET_KEY", "cle-de-developpement-non-securisee")
DEBUG = os.getenv("DEBUG", "True").lower() == "true"
ALLOWED_HOSTS = [h.strip() for h in os.getenv("ALLOWED_HOSTS", "localhost,127.0.0.1,.localhost").split(",")]


# ---------------------------------------------------------------------------
# Applications
# ---------------------------------------------------------------------------
# SHARED_APPS : tables du schéma public (partagé).
# IMPORTANT : on place ici "comptes" (le modèle Utilisateur) ET les apps d'auth.
# Raison : django-tenants exige que l'app du AUTH_USER_MODEL soit présente lors
# de la migration du schéma public (dépendance « swappable »). Le schéma public
# sert aux super-administrateurs de la plateforme.
SHARED_APPS = [
    "django_tenants",          # DOIT être en premier
    "tenants",                 # Notre app qui gère la liste des écoles
    "django.contrib.contenttypes",
    "django.contrib.auth",
    "comptes",                 # Modèle Utilisateur (présent aussi côté tenant)
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.admin",
    "django.contrib.staticfiles",
    "rest_framework",
    "corsheaders",
]

# TENANT_APPS : recréées dans le schéma de CHAQUE école (données isolées).
# Chaque école a donc sa propre table d'utilisateurs : isolation complète.
TENANT_APPS = [
    "django.contrib.contenttypes",
    "django.contrib.auth",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.admin",
    # Nos modules métier
    "comptes",      # Utilisateurs et rôles propres à chaque école
    "eleves",       # Élèves, classes, inscriptions
    "personnel",    # Enseignants et personnel administratif
    "notes",        # Matières, évaluations, notes, bulletins
    "presences",    # Présences et absences
    "paiements",    # Frais de scolarité et paiements
]

# INSTALLED_APPS = union des deux, sans doublons (ordre préservé).
INSTALLED_APPS = list(SHARED_APPS) + [a for a in TENANT_APPS if a not in SHARED_APPS]

# Modèles tenant
TENANT_MODEL = "tenants.Ecole"
TENANT_DOMAIN_MODEL = "tenants.Domain"

# Utilisateur personnalisé (vit dans le schéma de chaque école)
AUTH_USER_MODEL = "comptes.Utilisateur"


# ---------------------------------------------------------------------------
# Middleware
# ---------------------------------------------------------------------------
MIDDLEWARE = [
    "django_tenants.middleware.main.TenantMainMiddleware",  # DOIT être en premier
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

# URLs : django-tenants choisit automatiquement selon le schéma courant.
ROOT_URLCONF = "config.urls"                 # Utilisé dans le schéma d'une école
PUBLIC_SCHEMA_URLCONF = "config.urls_public" # Utilisé dans le schéma public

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

WSGI_APPLICATION = "config.wsgi.application"


# ---------------------------------------------------------------------------
# Base de données : moteur PostgreSQL spécifique à django-tenants
# ---------------------------------------------------------------------------
DATABASES = {
    "default": {
        "ENGINE": "django_tenants.postgresql_backend",
        "NAME": os.getenv("DB_NAME", "gestion_ecole"),
        "USER": os.getenv("DB_USER", "postgres"),
        "PASSWORD": os.getenv("DB_PASSWORD", ""),
        "HOST": os.getenv("DB_HOST", "localhost"),
        "PORT": os.getenv("DB_PORT", "5432"),
    }
}

DATABASE_ROUTERS = ("django_tenants.routers.TenantSyncRouter",)


# ---------------------------------------------------------------------------
# Authentification / validation des mots de passe
# ---------------------------------------------------------------------------
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]


# ---------------------------------------------------------------------------
# API REST + JWT
# ---------------------------------------------------------------------------
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": (
        "rest_framework_simplejwt.authentication.JWTAuthentication",
    ),
    "DEFAULT_PERMISSION_CLASSES": (
        "rest_framework.permissions.IsAuthenticated",
    ),
    "DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.PageNumberPagination",
    "PAGE_SIZE": 25,
}

SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(hours=8),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=7),
}


# ---------------------------------------------------------------------------
# CORS (autorise le frontend React)
# ---------------------------------------------------------------------------
CORS_ALLOWED_ORIGINS = [
    o.strip() for o in os.getenv(
        "CORS_ALLOWED_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
    ).split(",")
]
# Autorise aussi les sous-domaines locaux (ecole1.localhost, etc.)
CORS_ALLOWED_ORIGIN_REGEXES = [r"^http://[\w-]+\.localhost:5173$"]


# ---------------------------------------------------------------------------
# Internationalisation — adapté à la Guinée
# ---------------------------------------------------------------------------
LANGUAGE_CODE = "fr-fr"
TIME_ZONE = "Africa/Conakry"
USE_I18N = True
USE_TZ = True

# Devise : Franc guinéen
DEVISE = "GNF"
DEVISE_SYMBOLE = "FG"


# ---------------------------------------------------------------------------
# Fichiers statiques et médias
# ---------------------------------------------------------------------------
STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"

# django-tenants stocke les médias par école
MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"
DEFAULT_FILE_STORAGE = "django_tenants.files.storages.TenantFileSystemStorage"
MULTITENANT_RELATIVE_MEDIA_ROOT = "%s"  # un sous-dossier média par école

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"


# ===========================================================================
# Configuration de PRODUCTION
# Tout ici est activé UNIQUEMENT par des variables d'environnement, donc le
# développement local (sans ces variables) n'est pas affecté.
# ===========================================================================

# Sert le frontend React compilé (un seul service en ligne sur Railway)
SERVE_FRONTEND = os.getenv("SERVE_FRONTEND") == "1"
FRONTEND_DIST = BASE_DIR / "frontend_dist"

# Domaine public de l'hébergeur (Render, Railway…), détecté automatiquement.
PUBLIC_HOST = (
    os.getenv("APP_HOST")
    or os.getenv("RENDER_EXTERNAL_HOSTNAME")
    or os.getenv("RAILWAY_PUBLIC_DOMAIN")
    or ""
).strip()
if PUBLIC_HOST:
    ALLOWED_HOSTS += [PUBLIC_HOST, ".onrender.com", ".railway.app", ".up.railway.app"]
    CSRF_TRUSTED_ORIGINS = [
        f"https://{PUBLIC_HOST}",
        "https://*.onrender.com",
        "https://*.railway.app",
    ]

# Base de données : si DATABASE_URL est présent (Railway), on l'utilise.
if os.getenv("DATABASE_URL"):
    try:
        import dj_database_url
        _db = dj_database_url.parse(os.getenv("DATABASE_URL"), conn_max_age=600)
        _db["ENGINE"] = "django_tenants.postgresql_backend"
        DATABASES = {"default": _db}
    except ImportError:
        pass

# WhiteNoise + service du frontend (uniquement en production)
if SERVE_FRONTEND:
    try:
        import whitenoise  # noqa: F401
        _pos = MIDDLEWARE.index("django.middleware.security.SecurityMiddleware") + 1
        MIDDLEWARE.insert(_pos, "whitenoise.middleware.WhiteNoiseMiddleware")
        STATICFILES_STORAGE = "whitenoise.storage.CompressedStaticFilesStorage"
        if FRONTEND_DIST.exists():
            WHITENOISE_ROOT = str(FRONTEND_DIST)   # sert index.html + /assets à la racine
            WHITENOISE_INDEX_FILE = True
    except ImportError:
        pass

# Stockage des images sur Cloudinary (si CLOUDINARY_URL est défini).
# Cloudinary ne nécessite pas de carte bancaire pour l'offre gratuite.
# La bibliothèque cloudinary lit automatiquement la variable CLOUDINARY_URL.
if os.getenv("CLOUDINARY_URL"):
    try:
        import cloudinary_storage  # noqa: F401
        DEFAULT_FILE_STORAGE = "config.storages_cloudinary.TenantCloudinaryStorage"
    except ImportError:
        pass

# Sécurité (quand DEBUG est désactivé)
if not DEBUG:
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
