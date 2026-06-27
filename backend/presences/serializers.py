from rest_framework import serializers

from .models import Presence


class PresenceSerializer(serializers.ModelSerializer):
    eleve_nom = serializers.CharField(source="eleve.nom_complet", read_only=True)

    class Meta:
        model = Presence
        fields = ["id", "eleve", "eleve_nom", "classe", "date", "statut", "justifie", "motif"]
