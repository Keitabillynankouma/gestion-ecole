from rest_framework import serializers

from .models import Matiere, Trimestre, Evaluation, Note


class MatiereSerializer(serializers.ModelSerializer):
    class Meta:
        model = Matiere
        fields = "__all__"


class TrimestreSerializer(serializers.ModelSerializer):
    class Meta:
        model = Trimestre
        fields = "__all__"


class EvaluationSerializer(serializers.ModelSerializer):
    matiere_nom = serializers.CharField(source="matiere.nom", read_only=True)
    classe_nom = serializers.CharField(source="classe.nom", read_only=True)

    class Meta:
        model = Evaluation
        fields = [
            "id", "classe", "classe_nom", "matiere", "matiere_nom",
            "trimestre", "enseignant", "type", "titre", "bareme", "date",
        ]


class NoteSerializer(serializers.ModelSerializer):
    eleve_nom = serializers.CharField(source="eleve.nom_complet", read_only=True)
    valeur_sur_20 = serializers.FloatField(read_only=True)

    class Meta:
        model = Note
        fields = ["id", "evaluation", "eleve", "eleve_nom", "valeur", "valeur_sur_20", "observation"]
