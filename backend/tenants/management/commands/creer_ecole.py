"""
Commande pour créer une nouvelle école (tenant) avec son schéma et son
sous-domaine, puis un compte directeur initial.

Exemple :
    python manage.py creer_ecole \
        --nom "Groupe Scolaire Sankoré" --schema ecole1 \
        --domaine ecole1.localhost \
        --admin-username directeur --admin-password Passe1234
"""
from django.core.management.base import BaseCommand, CommandError
from django_tenants.utils import schema_context

from tenants.models import Ecole, Domain


class Command(BaseCommand):
    help = "Crée une nouvelle école (schéma + sous-domaine + compte directeur)."

    def add_arguments(self, parser):
        parser.add_argument("--nom", required=True, help="Nom de l'école")
        parser.add_argument("--schema", required=True, help="Nom du schéma (ex. ecole1)")
        parser.add_argument("--domaine", required=True, help="Sous-domaine (ex. ecole1.localhost)")
        parser.add_argument("--ville", default="Conakry")
        parser.add_argument("--admin-username", default="directeur")
        parser.add_argument("--admin-password", default="Passe1234")
        parser.add_argument("--admin-email", default="")

    def handle(self, *args, **opts):
        if Ecole.objects.filter(schema_name=opts["schema"]).exists():
            raise CommandError(f"Le schéma « {opts['schema']} » existe déjà.")

        ecole = Ecole(
            schema_name=opts["schema"],
            nom=opts["nom"],
            ville=opts["ville"],
        )
        ecole.save()  # crée automatiquement le schéma et recopie les tables
        self.stdout.write(self.style.SUCCESS(f"École « {ecole.nom} » créée (schéma {ecole.schema_name})."))

        domaine = Domain(domain=opts["domaine"], tenant=ecole, is_primary=True)
        domaine.save()
        self.stdout.write(self.style.SUCCESS(f"Sous-domaine « {domaine.domain} » associé."))

        # Crée le compte directeur DANS le schéma de l'école
        from comptes.models import Utilisateur
        with schema_context(ecole.schema_name):
            if not Utilisateur.objects.filter(username=opts["admin_username"]).exists():
                Utilisateur.objects.create_superuser(
                    username=opts["admin_username"],
                    password=opts["admin_password"],
                    email=opts["admin_email"],
                    role=Utilisateur.Role.DIRECTION,
                )
                self.stdout.write(self.style.SUCCESS(
                    f"Compte directeur « {opts['admin_username']} » créé."
                ))

        self.stdout.write(self.style.SUCCESS(
            f"\nTerminé ! Connectez-vous sur http://{opts['domaine']}:8000/"
        ))
