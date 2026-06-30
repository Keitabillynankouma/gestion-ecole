from django.urls import path
from rest_framework.routers import DefaultRouter

from .views import (
    MatiereViewSet, TrimestreViewSet, EvaluationViewSet, NoteViewSet,
    NotesBulkView, BulletinView, BulletinPDFView, CoefficientsClasseView,
)

router = DefaultRouter()
router.register("matieres", MatiereViewSet, basename="matiere")
router.register("trimestres", TrimestreViewSet, basename="trimestre")
router.register("evaluations", EvaluationViewSet, basename="evaluation")
router.register("notes", NoteViewSet, basename="note")

urlpatterns = [
    path("coefficients/", CoefficientsClasseView.as_view(), name="coefficients-classe"),
    path("bulletin/", BulletinView.as_view(), name="bulletin"),
    path("bulletin/pdf/", BulletinPDFView.as_view(), name="bulletin-pdf"),
    path("notes/bulk/", NotesBulkView.as_view(), name="notes-bulk"),
] + router.urls
