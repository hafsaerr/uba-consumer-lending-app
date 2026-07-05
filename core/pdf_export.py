"""
Génération du PDF de synthèse du dossier de crédit, avec la charte rouge/blanc UBA.
"""

from __future__ import annotations

import io

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle,
)

from core.checklist import get_checklist_pieces, resume_checklist

ROUGE_UBA_HEX = "#E2231A"
GRIS_TEXTE_HEX = "#231F20"
GRIS_FOND_HEX = "#F5F5F5"
VERT_VALIDATION_HEX = "#2E7D32"
ORANGE_ALERTE_HEX = "#ED6C02"

ROUGE_UBA = colors.HexColor(ROUGE_UBA_HEX)
GRIS_TEXTE = colors.HexColor(GRIS_TEXTE_HEX)
GRIS_FOND = colors.HexColor(GRIS_FOND_HEX)
VERT_VALIDATION = colors.HexColor(VERT_VALIDATION_HEX)
ORANGE_ALERTE = colors.HexColor(ORANGE_ALERTE_HEX)
BLANC = colors.white


def _style_bloc_titre(styles):
    return ParagraphStyle(
        "BlocTitre", parent=styles["Heading2"], textColor=ROUGE_UBA, spaceBefore=14, spaceAfter=6,
    )


def _table_info(paires: list[tuple[str, str]]) -> Table:
    data = [[Paragraph(f"<b>{label}</b>", getSampleStyleSheet()["BodyText"]), str(valeur)] for label, valeur in paires]
    table = Table(data, colWidths=[6 * cm, 9 * cm])
    table.setStyle(TableStyle([
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("LINEBELOW", (0, 0), (-1, -1), 0.4, colors.HexColor("#E0E0E0")),
        ("TEXTCOLOR", (0, 0), (-1, -1), GRIS_TEXTE),
    ]))
    return table


def generer_pdf_dossier(dossier: dict) -> bytes:
    """Construit le PDF de synthèse pour un dossier et retourne son contenu binaire.

    `dossier` doit contenir les clés du modèle de données (voir core/db.py) :
    tableau_amortissement doit être une liste de dicts (déjà désérialisée du JSON).
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=A4,
        topMargin=1.2 * cm, bottomMargin=1.2 * cm, leftMargin=1.5 * cm, rightMargin=1.5 * cm,
    )
    styles = getSampleStyleSheet()
    style_titre_bloc = _style_bloc_titre(styles)
    elements = []

    # --- Bandeau d'en-tête rouge UBA ---
    entete = Table(
        [[Paragraph(
            f"<font color='white'><b>UBA RDC — Consumer Lending</b><br/>"
            f"Dossier de crédit N° {dossier.get('dossier_id', '')}</font>",
            styles["BodyText"],
        )]],
        colWidths=[17 * cm],
    )
    entete.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), ROUGE_UBA),
        ("TOPPADDING", (0, 0), (-1, -1), 12),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 12),
        ("LEFTPADDING", (0, 0), (-1, -1), 14),
    ]))
    elements.append(entete)
    elements.append(Spacer(1, 0.6 * cm))

    # --- Informations employé ---
    elements.append(Paragraph("Informations employé", style_titre_bloc))
    elements.append(_table_info([
        ("Nom", dossier.get("nom_employe", "")),
        ("Matricule", dossier.get("matricule_employe", "")),
        ("Grade", dossier.get("grade", "")),
        ("Filière", dossier.get("filiere", "")),
        ("Ancienneté", dossier.get("anciennete", "")),
        ("Salaire net mensuel", f"{dossier.get('salaire_net', 0):,.2f} USD"),
        ("Salaire brut mensuel", f"{dossier.get('salaire_brut', 0):,.2f} USD"),
        ("Salaire annuel de base", f"{dossier.get('salaire_annuel_base', 0):,.2f} USD"),
    ]))

    # --- Informations crédit ---
    elements.append(Paragraph("Crédit demandé", style_titre_bloc))
    elements.append(_table_info([
        ("Type de crédit", dossier.get("type_credit", "")),
        ("Montant demandé", f"{dossier.get('montant_demande', 0):,.2f} USD"),
        ("Durée", f"{dossier.get('duree_mois', 0)} mois"),
        ("Taux annuel nominal", f"{dossier.get('taux_annuel', 0) * 100:.2f} %"),
        ("TEG annuel", f"{dossier.get('teg_calcule', 0) * 100:.2f} %" if dossier.get("teg_calcule") is not None else "-"),
        ("Prime d'assurance", f"{dossier.get('prime_assurance', 0):,.2f} USD" if dossier.get("prime_assurance") is not None else "-"),
        ("DSR calculé", f"{dossier.get('dsr_calcule', 0) * 100:.2f} %" if dossier.get("dsr_calcule") is not None else "-"),
        ("Frais de dossier", "NIL"),
        ("Statut du dossier", dossier.get("statut_dossier", "")),
    ]))

    # --- Checklist documentaire ---
    elements.append(Paragraph("Vérification documentaire", style_titre_bloc))
    type_credit = dossier.get("type_credit")
    statut_checklist = dossier.get("statut_checklist") or {}
    if type_credit:
        pieces = get_checklist_pieces(type_credit)
        resume = resume_checklist(type_credit, statut_checklist)
        data_checklist = [["Pièce", "Statut"]]
        for code, label in pieces:
            data_checklist.append([label, "Fournie" if statut_checklist.get(code) else "Manquante"])
        table_checklist = Table(data_checklist, colWidths=[11 * cm, 4 * cm])
        table_checklist.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), GRIS_FOND),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#E0E0E0")),
            ("TEXTCOLOR", (0, 0), (-1, -1), GRIS_TEXTE),
        ]))
        elements.append(table_checklist)
        elements.append(Spacer(1, 0.2 * cm))
        badge_couleur_hex = VERT_VALIDATION_HEX if resume["complet"] else ORANGE_ALERTE_HEX
        badge_texte = "Dossier complet" if resume["complet"] else f"Pièces manquantes : {resume['manquantes']}/{resume['total']}"
        elements.append(Paragraph(f"<font color='{badge_couleur_hex}'><b>{badge_texte}</b></font>", styles["BodyText"]))

    # --- Tableau d'amortissement ---
    tableau = dossier.get("tableau_amortissement")
    if tableau:
        elements.append(Paragraph("Tableau d'amortissement", style_titre_bloc))
        entetes = ["Échéance", "Capital début", "Intérêts", "Principal", "Mensualité", "Capital fin"]
        data_amort = [entetes]
        for ligne in tableau:
            data_amort.append([
                ligne["Echeance"],
                f"{ligne['Capital_debut']:,.2f}",
                f"{ligne['Interets']:,.2f}",
                f"{ligne['Principal']:,.2f}",
                f"{ligne['Mensualite']:,.2f}",
                f"{ligne['Capital_fin']:,.2f}",
            ])
        table_amort = Table(data_amort, colWidths=[2 * cm, 3 * cm, 2.8 * cm, 2.8 * cm, 2.8 * cm, 2.8 * cm], repeatRows=1)
        table_amort.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), ROUGE_UBA),
            ("TEXTCOLOR", (0, 0), (-1, 0), BLANC),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 7.5),
            ("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#E0E0E0")),
            ("TEXTCOLOR", (0, 1), (-1, -1), GRIS_TEXTE),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [BLANC, GRIS_FOND]),
        ]))
        elements.append(table_amort)

    doc.build(elements)
    buffer.seek(0)
    return buffer.getvalue()
