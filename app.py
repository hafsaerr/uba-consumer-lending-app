"""
Point d'entrée Streamlit — configuration de la page, thème UBA et navigation.

Toute la configuration globale (set_page_config, thème, initialisation de la
base) vit ici. Les pages elles-mêmes ne font que leur propre logique métier,
st.navigation se chargeant de l'affichage du menu dans la barre latérale.
"""

import streamlit as st

from core.db import init_db, seed_demo_data, obtenir_dossier
from core.theme import LOGO_PATH, appliquer_theme, appliquer_sidebar_haut, appliquer_sidebar_bas

st.set_page_config(
    page_title="UBA RDC — Consumer Lending",
    layout="wide",
    page_icon=LOGO_PATH,
)

init_db()
seed_demo_data()
appliquer_theme()

if "dossier_id" not in st.session_state:
    st.session_state["dossier_id"] = None

appliquer_sidebar_haut()

pages = [
    st.Page("pages/0_accueil.py", title="Accueil", icon=":material/home:", default=True),
    st.Page("pages/1_saisie_dossier.py", title="Saisie du dossier", icon=":material/badge:"),
    st.Page("pages/2_verification_documentaire.py", title="Vérification documentaire", icon=":material/fact_check:"),
    st.Page("pages/3_calcul_financier.py", title="Calcul financier", icon=":material/calculate:"),
    st.Page("pages/4_generation_documents.py", title="Génération des documents", icon=":material/description:"),
]
pg = st.navigation(pages)

dossier_courant = obtenir_dossier(st.session_state["dossier_id"]) if st.session_state.get("dossier_id") else None
appliquer_sidebar_bas(dossier_courant)

pg.run()
