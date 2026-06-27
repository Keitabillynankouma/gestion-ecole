from rest_framework import serializers

from .models import Ecole, Domain


class EcoleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Ecole
        fields = [
            "id", "nom", "sigle", "ville", "commune", "adresse",
            "telephone", "email", "schema_name", "active", "date_creation",
        ]
        read_only_fields = ["id", "date_creation"]


class DomainSerializer(serializers.ModelSerializer):
    class Meta:
        model = Domain
        fields = ["id", "domain", "tenant", "is_primary"]
