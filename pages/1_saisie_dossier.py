"""
Module 1 — Saisie et authentification de l'employé.

Création d'un nouveau dossier ou modification des informations d'un dossier
existant repris depuis l'écran d'accueil.
"""

import streamlit as st

from core.db import creer_dossier, mettre_a_jour_dossier, obtenir_dossier
from core.theme import afficher_entete

dossier_id = st.session_state.get("dossier_id")
dossier_existant = obtenir_dossier(dossier_id) if dossier_id else None

chip = f"{dossier_existant['dossier_id']} · {dossier_existant['statut_dossier']}" if dossier_existant else "Nouveau dossier"
afficher_entete("Module 1 — Saisie et authentification", chip=chip)

GRADES_LEADERSHIP = ["GM", "DGM", "AGM", "SM", "MGR", "DM", "AM", "SBO", "BO", "ABO", "ET"]
GRADES_SERVICE = ["SM", "DSM", "ASM", "SSO", "SO", "DSO", "ASO", "SST", "ST", "BTC"]

with st.container(border=True, key="card_identite"):
    st.subheader("Identité de l'employé")

    col1, col2 = st.columns(2)
    with col1:
        nom_employe = st.text_input("Nom complet de l'employé", value=(dossier_existant or {}).get("nom_employe", ""))
        matricule_employe = st.text_input("Matricule employé", value=(dossier_existant or {}).get("matricule_employe", ""))
        filiere = st.selectbox(
            "Filière", ["Leadership", "Service"],
            index=["Leadership", "Service"].index((dossier_existant or {}).get("filiere", "Leadership"))
            if (dossier_existant or {}).get("filiere") in ["Leadership", "Service"] else 0,
        )
    with col2:
        grades = GRADES_LEADERSHIP if filiere == "Leadership" else GRADES_SERVICE
        grade_actuel = (dossier_existant or {}).get("grade")
        grade = st.selectbox("Grade", grades, index=grades.index(grade_actuel) if grade_actuel in grades else 0)
        anciennete = st.text_input("Ancienneté", value=(dossier_existant or {}).get("anciennete", ""), placeholder="Ex : 5 ans")
        age_emprunteur = st.number_input(
            "Âge de l'emprunteur", min_value=18, max_value=65, step=1,
            value=int((dossier_existant or {}).get("age_emprunteur") or 30),
        )

with st.container(border=True, key="card_remuneration"):
    st.subheader("Rémunération")
    col1, col2, col3 = st.columns(3)
    with col1:
        salaire_net = st.number_input(
            "Salaire net mensuel (USD)", min_value=0.0, step=50.0,
            value=float((dossier_existant or {}).get("salaire_net") or 0.0),
        )
    with col2:
        salaire_brut = st.number_input(
            "Salaire brut mensuel (USD)", min_value=0.0, step=50.0,
            value=float((dossier_existant or {}).get("salaire_brut") or 0.0),
        )
    with col3:
        salaire_annuel_base = st.number_input(
            "Salaire annuel de base (USD)", min_value=0.0, step=100.0,
            value=float((dossier_existant or {}).get("salaire_annuel_base") or 0.0),
        )

    autres_mensualites = st.number_input(
        "Mensualités des autres crédits en cours (USD)", min_value=0.0, step=10.0,
        value=float((dossier_existant or {}).get("autres_mensualites") or 0.0),
        help="Utilisé pour le calcul du taux d'endettement (DSR) cumulé.",
    )

st.divider()
col_save, col_next = st.columns([1, 1])

with col_save:
    if st.button("Enregistrer", type="primary", icon=":material/save:", width="stretch"):
        if not nom_employe or not matricule_employe:
            st.error("Le nom et le matricule de l'employé sont obligatoires.")
        else:
            donnees = {
                "nom_employe": nom_employe,
                "matricule_employe": matricule_employe,
                "grade": grade,
                "filiere": filiere,
                "anciennete": anciennete,
                "age_emprunteur": int(age_emprunteur),
                "salaire_net": salaire_net,
                "salaire_brut": salaire_brut,
                "salaire_annuel_base": salaire_annuel_base,
                "autres_mensualites": autres_mensualites,
            }
            if dossier_existant:
                mettre_a_jour_dossier(dossier_existant["dossier_id"], donnees)
                st.success(f"Dossier {dossier_existant['dossier_id']} mis à jour.")
            else:
                donnees["statut_dossier"] = "En cours"
                nouveau_id = creer_dossier(donnees)
                st.session_state["dossier_id"] = nouveau_id
                st.success(f"Dossier {nouveau_id} créé avec succès.")
                st.rerun()

with col_next:
    if st.session_state.get("dossier_id"):
        if st.button("Continuer vers la vérification documentaire", icon=":material/arrow_forward:", width="stretch"):
            st.switch_page("pages/2_verification_documentaire.py")
    else:
        st.button("Continuer vers la vérification documentaire", icon=":material/arrow_forward:", width="stretch", disabled=True)
