"""
Configure l'école de démonstration lors d'un déploiement (Railway).

Crée l'école si besoin, associe le domaine public Railway (qui peut changer à
chaque déploiement) et garantit un compte administrateur. Idempotent.

Variables d'environnement utilisées :
  RAILWAY_PUBLIC_DOMAIN  (fournie automatiquement par Railway)
  DEMO_SCHEMA            (défaut : demo)
  DEMO_NOM              (défaut : École de démonstration)
  DEMO_ADMIN_USER        (défaut : admin)
  DEMO_ADMIN_PASSWORD    (défaut : Demo1234!)
"""
import os

from django.core.management.base import BaseCommand
from django_tenants.utils import schema_context

from tenants.models import Ecole, Domain


class Command(BaseCommand):
    help = "Configure l'école de démonstration avec le domaine public Railway."

    def handle(self, *args, **opts):
        domaine = (
            os.getenv("APP_HOST")
            or os.getenv("RENDER_EXTERNAL_HOSTNAME")
            or os.getenv("RAILWAY_PUBLIC_DOMAIN")
            or ""
        ).strip()
        if not domaine:
            self.stdout.write(self.style.WARNING(
                "Domaine public absent (APP_HOST / RENDER_EXTERNAL_HOSTNAME) — "
                "école démo non configurée."))
            return

        schema = os.getenv("DEMO_SCHEMA", "demo")
        nom = os.getenv("DEMO_NOM", "École de démonstration")
        admin_user = os.getenv("DEMO_ADMIN_USER", "admin")
        admin_pass = os.getenv("DEMO_ADMIN_PASSWORD", "Demo1234!")

        ecole = Ecole.objects.filter(schema_name=schema).first()
        if not ecole:
            ecole = Ecole(schema_name=schema, nom=nom, ville="Conakry")
            ecole.save()  # crée le schéma et applique les migrations
            self.stdout.write(self.style.SUCCESS(f"École démo créée (schéma « {schema} »)."))

        # Associe le domaine Railway (peut changer d'un déploiement à l'autre)
        Domain.objects.update_or_create(
            domain=domaine, defaults={"tenant": ecole, "is_primary": True})
        ecole.domains.exclude(domain=domaine).update(is_primary=False)
        self.stdout.write(self.style.SUCCESS(f"Domaine « {domaine} » associé à l'école démo."))

        # Compte administrateur dans le schéma de l'école
        from comptes.models import Utilisateur
        with schema_context(schema):
            u = Utilisateur.objects.filter(username=admin_user).first()
            if not u:
                u = Utilisateur(username=admin_user, role=Utilisateur.Role.DIRECTION)
            u.set_password(admin_pass)
            u.is_staff = True
            u.is_superuser = True
            u.is_active = True
            u.save()
        self.stdout.write(self.style.SUCCESS(
            f"Administrateur « {admin_user} » prêt. Connexion sur https://{domaine}/"))
