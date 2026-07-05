"""
Module 2 — Vérification documentaire (checklist digitale).

La liste des pièces requises change dynamiquement selon le type de crédit
sélectionné pour le dossier.
"""

import streamlit as st

from core.calculs import TYPES_CREDIT
from core.checklist import get_checklist_pieces, resume_checklist
from core.db import obtenir_dossier, mettre_a_jour_dossier
from core.theme import afficher_entete, badge_statut

dossier_id = st.session_state.get("dossier_id")
if not dossier_id:
    afficher_entete("Module 2 — Vérification documentaire")
    st.warning("Aucun dossier sélectionné. Veuillez d'abord créer ou reprendre un dossier.")
    st.stop()

dossier = obtenir_dossier(dossier_id)
if not dossier:
    afficher_entete("Module 2 — Vérification documentaire")
    st.error("Dossier introuvable.")
    st.stop()

afficher_entete(
    "Module 2 — Vérification documentaire",
    chip=f"{dossier['dossier_id']} · {dossier['statut_dossier']}",
)
st.caption(f"{dossier['nom_employe']} — {dossier['matricule_employe']}")

statut_checklist = dict(dossier.get("statut_checklist") or {})

with st.container(border=True, key="card_type_credit"):
    st.subheader("Type de crédit")
    type_actuel = dossier.get("type_credit") or TYPES_CREDIT[0]
    type_credit = st.selectbox(
        "Sélectionner le type de crédit du dossier", TYPES_CREDIT,
        index=TYPES_CREDIT.index(type_actuel) if type_actuel in TYPES_CREDIT else 0,
    )

    vehicule_neuf = True
    if type_credit == "Prêt automobile":
        choix_vehicule = st.radio(
            "Nature du véhicule", ["Neuf", "Occasion"],
            index=0 if statut_checklist.get("__vehicule_neuf__", True) else 1,
            horizontal=True,
        )
        vehicule_neuf = choix_vehicule == "Neuf"
        statut_checklist["__vehicule_neuf__"] = vehicule_neuf

    if type_credit != dossier.get("type_credit"):
        mettre_a_jour_dossier(dossier_id, {"type_credit": type_credit})

with st.container(border=True, key="card_pieces"):
    st.subheader("Pièces du dossier")
    pieces = get_checklist_pieces(type_credit, vehicule_neuf)

    for code, label in pieces:
        coche = st.checkbox(label, value=bool(statut_checklist.get(code, False)), key=f"chk_{code}")
        statut_checklist[code] = coche

    resume = resume_checklist(type_credit, statut_checklist, vehicule_neuf)
    st.progress(resume["coches"] / resume["total"] if resume["total"] else 0)

    badge_html = badge_statut(
        resume["complet"],
        "Dossier complet",
        f"Pièces manquantes : {resume['manquantes']}/{resume['total']}",
    )
    st.markdown(badge_html, unsafe_allow_html=True)

st.divider()
col_save, col_next = st.columns([1, 1])
with col_save:
    if st.button("Enregistrer la checklist", type="primary", icon=":material/save:", width="stretch"):
        statut_dossier = "Complet" if resume_checklist(type_credit, statut_checklist, vehicule_neuf)["complet"] else "En cours"
        mettre_a_jour_dossier(dossier_id, {
            "type_credit": type_credit,
            "statut_checklist": statut_checklist,
            "statut_dossier": statut_dossier if dossier.get("statut_dossier") != "Approuvé" else "Approuvé",
        })
        st.success("Checklist enregistrée.")

with col_next:
    if st.button("Continuer vers le calcul financier", icon=":material/arrow_forward:", width="stretch"):
        st.switch_page("pages/3_calcul_financier.py")
