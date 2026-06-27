from rest_framework import serializers

from .models import Utilisateur


class UtilisateurSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=False)

    class Meta:
        model = Utilisateur
        fields = [
            "id", "username", "first_name", "last_name", "email",
            "role", "telephone", "is_active", "is_staff", "is_superuser", "password",
        ]
        read_only_fields = ["is_staff", "is_superuser"]

    def create(self, validated_data):
        password = validated_data.pop("password", None)
        utilisateur = Utilisateur(**validated_data)
        if password:
            utilisateur.set_password(password)
        utilisateur.save()
        return utilisateur

    def update(self, instance, validated_data):
        password = validated_data.pop("password", None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        if password:
            instance.set_password(password)
        instance.save()
        return instance
