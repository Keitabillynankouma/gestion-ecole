from rest_framework.routers import DefaultRouter

from .views import EcoleViewSet, DomainViewSet

router = DefaultRouter()
router.register("ecoles", EcoleViewSet, basename="ecole")
router.register("domaines", DomainViewSet, basename="domaine")

urlpatterns = router.urls
