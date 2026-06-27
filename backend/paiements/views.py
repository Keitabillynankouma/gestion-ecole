from io import BytesIO

from django.db import connection
from django.db.models import Sum
from django.http import HttpResponse, Http404
from rest_framework import viewsets
from rest_framework.views import APIView
from rest_framework.response import Response

from comptes.permissions import role_permission, COMPTABLE
from eleves.models import Eleve
from .models import FraisScolarite, Paiement, PaiementSalaire
from .serializers import (
    FraisScolariteSerializer, PaiementSerializer, PaiementSalaireSerializer,
)

# Tout (lecture ET écriture) réservé au comptable et à la direction.
EcritureComptable = role_permission(lecture={COMPTABLE}, ecriture={COMPTABLE})


class FraisScolariteViewSet(viewsets.ModelViewSet):
    queryset = FraisScolarite.objects.select_related("niveau", "annee").all()
    serializer_class = FraisScolariteSerializer
    permission_classes = [EcritureComptable]


class PaiementViewSet(viewsets.ModelViewSet):
    queryset = Paiement.objects.select_related("eleve", "frais").all()
    serializer_class = PaiementSerializer
    permission_classes = [EcritureComptable]

    def get_queryset(self):
        qs = super().get_queryset()
        eleve = self.request.query_params.get("eleve")
        if eleve:
            qs = qs.filter(eleve_id=eleve)
        return qs


class PaiementSalaireViewSet(viewsets.ModelViewSet):
    queryset = PaiementSalaire.objects.select_related("enseignant", "administratif").all()
    serializer_class = PaiementSalaireSerializer
    permission_classes = [EcritureComptable]


class SituationFinanciereView(APIView):
    """Situation financière d'un élève : total payé. Paramètre : ?eleve=<id>"""
    permission_classes = [EcritureComptable]

    def get(self, request):
        eleve_id = request.query_params.get("eleve")
        if not eleve_id:
            return Response({"detail": "Paramètre « eleve » requis."}, status=400)
        eleve = Eleve.objects.get(pk=eleve_id)
        total_paye = Paiement.total_paye(eleve_id)
        return Response({
            "eleve": eleve.nom_complet,
            "matricule": eleve.matricule,
            "total_paye": float(total_paye),
            "devise": "GNF",
        })


class RecuPDFView(APIView):
    """Reçu de paiement en PDF. Paramètre : ?paiement=<id>"""
    permission_classes = [EcritureComptable]

    def get(self, request):
        paiement_id = request.query_params.get("paiement")
        if not paiement_id:
            return Response({"detail": "Paramètre « paiement » requis."}, status=400)
        try:
            paiement = Paiement.objects.select_related("eleve", "frais").get(pk=paiement_id)
        except Paiement.DoesNotExist:
            raise Http404("Paiement introuvable")

        from reportlab.lib.pagesizes import A5
        from reportlab.lib.units import cm
        from reportlab.pdfgen import canvas

        buffer = BytesIO()
        largeur, hauteur = A5
        c = canvas.Canvas(buffer, pagesize=A5)

        y = hauteur - 2 * cm
        c.setFont("Helvetica-Bold", 16)
        c.drawString(2 * cm, y, "REÇU DE PAIEMENT")
        c.setFont("Helvetica", 9)
        c.drawString(2 * cm, y - 0.6 * cm, f"Reçu N° {paiement.id:06d}")

        y -= 2 * cm
        c.setFont("Helvetica", 11)
        lignes = [
            ("Élève", paiement.eleve.nom_complet),
            ("Matricule", paiement.eleve.matricule),
            ("Montant", f"{paiement.montant:,.0f} GNF".replace(",", " ")),
            ("Mode", paiement.get_mode_display()),
            ("Référence", paiement.reference or "—"),
            ("Frais concerné", paiement.frais.libelle if paiement.frais else "—"),
            ("Date", paiement.date_paiement.strftime("%d/%m/%Y")),
            ("Reçu par", paiement.recu_par or "—"),
        ]
        for label, valeur in lignes:
            c.setFont("Helvetica-Bold", 11)
            c.drawString(2 * cm, y, f"{label} :")
            c.setFont("Helvetica", 11)
            c.drawString(6.5 * cm, y, str(valeur))
            y -= 0.8 * cm

        y -= 1 * cm
        c.setFont("Helvetica-Oblique", 9)
        c.drawString(2 * cm, y, "Document généré automatiquement — Gestion École.")
        c.showPage()
        c.save()
        buffer.seek(0)

        reponse = HttpResponse(buffer, content_type="application/pdf")
        reponse["Content-Disposition"] = f'inline; filename="recu_{paiement.id}.pdf"'
        return reponse


def _format_gnf(montant):
    return f"{montant:,.0f}".replace(",", " ")


class RecuSalairePDFView(APIView):
    """Fiche de paie / reçu de salaire en PDF. Paramètre : ?salaire=<id>"""
    permission_classes = [EcritureComptable]

    def get(self, request):
        salaire_id = request.query_params.get("salaire")
        if not salaire_id:
            return Response({"detail": "Paramètre « salaire » requis."}, status=400)
        try:
            sal = PaiementSalaire.objects.select_related("enseignant", "administratif").get(pk=salaire_id)
        except PaiementSalaire.DoesNotExist:
            raise Http404("Paiement introuvable")

        from reportlab.lib.pagesizes import A5
        from reportlab.lib.units import cm
        from reportlab.pdfgen import canvas

        ecole = getattr(connection, "tenant", None)
        buffer = BytesIO()
        largeur, hauteur = A5
        c = canvas.Canvas(buffer, pagesize=A5)

        y = hauteur - 2 * cm
        if ecole:
            c.setFont("Helvetica-Bold", 11)
            c.drawString(2 * cm, y, str(ecole.nom)[:40])
            y -= 0.6 * cm
        c.setFont("Helvetica-Bold", 16)
        c.drawString(2 * cm, y, "FICHE DE PAIE")
        c.setFont("Helvetica", 9)
        c.drawString(2 * cm, y - 0.6 * cm, f"N° {sal.id:06d}")

        y -= 2 * cm
        lignes = [
            ("Bénéficiaire", sal.nom_beneficiaire),
            ("Période", sal.periode),
            ("Montant", f"{_format_gnf(sal.montant)} GNF"),
            ("Mode", sal.get_mode_display()),
            ("Référence", sal.reference or "—"),
            ("Date", sal.date_paiement.strftime("%d/%m/%Y")),
            ("Payé par", sal.recu_par or "—"),
        ]
        for label, valeur in lignes:
            c.setFont("Helvetica-Bold", 11)
            c.drawString(2 * cm, y, f"{label} :")
            c.setFont("Helvetica", 11)
            c.drawString(6.5 * cm, y, str(valeur))
            y -= 0.8 * cm

        y -= 1 * cm
        c.setFont("Helvetica", 10)
        c.drawString(2 * cm, y, "Signature : ____________________")
        c.setFont("Helvetica-Oblique", 8)
        c.drawString(2 * cm, 1.3 * cm, "Document généré automatiquement — Gestion École.")
        c.showPage()
        c.save()
        buffer.seek(0)

        reponse = HttpResponse(buffer, content_type="application/pdf")
        reponse["Content-Disposition"] = f'inline; filename="fiche_paie_{sal.id}.pdf"'
        return reponse


class RecapSalairesPDFView(APIView):
    """Récapitulatif des salaires d'une période en PDF. Paramètre : ?periode=<texte>"""
    permission_classes = [EcritureComptable]

    def get(self, request):
        periode = request.query_params.get("periode")
        if not periode:
            return Response({"detail": "Paramètre « periode » requis."}, status=400)
        salaires = (
            PaiementSalaire.objects.select_related("enseignant", "administratif")
            .filter(periode=periode)
        )

        from reportlab.lib.pagesizes import A4
        from reportlab.lib.units import cm
        from reportlab.pdfgen import canvas

        ecole = getattr(connection, "tenant", None)
        buffer = BytesIO()
        largeur, hauteur = A4
        c = canvas.Canvas(buffer, pagesize=A4)

        y = hauteur - 2 * cm
        if ecole:
            c.setFont("Helvetica-Bold", 12)
            c.drawCentredString(largeur / 2, y, str(ecole.nom)[:50])
            y -= 0.7 * cm
        c.setFont("Helvetica-Bold", 16)
        c.drawCentredString(largeur / 2, y, "RÉCAPITULATIF DES SALAIRES")
        y -= 0.7 * cm
        c.setFont("Helvetica", 12)
        c.drawCentredString(largeur / 2, y, f"Période : {periode}")

        y -= 1.4 * cm
        c.setFont("Helvetica-Bold", 10)
        c.drawString(2 * cm, y, "Bénéficiaire")
        c.drawString(11 * cm, y, "Mode")
        c.drawRightString(18.5 * cm, y, "Montant (GNF)")
        y -= 0.2 * cm
        c.line(2 * cm, y, 18.5 * cm, y)
        y -= 0.5 * cm

        c.setFont("Helvetica", 10)
        if not salaires:
            c.drawString(2 * cm, y, "Aucun salaire pour cette période.")
            y -= 0.55 * cm
        for s in salaires:
            c.drawString(2 * cm, y, str(s.nom_beneficiaire)[:48])
            c.drawString(11 * cm, y, s.get_mode_display())
            c.drawRightString(18.5 * cm, y, _format_gnf(s.montant))
            y -= 0.55 * cm
            if y < 3 * cm:
                c.showPage()
                y = hauteur - 2 * cm

        total = salaires.aggregate(t=Sum("montant"))["t"] or 0
        y -= 0.3 * cm
        c.line(2 * cm, y, 18.5 * cm, y)
        y -= 0.8 * cm
        c.setFont("Helvetica-Bold", 13)
        c.drawString(2 * cm, y, f"Nombre : {salaires.count()}")
        c.drawRightString(18.5 * cm, y, f"TOTAL : {_format_gnf(total)} GNF")

        c.setFont("Helvetica-Oblique", 9)
        c.drawString(2 * cm, 1.5 * cm, "Document généré automatiquement — Gestion École.")
        c.showPage()
        c.save()
        buffer.seek(0)

        reponse = HttpResponse(buffer, content_type="application/pdf")
        reponse["Content-Disposition"] = f'inline; filename="recap_salaires.pdf"'
        return reponse
