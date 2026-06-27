from django.urls import path
from rest_framework.routers import DefaultRouter

from .views import (
    AnneeScolaireViewSet, NiveauViewSet, ClasseViewSet,
    EleveViewSet, InscriptionViewSet, CarteScolairePDFView,
    InscriptionRapideView,
)

router = DefaultRouter()
router.register("annees", AnneeScolaireViewSet, basename="annee")
router.register("niveaux", NiveauViewSet, basename="niveau")
router.register("classes", ClasseViewSet, basename="classe")
router.register("eleves", EleveViewSet, basename="eleve")
router.register("inscriptions", InscriptionViewSet, basename="inscription")

urlpatterns = [
    path("carte/pdf/", CarteScolairePDFView.as_view(), name="carte-pdf"),
    path("inscription-rapide/", InscriptionRapideView.as_view(), name="inscription-rapide"),
] + router.urls
