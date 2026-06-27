from django.db import connection
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Utilisateur
from .permissions import role_permission
from .serializers import UtilisateurSerializer

# Gestion des comptes réservée à la DIRECTION (ensembles vides = aucun autre rôle).
DirectionSeule = role_permission(lecture=set(), ecriture=set())


class UtilisateurViewSet(viewsets.ModelViewSet):
    queryset = Utilisateur.objects.all().order_by("username")
    serializer_class = UtilisateurSerializer

    def get_permissions(self):
        # Tout utilisateur connecté peut lire son propre profil via /moi/
        if self.action == "moi":
            return [IsAuthenticated()]
        return [DirectionSeule()]

    @action(detail=False, methods=["get"])
    def moi(self, request):
        """Renvoie le profil de l'utilisateur connecté."""
        return Response(UtilisateurSerializer(request.user).data)


class EcoleCouranteView(APIView):
    """
    Informations de l'école courante (le tenant). GET pour tous les connectés ;
    modification (dont le logo) réservée à la direction.
    """
    permission_classes = [IsAuthenticated]

    def _donnees(self, ecole):
        return {
            "nom": ecole.nom,
            "sigle": ecole.sigle,
            "ville": ecole.ville,
            "commune": ecole.commune,
            "adresse": ecole.adresse,
            "telephone": ecole.telephone,
            "email": ecole.email,
            "logo": ecole.logo.url if ecole.logo else None,
        }

    def get(self, request):
        return Response(self._donnees(connection.tenant))

    def patch(self, request):
        user = request.user
        if not (user.is_superuser or user.role == Utilisateur.Role.DIRECTION):
            return Response({"detail": "Réservé à la direction."}, status=403)
        ecole = connection.tenant
        for champ in ("nom", "sigle", "ville", "commune", "adresse", "telephone", "email"):
            if champ in request.data and request.data.get(champ) != "":
                setattr(ecole, champ, request.data.get(champ))
        if request.FILES.get("logo"):
            ecole.logo = request.FILES["logo"]
        ecole.save()
        return Response(self._donnees(ecole))
