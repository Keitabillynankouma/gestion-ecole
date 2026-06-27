from django.urls import path
from rest_framework.routers import DefaultRouter

from .views import UtilisateurViewSet, EcoleCouranteView

router = DefaultRouter()
router.register("utilisateurs", UtilisateurViewSet, basename="utilisateur")

urlpatterns = [
    path("ecole/", EcoleCouranteView.as_view(), name="ecole-courante"),
] + router.urls
