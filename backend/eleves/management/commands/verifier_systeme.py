"""
Vérification de bout en bout de la logique métier, SANS laisser de données :
toutes les écritures sont annulées (rollback) à la fin.

Teste : modèles, Classe.save (nom auto = niveau), inscription, calcul de
bulletin, paiements, et génération PDF (reportlab + qrcode + carte scolaire).

    python manage.py verifier_systeme --schema ecole1
"""
from datetime import date
from io import BytesIO

from django.core.management.base import BaseCommand
from django.db import transaction
from django_tenants.utils import schema_context


class Command(BaseCommand):
    help = "Vérifie le système (modèles, calculs, PDF) sans laisser de données."

    def add_arguments(self, parser):
        parser.add_argument("--schema", default="ecole1")

    def handle(self, *args, **opts):
        erreurs = []

        # 1) Bibliothèques PDF / QR
        try:
            import qrcode  # noqa
            from reportlab.pdfgen import canvas
            buf = BytesIO()
            c = canvas.Canvas(buf)
            c.drawString(10, 10, "test")
            c.showPage()
            c.save()
            qrcode.make("TEST-123")
            self.stdout.write(self.style.SUCCESS("[OK] Bibliotheques reportlab + qrcode operationnelles"))
        except Exception as e:  # noqa
            erreurs.append(f"PDF/QR : {e}")

        # 2) Logique métier dans le schéma de l'école (annulée à la fin)
        try:
            with schema_context(opts["schema"]):
                try:
                    with transaction.atomic():
                        from eleves.models import (
                            AnneeScolaire, Niveau, Classe, Eleve, Inscription,
                        )
                        from eleves.views import _dessiner_carte
                        from notes.models import Matiere, Trimestre, Evaluation, Note
                        from notes.views import calculer_bulletin
                        from paiements.models import FraisScolarite, Paiement
                        from reportlab.lib.pagesizes import A4
                        from reportlab.pdfgen import canvas as canvas2

                        annee = AnneeScolaire.objects.create(
                            libelle="TEST-9999", date_debut=date(2099, 9, 1), date_fin=date(2100, 6, 30))
                        niveau = Niveau.objects.create(nom="TestNiv", cycle="COLLEGE", ordre=99)

                        # Classe sans nom -> doit prendre le nom du niveau
                        classe = Classe.objects.create(niveau=niveau, annee=annee)
                        assert classe.nom == "TestNiv", "Classe.save n'a pas repris le nom du niveau"

                        eleve = Eleve.objects.create(
                            matricule="TEST-MAT-9999", nom="Test", prenom="Eleve",
                            sexe="M", date_naissance=date(2010, 1, 1))
                        Inscription.objects.create(eleve=eleve, classe=classe, annee=annee)

                        matiere = Matiere.objects.create(nom="TestMat", coefficient=2)
                        trim = Trimestre.objects.create(annee=annee, numero=1)
                        ev = Evaluation.objects.create(
                            classe=classe, matiere=matiere, trimestre=trim, type="DEVOIR", bareme=20)
                        Note.objects.create(evaluation=ev, eleve=eleve, valeur=15)

                        lignes, moy = calculer_bulletin(eleve, trim.id)
                        assert moy == 15.0, f"Moyenne attendue 15, obtenu {moy}"
                        assert len(lignes) == 1, "Bulletin : nombre de lignes inattendu"

                        frais = FraisScolarite.objects.create(
                            libelle="TestFrais", niveau=niveau, annee=annee, montant=500000)
                        Paiement.objects.create(
                            eleve=eleve, frais=frais, montant=200000, mode="ORANGE_MONEY")
                        assert float(Paiement.total_paye(eleve.id)) == 200000.0, "Total paye incorrect"

                        # Génération d'une carte (teste QR + dessin)
                        b = BytesIO()
                        cc = canvas2.Canvas(b, pagesize=A4)
                        _dessiner_carte(cc, 50, 50, 242, 153, None, eleve, classe.nom, annee.libelle)
                        cc.showPage()
                        cc.save()
                        assert b.getbuffer().nbytes > 0, "Carte PDF vide"

                        transaction.set_rollback(True)  # on annule tout
                    self.stdout.write(self.style.SUCCESS(
                        "[OK] Modeles, inscription, bulletin (moy=15), paiements (200000 GNF), carte PDF"))
                except Exception as e:  # noqa
                    erreurs.append(f"Logique metier : {e}")
        except Exception as e:  # noqa
            erreurs.append(f"Acces schema '{opts['schema']}' : {e}")

        # Bilan
        if erreurs:
            self.stdout.write(self.style.ERROR("\n=== ECHECS ==="))
            for er in erreurs:
                self.stdout.write(self.style.ERROR(f" - {er}"))
            self.stdout.write(self.style.ERROR("VERIFICATION : ECHEC"))
        else:
            self.stdout.write(self.style.SUCCESS("\nVERIFICATION : TOUT EST OK"))
