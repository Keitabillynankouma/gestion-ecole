from rest_framework.routers import DefaultRouter

from .views import EnseignantViewSet, PersonnelAdministratifViewSet

router = DefaultRouter()
router.register("enseignants", EnseignantViewSet, basename="enseignant")
router.register("administratifs", PersonnelAdministratifViewSet, basename="administratif")

urlpatterns = router.urls
