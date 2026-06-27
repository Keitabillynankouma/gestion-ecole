"""
Crée ou réinitialise un compte administrateur (superuser) dans le schéma d'une
école donnée. Le mot de passe est lu depuis la variable d'environnement
ADMIN_PASSWORD (pour éviter tout problème de caractères spéciaux en ligne de
commande).

Exemple :
    set ADMIN_PASSWORD=MonMotDePasse
    python manage.py definir_admin --schema ecole1 --username admin
"""
import os

from django.core.management.base import BaseCommand, CommandError
from django_tenants.utils import schema_context

from comptes.models import Utilisateur


class Command(BaseCommand):
    help = "Crée ou réinitialise un superuser dans le schéma d'une école."

    def add_arguments(self, parser):
        parser.add_argument("--schema", required=True, help="Nom du schéma (ex. ecole1)")
        parser.add_argument("--username", required=True, help="Identifiant de connexion")
        parser.add_argument("--password", default=None, help="Mot de passe (sinon variable ADMIN_PASSWORD)")

    def handle(self, *args, **opts):
        password = opts["password"] or os.environ.get("ADMIN_PASSWORD")
        if not password:
            raise CommandError("Aucun mot de passe fourni (--password ou variable ADMIN_PASSWORD).")

        with schema_context(opts["schema"]):
            utilisateur, cree = Utilisateur.objects.get_or_create(username=opts["username"])
            utilisateur.set_password(password)
            utilisateur.is_staff = True
            utilisateur.is_superuser = True
            utilisateur.is_active = True
            utilisateur.role = Utilisateur.Role.DIRECTION
            utilisateur.save()

        action = "créé" if cree else "mis à jour"
        self.stdout.write(self.style.SUCCESS(
            f"Compte « {opts['username']} » {action} dans l'école « {opts['schema']} »."
        ))
