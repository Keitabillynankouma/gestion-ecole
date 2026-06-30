"""
Stockage des images sur Cloudinary, isolé par école.

Chaque fichier est rangé sous un dossier correspondant au schéma de l'école
courante (ex. `ecole1/eleves/photo.jpg`), pour éviter toute collision entre écoles.

Ce module n'est importé qu'en production quand CLOUDINARY_URL est défini
(voir settings.py), donc cloudinary n'est pas requis en local.
"""
from django.db import connection
from cloudinary_storage.storage import MediaCloudinaryStorage


class TenantCloudinaryStorage(MediaCloudinaryStorage):
    """Stockage Cloudinary préfixé par le schéma de l'école courante."""

    def get_available_name(self, name, max_length=None):
        schema = getattr(connection, "schema_name", None) or "public"
        prefixe = f"{schema}/"
        if not name.startswith(prefixe):
            name = prefixe + name
        return super().get_available_name(name, max_length)
