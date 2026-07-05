"""
Écran d'accueil — création d'un nouveau dossier ou reprise d'un dossier
existant (recherche par nom ou matricule employé).

Le dossier sélectionné est stocké dans st.session_state["dossier_id"] et
partagé par toutes les autres pages.
"""

import streamlit as st

from core.db import rechercher_dossiers
from core.theme import afficher_entete, badge_statut_dossier

afficher_entete("Gestion des dossiers de crédit du personnel")

col_nouveau, col_reprise = st.columns([2, 3])

with col_nouveau:
    with st.container(border=True, key="card_nouveau"):
        st.subheader("Nouveau dossier")
        st.caption("Créer un nouveau dossier de crédit pour un employé UBA RDC.")
        if st.button("Créer un nouveau dossier", type="primary", icon=":material/add:", width="stretch"):
            st.session_state["dossier_id"] = None
            st.switch_page("pages/1_saisie_dossier.py")

with col_reprise:
    with st.container(border=True, key="card_reprise"):
        st.subheader("Reprendre un dossier existant")
        recherche = st.text_input(
            "Rechercher par nom ou matricule employé", placeholder="Ex : Mbala ou UBA-RDC-1042",
            label_visibility="collapsed",
        )
        resultats = rechercher_dossiers(recherche)

        if not resultats:
            st.info("Aucun dossier trouvé." if recherche else "Aucun dossier en base pour le moment.")
        else:
            for dossier in resultats[:15]:
                col_txt, col_badge, col_btn = st.columns([3, 1.3, 1])
                with col_txt:
                    st.markdown(
                        f"""
                        <div class="dossier-nom">{dossier['nom_employe']}</div>
                        <div class="dossier-meta">{dossier['matricule_employe']} · {dossier['type_credit'] or 'Type non défini'}</div>
                        """,
                        unsafe_allow_html=True,
                    )
                with col_badge:
                    st.markdown(badge_statut_dossier(dossier["statut_dossier"]), unsafe_allow_html=True)
                with col_btn:
                    if st.button("Ouvrir", key=f"ouvrir_{dossier['dossier_id']}", icon=":material/chevron_right:"):
                        st.session_state["dossier_id"] = dossier["dossier_id"]
                        st.switch_page("pages/1_saisie_dossier.py")
                st.divider()

st.caption(
    "Modules disponibles dans la barre latérale : Saisie du dossier, Vérification documentaire, "
    "Calcul financier, Génération des documents."
)
