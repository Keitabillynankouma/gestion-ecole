from django.urls import path
from rest_framework.routers import DefaultRouter

from .views import PresenceViewSet, PresencesBulkView

router = DefaultRouter()
router.register("presences", PresenceViewSet, basename="presence")

urlpatterns = [
    path("presences/bulk/", PresencesBulkView.as_view(), name="presences-bulk"),
] + router.urls
