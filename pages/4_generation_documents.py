"""
Module 4 — Génération et export des documents du dossier.
"""

import streamlit as st

from core.checklist import resume_checklist
from core.db import obtenir_dossier, mettre_a_jour_dossier
from core.pdf_export import generer_pdf_dossier
from core.theme import afficher_entete, badge_statut

dossier_id = st.session_state.get("dossier_id")
if not dossier_id:
    afficher_entete("Module 4 — Génération et export des documents")
    st.warning("Aucun dossier sélectionné. Veuillez d'abord créer ou reprendre un dossier.")
    st.stop()

dossier = obtenir_dossier(dossier_id)
if not dossier:
    afficher_entete("Module 4 — Génération et export des documents")
    st.error("Dossier introuvable.")
    st.stop()

afficher_entete(
    "Module 4 — Génération et export des documents",
    chip=f"{dossier['dossier_id']} · {dossier['statut_dossier']}",
)
st.caption(f"{dossier['nom_employe']} — {dossier['matricule_employe']}")

if not dossier.get("type_credit") or not dossier.get("tableau_amortissement"):
    st.warning("Veuillez d'abord compléter le module Calcul financier avant de générer les documents.")
    st.stop()

resume = resume_checklist(dossier["type_credit"], dossier.get("statut_checklist") or {})

with st.container(border=True, key="card_resume"):
    st.subheader("Résumé du dossier")

    col1, col2, col3 = st.columns(3)
    col1.metric("Type de crédit", dossier["type_credit"])
    col2.metric("Montant demandé", f"{dossier['montant_demande']:,.2f} USD")
    col3.metric("TEG annuel", f"{dossier['teg_calcule'] * 100:.2f} %")

    col4, col5, col6 = st.columns(3)
    col4.metric("Prime d'assurance", f"{dossier['prime_assurance']:,.2f} USD")
    col5.metric("DSR", f"{dossier['dsr_calcule'] * 100:.2f} %")
    col6.metric("Durée", f"{dossier['duree_mois']} mois")

    st.markdown(
        badge_statut(
            resume["complet"], "Dossier complet",
            f"Pièces manquantes : {resume['manquantes']}/{resume['total']}",
        ),
        unsafe_allow_html=True,
    )

with st.container(border=True, key="card_statut"):
    st.subheader("Statut du dossier")
    statuts = ["En cours", "Complet", "Approuvé"]
    statut_choisi = st.selectbox(
        "Statut", statuts, index=statuts.index(dossier["statut_dossier"]) if dossier["statut_dossier"] in statuts else 0,
    )
    if st.button("Mettre à jour le statut", icon=":material/sync:", width="content"):
        mettre_a_jour_dossier(dossier_id, {"statut_dossier": statut_choisi})
        st.success(f"Statut mis à jour : {statut_choisi}")
        st.rerun()

with st.container(border=True, key="card_export"):
    st.subheader("Export du dossier")
    st.write("Génère un document PDF de synthèse reprenant les informations employé, le crédit, "
             "le tableau d'amortissement, le TEG, la prime d'assurance et le statut documentaire.")

    pdf_bytes = generer_pdf_dossier(dossier)
    st.download_button(
        "Télécharger le résumé PDF du dossier",
        data=pdf_bytes,
        file_name=f"dossier_credit_{dossier_id}.pdf",
        mime="application/pdf",
        type="primary",
        icon=":material/picture_as_pdf:",
    )
