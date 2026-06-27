from rest_framework import viewsets
from rest_framework.permissions import IsAdminUser

from .models import Ecole, Domain
from .serializers import EcoleSerializer, DomainSerializer


class EcoleViewSet(viewsets.ModelViewSet):
    """
    Gestion des écoles depuis le schéma public.
    Réservé aux super-administrateurs de la plateforme.
    """
    queryset = Ecole.objects.all().order_by("nom")
    serializer_class = EcoleSerializer
    permission_classes = [IsAdminUser]


class DomainViewSet(viewsets.ModelViewSet):
    queryset = Domain.objects.all()
    serializer_class = DomainSerializer
    permission_classes = [IsAdminUser]
