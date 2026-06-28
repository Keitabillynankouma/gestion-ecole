"""
URLs du schéma d'une ÉCOLE (tenant).

Toutes les routes métier (élèves, personnel, notes, etc.) vivent ici et sont
automatiquement isolées par école grâce au sous-domaine.
"""
from django.contrib import admin
from django.urls import path, include, re_path
from django.conf import settings
from django.conf.urls.static import static
from django.http import HttpResponse, HttpResponseNotFound
from django.views import View
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from tenants.views import GestionEcolesView


class SpaView(View):
    """Renvoie l'index.html du frontend React (routage côté client)."""

    def get(self, request, *args, **kwargs):
        index = settings.FRONTEND_DIST / "index.html"
        if index.exists():
            return HttpResponse(index.read_bytes(), content_type="text/html")
        return HttpResponseNotFound("Frontend non construit.")


urlpatterns = [
    path("admin/", admin.site.urls),

    # Authentification JWT
    path("api/auth/token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("api/auth/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),

    # Gestion des établissements (super-administrateur)
    path("api/super/ecoles/", GestionEcolesView.as_view(), name="super-ecoles"),

    # Modules métier
    path("api/comptes/", include("comptes.urls")),
    path("api/eleves/", include("eleves.urls")),
    path("api/personnel/", include("personnel.urls")),
    path("api/notes/", include("notes.urls")),
    path("api/presences/", include("presences.urls")),
    path("api/paiements/", include("paiements.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

# En production, Django sert aussi le frontend React (toutes les routes non-API).
if getattr(settings, "SERVE_FRONTEND", False):
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += [
        re_path(r"^(?!api/|admin/|media/|static/).*$", SpaView.as_view()),
    ]
