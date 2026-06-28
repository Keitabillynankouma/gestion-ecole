import re

from rest_framework import viewsets
from rest_framework.permissions import IsAdminUser, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from django_tenants.utils import schema_context, get_public_schema_name

from .models import Ecole, Domain
from .serializers import EcoleSerializer, DomainSerializer


class IsSuperUtilisateur(IsAuthenticated):
    """Réservé au super-administrateur de la plateforme."""

    def has_permission(self, request, view):
        return bool(super().has_permission(request, view) and request.user.is_superuser)


class GestionEcolesView(APIView):
    """Liste et création des établissements (écoles) — super-administrateur."""
    permission_classes = [IsSuperUtilisateur]

    def get(self, request):
        with schema_context(get_public_schema_name()):
            data = []
            for e in Ecole.objects.all().order_by("nom"):
                data.append({
                    "id": e.id, "nom": e.nom, "schema_name": e.schema_name,
                    "ville": e.ville, "active": e.active,
                    "domaines": list(e.domains.values_list("domain", flat=True)),
                })
        return Response(data)

    def post(self, request):
        d = request.data
        nom = (d.get("nom") or "").strip()
        schema = (d.get("schema") or "").strip().lower()
        domaine = (d.get("domaine") or "").strip().lower()
        ville = (d.get("ville") or "Conakry").strip()
        admin_user = (d.get("admin_username") or "directeur").strip()
        admin_pass = d.get("admin_password") or ""

        if not (nom and schema and domaine and admin_pass):
            return Response(
                {"detail": "Nom, identifiant, domaine et mot de passe sont requis."}, status=400)
        if not re.match(r"^[a-z][a-z0-9_]*$", schema):
            return Response(
                {"detail": "L'identifiant doit être en minuscules sans espace (ex. ecole2)."}, status=400)
        if schema in ("public", "demo"):
            return Response({"detail": "Cet identifiant est réservé."}, status=400)

        with schema_context(get_public_schema_name()):
            if Ecole.objects.filter(schema_name=schema).exists():
                return Response({"detail": "Cet identifiant d'école existe déjà."}, status=400)
            if Domain.objects.filter(domain=domaine).exists():
                return Response({"detail": "Ce domaine est déjà utilisé."}, status=400)
            ecole = Ecole(schema_name=schema, nom=nom, ville=ville)
            ecole.save()  # crée le schéma et applique les migrations
            Domain.objects.create(domain=domaine, tenant=ecole, is_primary=True)

        from comptes.models import Utilisateur
        with schema_context(schema):
            if not Utilisateur.objects.filter(username=admin_user).exists():
                Utilisateur.objects.create_superuser(
                    username=admin_user, password=admin_pass, role=Utilisateur.Role.DIRECTION)

        return Response(
            {"detail": f"École « {nom} » créée.", "domaine": domaine, "schema": schema}, status=201)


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
