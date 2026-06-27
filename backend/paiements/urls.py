from django.urls import path
from rest_framework.routers import DefaultRouter

from .views import (
    FraisScolariteViewSet, PaiementViewSet, PaiementSalaireViewSet,
    SituationFinanciereView, RecuPDFView, RecuSalairePDFView, RecapSalairesPDFView,
)

router = DefaultRouter()
router.register("frais", FraisScolariteViewSet, basename="frais")
router.register("paiements", PaiementViewSet, basename="paiement")
router.register("salaires", PaiementSalaireViewSet, basename="salaire")

urlpatterns = [
    path("situation/", SituationFinanciereView.as_view(), name="situation-financiere"),
    path("recu/pdf/", RecuPDFView.as_view(), name="recu-pdf"),
    path("salaire/recu/pdf/", RecuSalairePDFView.as_view(), name="recu-salaire-pdf"),
    path("salaires/recap/pdf/", RecapSalairesPDFView.as_view(), name="recap-salaires-pdf"),
] + router.urls
