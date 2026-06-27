from rest_framework import viewsets, filters

from comptes.permissions import role_permission, SECRETARIAT
from .models import Enseignant, PersonnelAdministratif
from .serializers import EnseignantSerializer, PersonnelAdministratifSerializer

EcritureSecretariat = role_permission(lecture=None, ecriture={SECRETARIAT})


class EnseignantViewSet(viewsets.ModelViewSet):
    queryset = Enseignant.objects.all()
    serializer_class = EnseignantSerializer
    permission_classes = [EcritureSecretariat]
    filter_backends = [filters.SearchFilter]
    search_fields = ["matricule", "nom", "prenom", "specialite"]


class PersonnelAdministratifViewSet(viewsets.ModelViewSet):
    queryset = PersonnelAdministratif.objects.all()
    serializer_class = PersonnelAdministratifSerializer
    permission_classes = [EcritureSecretariat]
    filter_backends = [filters.SearchFilter]
    search_fields = ["matricule", "nom", "prenom", "fonction"]
