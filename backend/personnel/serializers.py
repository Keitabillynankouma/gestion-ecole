from rest_framework import serializers

from .models import Enseignant, PersonnelAdministratif


class EnseignantSerializer(serializers.ModelSerializer):
    nom_complet = serializers.CharField(read_only=True)

    class Meta:
        model = Enseignant
        fields = [
            "id", "matricule", "nom", "prenom", "nom_complet", "sexe",
            "telephone", "email", "specialite", "statut",
            "date_embauche", "utilisateur", "matieres",
        ]


class PersonnelAdministratifSerializer(serializers.ModelSerializer):
    class Meta:
        model = PersonnelAdministratif
        fields = "__all__"
