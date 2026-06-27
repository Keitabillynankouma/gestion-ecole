from rest_framework import serializers

from .models import FraisScolarite, Paiement, PaiementSalaire


class FraisScolariteSerializer(serializers.ModelSerializer):
    niveau_nom = serializers.CharField(source="niveau.nom", read_only=True)

    class Meta:
        model = FraisScolarite
        fields = ["id", "libelle", "niveau", "niveau_nom", "annee", "montant"]


class PaiementSerializer(serializers.ModelSerializer):
    eleve_nom = serializers.CharField(source="eleve.nom_complet", read_only=True)
    mode_libelle = serializers.CharField(source="get_mode_display", read_only=True)

    class Meta:
        model = Paiement
        fields = [
            "id", "eleve", "eleve_nom", "frais", "montant", "mode",
            "mode_libelle", "reference", "date_paiement", "recu_par",
        ]


class PaiementSalaireSerializer(serializers.ModelSerializer):
    beneficiaire = serializers.CharField(source="nom_beneficiaire", read_only=True)
    mode_libelle = serializers.CharField(source="get_mode_display", read_only=True)

    class Meta:
        model = PaiementSalaire
        fields = [
            "id", "enseignant", "administratif", "beneficiaire", "montant",
            "periode", "mode", "mode_libelle", "reference", "date_paiement", "recu_par",
        ]

    def validate(self, data):
        enseignant = data.get("enseignant") or getattr(self.instance, "enseignant", None)
        administratif = data.get("administratif") or getattr(self.instance, "administratif", None)
        if not enseignant and not administratif:
            raise serializers.ValidationError(
                "Choisissez un enseignant OU un membre du personnel administratif.")
        return data
