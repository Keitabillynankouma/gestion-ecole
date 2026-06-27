from rest_framework import viewsets
from rest_framework.views import APIView
from rest_framework.response import Response

from comptes.permissions import role_permission, SECRETARIAT, ENSEIGNANT
from .models import Presence
from .serializers import PresenceSerializer

EcriturePresence = role_permission(lecture=None, ecriture={SECRETARIAT, ENSEIGNANT})


class PresenceViewSet(viewsets.ModelViewSet):
    queryset = Presence.objects.select_related("eleve", "classe").all()
    serializer_class = PresenceSerializer
    permission_classes = [EcriturePresence]

    def get_queryset(self):
        qs = super().get_queryset()
        classe = self.request.query_params.get("classe")
        date = self.request.query_params.get("date")
        eleve = self.request.query_params.get("eleve")
        if classe:
            qs = qs.filter(classe_id=classe)
        if date:
            qs = qs.filter(date=date)
        if eleve:
            qs = qs.filter(eleve_id=eleve)
        return qs


class PresencesBulkView(APIView):
    """
    Saisie en masse des présences d'une classe pour une date.
    Corps : { "classe": id, "date": "AAAA-MM-JJ",
              "presences": [ {"eleve": id, "statut": "PRESENT", "justifie": false, "motif": ""}, ... ] }
    """
    permission_classes = [EcriturePresence]

    def post(self, request):
        classe_id = request.data.get("classe")
        date = request.data.get("date")
        presences = request.data.get("presences", [])
        if not (classe_id and date):
            return Response({"detail": "Champs « classe » et « date » requis."}, status=400)

        enregistrees = 0
        for item in presences:
            eleve_id = item.get("eleve")
            if eleve_id is None:
                continue
            Presence.objects.update_or_create(
                eleve_id=eleve_id, date=date,
                defaults={
                    "classe_id": classe_id,
                    "statut": item.get("statut", "PRESENT"),
                    "justifie": item.get("justifie", False),
                    "motif": item.get("motif", ""),
                },
            )
            enregistrees += 1
        return Response({"enregistrees": enregistrees})
