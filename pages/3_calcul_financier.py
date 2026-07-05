"""
Module 3 — Calcul financier : plafonds, DSR, amortissement, TEG, prime d'assurance.
"""

import pandas as pd
import streamlit as st

from core.calculs import (
    TYPES_CREDIT, calculer_plafond, valider_montant, calculer_dsr,
    generer_tableau_amortissement, calculer_prime_assurance, calculer_teg,
    CREDITS_BULLET,
)
from core.db import obtenir_dossier, mettre_a_jour_dossier
from core.theme import afficher_entete

dossier_id = st.session_state.get("dossier_id")
if not dossier_id:
    afficher_entete("Module 3 — Calcul financier")
    st.warning("Aucun dossier sélectionné. Veuillez d'abord créer ou reprendre un dossier.")
    st.stop()

dossier = obtenir_dossier(dossier_id)
if not dossier:
    afficher_entete("Module 3 — Calcul financier")
    st.error("Dossier introuvable.")
    st.stop()

afficher_entete(
    "Module 3 — Calcul financier",
    chip=f"{dossier['dossier_id']} · {dossier['statut_dossier']}",
)
st.caption(f"{dossier['nom_employe']} — {dossier['matricule_employe']}")

if not dossier.get("salaire_net"):
    st.warning("Veuillez d'abord compléter la rémunération de l'employé dans le module Saisie du dossier.")
    st.stop()

# --- 3.1 Sélection du type de crédit et validation des plafonds ---
with st.container(border=True, key="card_plafonds"):
    st.subheader("Type de crédit et plafonds")

    type_actuel = dossier.get("type_credit") or TYPES_CREDIT[0]
    type_credit = st.selectbox(
        "Type de crédit", TYPES_CREDIT,
        index=TYPES_CREDIT.index(type_actuel) if type_actuel in TYPES_CREDIT else 0,
    )

    regles = calculer_plafond(
        type_credit, dossier["salaire_net"], dossier["salaire_brut"], dossier["salaire_annuel_base"],
    )

    col1, col2, col3 = st.columns(3)
    col1.metric("Plafond individuel", f"{regles['plafond_individuel']:,.2f} USD")
    col2.metric("Durée max", f"{regles['duree_max_mois']} mois")
    col3.metric("Taux annuel nominal", f"{regles['taux_annuel'] * 100:.2f} %")
    st.caption("Frais de dossier : NIL (aucun frais appliqué).")

    col_montant, col_duree = st.columns(2)
    with col_montant:
        montant_demande = st.number_input(
            "Montant demandé (USD)", min_value=0.0, step=100.0,
            value=float(dossier.get("montant_demande") or 0.0),
        )
    with col_duree:
        duree_mois = st.number_input(
            "Durée (mois)", min_value=1, max_value=regles["duree_max_mois"], step=1,
            value=min(int(dossier.get("duree_mois") or regles["duree_max_mois"]), regles["duree_max_mois"]),
        )

    montant_conforme, message_montant = valider_montant(montant_demande, regles["plafond_individuel"])
    if montant_conforme:
        st.success(message_montant)
    else:
        st.error(message_montant)

with st.container(border=True, key="card_dsr_intro"):
    st.subheader("Taux d'endettement (DSR)")
    autres_mensualites = dossier.get("autres_mensualites") or 0.0
    st.caption(f"Mensualités des autres crédits en cours : {autres_mensualites:,.2f} USD (saisies dans le module 1).")

blocage = not montant_conforme

if montant_conforme and montant_demande > 0:
    resultat_amort = generer_tableau_amortissement(type_credit, montant_demande, regles["taux_annuel"], int(duree_mois))
    df_amort = resultat_amort["tableau"]
    mensualite = resultat_amort["mensualite"]

    dsr_info = calculer_dsr(mensualite, autres_mensualites, dossier["salaire_net"])

    col1, col2 = st.columns(2)
    col1.metric("Nouvelle mensualité", f"{mensualite:,.2f} USD")
    col2.metric("DSR cumulé", f"{dsr_info['dsr'] * 100:.2f} %", help="Plafond réglementaire : 33,33 % du salaire net.")

    if dsr_info["conforme"]:
        st.success(f"DSR conforme au plafond de {dsr_info['dsr_max'] * 100:.2f} %.")
    else:
        st.error(
            f"DSR de {dsr_info['dsr'] * 100:.2f} % supérieur au plafond autorisé de "
            f"{dsr_info['dsr_max'] * 100:.2f} % du salaire net. Génération du dossier bloquée."
        )
        blocage = True

    # --- 3.4 Prime d'assurance ---
    age_emprunteur = int(dossier.get("age_emprunteur") or 30)
    prime_info = calculer_prime_assurance(montant_demande, int(duree_mois), age_emprunteur)

    # --- 3.3 TEG ---
    teg_info = calculer_teg(montant_demande, df_amort["Mensualite"].tolist(), prime_info["prime_assurance"])

    with st.container(border=True, key="card_prime_teg"):
        st.subheader("Prime d'assurance et TEG")
        col1, col2 = st.columns(2)
        col1.metric("Prime d'assurance", f"{prime_info['prime_assurance']:,.2f} USD",
                    help=f"Taux appliqué : {prime_info['taux_prime_pct']:.2f} % du capital, barème bareme_assurance.csv")
        col2.metric("TEG annuel", f"{teg_info['teg_annuel'] * 100:.2f} %")

    # --- 3.2 Tableau d'amortissement ---
    with st.container(border=True, key="card_amortissement"):
        mode = "Remboursement in fine (bullet)" if type_credit in CREDITS_BULLET else "Amortissement à mensualités constantes"
        st.subheader(f"Tableau d'amortissement — {mode}")
        st.dataframe(df_amort, width="stretch", hide_index=True)
        st.download_button(
            "Exporter le tableau (CSV)",
            data=df_amort.to_csv(index=False).encode("utf-8-sig"),
            file_name=f"amortissement_{dossier_id}.csv",
            mime="text/csv",
            icon=":material/download:",
        )

    st.divider()
    col_save, col_next = st.columns([1, 1])
    with col_save:
        if st.button("Enregistrer les calculs", type="primary", icon=":material/save:", width="stretch", disabled=blocage):
            mettre_a_jour_dossier(dossier_id, {
                "type_credit": type_credit,
                "montant_demande": montant_demande,
                "duree_mois": int(duree_mois),
                "taux_annuel": regles["taux_annuel"],
                "dsr_calcule": dsr_info["dsr"],
                "tableau_amortissement": df_amort.to_dict(orient="records"),
                "teg_calcule": teg_info["teg_annuel"],
                "prime_assurance": prime_info["prime_assurance"],
            })
            st.success("Calculs financiers enregistrés dans le dossier.")
    with col_next:
        if st.button("Continuer vers la génération des documents", icon=":material/arrow_forward:", width="stretch", disabled=blocage):
            st.switch_page("pages/4_generation_documents.py")

    if blocage:
        st.error("La génération du dossier est bloquée tant que le montant ou le DSR ne respectent pas les plafonds.")
else:
    st.info("Saisissez un montant demandé valide pour lancer les calculs.")
