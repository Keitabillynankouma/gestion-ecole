from rest_framework import serializers

from .models import AnneeScolaire, Niveau, Classe, Eleve, Inscription


class AnneeScolaireSerializer(serializers.ModelSerializer):
    class Meta:
        model = AnneeScolaire
        fields = "__all__"


class NiveauSerializer(serializers.ModelSerializer):
    class Meta:
        model = Niveau
        fields = "__all__"


class ClasseSerializer(serializers.ModelSerializer):
    niveau_nom = serializers.CharField(source="niveau.nom", read_only=True)
    annee_libelle = serializers.CharField(source="annee.libelle", read_only=True)
    effectif_actuel = serializers.IntegerField(read_only=True)

    class Meta:
        model = Classe
        fields = [
            "id", "nom", "niveau", "niveau_nom", "annee", "annee_libelle",
            "effectif_max", "effectif_actuel", "professeur_principal",
        ]


class EleveSerializer(serializers.ModelSerializer):
    nom_complet = serializers.CharField(read_only=True)

    class Meta:
        model = Eleve
        fields = [
            "id", "matricule", "nom", "prenom", "nom_complet", "sexe",
            "date_naissance", "lieu_naissance", "photo", "nom_tuteur",
            "telephone_tuteur", "adresse", "date_enregistrement",
        ]


class InscriptionSerializer(serializers.ModelSerializer):
    eleve_nom = serializers.CharField(source="eleve.nom_complet", read_only=True)
    classe_nom = serializers.CharField(source="classe.nom", read_only=True)

    class Meta:
        model = Inscription
        fields = [
            "id", "eleve", "eleve_nom", "classe", "classe_nom",
            "annee", "date_inscription", "statut",
        ]
