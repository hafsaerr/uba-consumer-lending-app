"""
Identité visuelle UBA RDC : CSS injecté, bandeau d'en-tête et bloc d'identité
de la barre latérale, partagés par toutes les pages de l'application.

Remarque technique : Streamlit ne documente pas d'API de thème pour les
composants natifs au-delà de quelques couleurs globales (.streamlit/config.toml).
Le luxe de détail (sidebar sombre, cartes à accent, boutons secondaires...) est
obtenu en ciblant les attributs data-testid stables exposés par le front-end
Streamlit, ainsi que la classe `st-key-<clé>` que Streamlit ajoute à un
conteneur lorsqu'on lui passe l'argument key= (mécanisme officiel de
personnalisation, cf. doc Streamlit "Style specific Streamlit elements").
"""

from __future__ import annotations

import os
from datetime import datetime

import streamlit as st

ROUGE_UBA = "#E2231A"
ROUGE_UBA_FONCE = "#B81C14"
BLANC = "#FFFFFF"
GRIS_TEXTE = "#231F20"
GRIS_FOND = "#F5F5F5"
VERT_VALIDATION = "#2E7D32"
VERT_VALIDATION_FONCE = "#1B5E20"
ORANGE_ALERTE = "#ED6C02"

ANTHRACITE_SIDEBAR = "#231F20"
ANTHRACITE_SIDEBAR_CLAIR = "#332E2F"

LOGO_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets", "logo_uba.png")


def appliquer_theme() -> None:
    """Injecte le CSS de la charte UBA RDC sur les composants Streamlit natifs."""
    st.markdown(
        f"""
        <style>
        html, body, [class*="css"] {{
            font-family: "Segoe UI", -apple-system, BlinkMacSystemFont, Roboto, Helvetica, Arial, sans-serif;
        }}

        [data-testid="stAppViewContainer"] {{
            background: linear-gradient(180deg, #F7F7F8 0%, #EFEFF0 100%);
        }}
        [data-testid="stHeader"] {{
            background: transparent;
        }}
        [data-testid="stMainBlockContainer"] {{
            padding-top: 1.6rem;
            max-width: 1200px;
        }}

        h1, h2, h3, h4, h5, h6 {{
            color: {GRIS_TEXTE};
            letter-spacing: -0.01em;
        }}
        p, label, span, div {{
            color: {GRIS_TEXTE};
        }}

        /* ============ SIDEBAR ============ */
        [data-testid="stSidebar"] {{
            background-color: {ANTHRACITE_SIDEBAR};
            min-width: 300px !important;
        }}
        [data-testid="stSidebar"] * {{
            color: #E7E5E4;
        }}
        [data-testid="stSidebarContent"] {{
            padding-top: 1.4rem;
        }}

        .sidebar-brand {{
            display: flex;
            align-items: center;
            gap: 0.7rem;
            padding: 0 0.2rem 1.1rem 0.2rem;
        }}
        .sidebar-brand-text h2 {{
            color: {BLANC} !important;
            font-size: 1.05rem;
            font-weight: 700;
            margin: 0;
            line-height: 1.2;
        }}
        .sidebar-brand-text span {{
            color: {ROUGE_UBA} !important;
            font-size: 0.72rem;
            font-weight: 600;
            letter-spacing: 0.09em;
            text-transform: uppercase;
        }}
        .sidebar-divider {{
            border: none;
            border-top: 1px solid rgba(255,255,255,0.14);
            margin: 0.6rem 0 0.9rem 0;
        }}
        .sidebar-section-label {{
            color: rgba(231,229,228,0.55) !important;
            font-size: 0.68rem;
            font-weight: 700;
            letter-spacing: 0.11em;
            text-transform: uppercase;
            padding: 0 0.2rem;
            margin-bottom: 0.3rem;
        }}

        /* Liens de navigation générés par st.navigation */
        [data-testid="stSidebarNavLinkContainer"] {{
            margin-bottom: 0.15rem;
        }}
        [data-testid="stSidebarNavLink"] {{
            border-radius: 8px;
            padding: 0.55rem 0.8rem !important;
            transition: background-color 0.15s ease;
        }}
        [data-testid="stSidebarNavLink"] span {{
            color: #D6D3D1 !important;
            font-weight: 500 !important;
        }}
        [data-testid="stSidebarNavLink"]:hover {{
            background-color: rgba(255,255,255,0.08);
        }}
        [data-testid="stSidebarNavLink"][aria-current="page"] {{
            background-color: {ROUGE_UBA} !important;
            border-left: 3px solid {BLANC};
        }}
        [data-testid="stSidebarNavLink"][aria-current="page"] span {{
            color: {BLANC} !important;
            font-weight: 700 !important;
        }}

        .sidebar-dossier-card {{
            background-color: {ANTHRACITE_SIDEBAR_CLAIR};
            border-left: 3px solid {ROUGE_UBA};
            border-radius: 8px;
            padding: 0.75rem 0.9rem;
            margin-top: 0.4rem;
        }}
        .sidebar-dossier-label {{
            font-size: 0.65rem;
            font-weight: 700;
            letter-spacing: 0.09em;
            text-transform: uppercase;
            color: rgba(231,229,228,0.55) !important;
            margin-bottom: 0.3rem;
        }}
        .sidebar-dossier-nom {{
            font-weight: 700;
            color: {BLANC} !important;
            font-size: 0.9rem;
        }}
        .sidebar-dossier-matricule {{
            font-size: 0.78rem;
            color: rgba(231,229,228,0.75) !important;
            margin-bottom: 0.5rem;
        }}

        /* ============ EN-TÊTE ============ */
        .uba-header {{
            background: linear-gradient(120deg, {ROUGE_UBA} 0%, {ROUGE_UBA_FONCE} 100%);
            padding: 1.3rem 1.8rem;
            border-radius: 12px;
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 1rem;
            margin-bottom: 1.6rem;
            box-shadow: 0 10px 24px -12px rgba(226,35,26,0.55);
            position: relative;
            overflow: hidden;
        }}
        .uba-header::after {{
            content: "";
            position: absolute;
            top: -60%;
            right: -8%;
            width: 220px;
            height: 220px;
            background: rgba(255,255,255,0.07);
            border-radius: 50%;
        }}
        .uba-header-titre h1 {{
            color: {BLANC} !important;
            font-size: 1.35rem;
            margin: 0;
            font-weight: 700;
        }}
        .uba-header-titre p {{
            color: rgba(255,255,255,0.88) !important;
            margin: 0.15rem 0 0 0;
            font-size: 0.85rem;
        }}
        .uba-header-chip {{
            background: rgba(255,255,255,0.16);
            border: 1px solid rgba(255,255,255,0.3);
            border-radius: 20px;
            padding: 0.4rem 0.9rem;
            color: {BLANC};
            font-size: 0.78rem;
            font-weight: 600;
            white-space: nowrap;
            z-index: 1;
        }}
        .uba-header-chip strong {{
            color: {BLANC} !important;
        }}

        /* ============ CARTES ============ */
        div[class*="st-key-card_"] {{
            background-color: {BLANC} !important;
            border-radius: 14px !important;
            border: 1px solid #ECECEC !important;
            border-top: 3px solid {ROUGE_UBA} !important;
            box-shadow: 0 1px 2px rgba(0,0,0,0.03), 0 10px 28px -18px rgba(0,0,0,0.35);
            padding: 0.4rem 0.2rem !important;
        }}

        /* ============ BOUTONS ============ */
        [data-testid="stBaseButton-primary"], [data-testid="stBaseButton-formSubmit"] {{
            background: linear-gradient(120deg, {ROUGE_UBA} 0%, {ROUGE_UBA_FONCE} 100%);
            color: {BLANC};
            border: none;
            border-radius: 8px;
            font-weight: 600;
            box-shadow: 0 6px 14px -8px rgba(226,35,26,0.7);
            transition: transform 0.08s ease, box-shadow 0.15s ease;
        }}
        [data-testid="stBaseButton-primary"]:hover, [data-testid="stBaseButton-formSubmit"]:hover {{
            box-shadow: 0 8px 18px -8px rgba(226,35,26,0.85);
            color: {BLANC};
        }}
        [data-testid="stBaseButton-primary"]:active, [data-testid="stBaseButton-formSubmit"]:active {{
            transform: scale(0.98);
        }}
        [data-testid="stBaseButton-secondary"] {{
            background-color: {BLANC};
            color: {ROUGE_UBA};
            border: 1.5px solid {ROUGE_UBA};
            border-radius: 8px;
            font-weight: 600;
        }}
        [data-testid="stBaseButton-secondary"]:hover {{
            background-color: #FDEDEC;
            color: {ROUGE_UBA_FONCE};
            border-color: {ROUGE_UBA_FONCE};
        }}
        [data-testid="stDownloadButton"] button {{
            background: linear-gradient(120deg, {ROUGE_UBA} 0%, {ROUGE_UBA_FONCE} 100%);
            color: {BLANC};
            border: none;
            border-radius: 8px;
            font-weight: 600;
        }}
        [data-testid="stBaseButton-primary"]:disabled, [data-testid="stBaseButton-secondary"]:disabled {{
            background: #E0E0E0;
            color: #9E9E9E;
            border-color: #E0E0E0;
            box-shadow: none;
        }}

        /* ============ CHAMPS DE SAISIE ============ */
        [data-testid="stTextInput"] input, [data-testid="stNumberInput"] input,
        [data-testid="stTextArea"] textarea, [data-baseweb="select"] > div {{
            border-radius: 8px !important;
        }}
        [data-testid="stTextInput"] input:focus, [data-testid="stNumberInput"] input:focus {{
            border-color: {ROUGE_UBA} !important;
            box-shadow: 0 0 0 1px {ROUGE_UBA} !important;
        }}

        /* ============ BARRE DE PROGRESSION ============ */
        [data-testid="stProgress"] div[role="progressbar"] > div {{
            background-color: {ROUGE_UBA};
        }}
        [data-testid="stProgress"] div[role="progressbar"] {{
            background-color: #F1D6D4;
        }}

        /* ============ MÉTRIQUES (tuiles de synthèse) ============ */
        [data-testid="stMetric"] {{
            background-color: {BLANC};
            border-left: 3px solid {ROUGE_UBA};
            border-radius: 10px;
            padding: 0.8rem 1rem;
            box-shadow: 0 1px 2px rgba(0,0,0,0.03), 0 6px 16px -12px rgba(0,0,0,0.3);
        }}
        [data-testid="stMetricLabel"] {{
            color: #6B6664 !important;
            font-size: 0.75rem !important;
            font-weight: 600 !important;
            text-transform: uppercase;
            letter-spacing: 0.04em;
        }}
        [data-testid="stMetricValue"] {{
            color: {GRIS_TEXTE} !important;
            font-weight: 700 !important;
        }}

        /* ============ BADGES DE STATUT ============ */
        .badge-vert {{
            background-color: {VERT_VALIDATION};
            color: {BLANC};
            padding: 0.28rem 0.85rem;
            border-radius: 20px;
            font-weight: 600;
            font-size: 0.82rem;
            display: inline-block;
        }}
        .badge-orange {{
            background-color: {ORANGE_ALERTE};
            color: {BLANC};
            padding: 0.28rem 0.85rem;
            border-radius: 20px;
            font-weight: 600;
            font-size: 0.82rem;
            display: inline-block;
        }}
        .badge-vert-fonce {{
            background-color: {VERT_VALIDATION_FONCE};
            color: {BLANC};
            padding: 0.28rem 0.85rem;
            border-radius: 20px;
            font-weight: 600;
            font-size: 0.82rem;
            display: inline-block;
        }}

        /* ============ LISTE DE DOSSIERS (accueil) ============ */
        .dossier-row {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: 0.7rem 0.2rem;
            border-bottom: 1px solid #EFEFEF;
        }}
        .dossier-row:last-child {{
            border-bottom: none;
        }}
        .dossier-nom {{
            font-weight: 600;
            color: {GRIS_TEXTE};
            font-size: 0.95rem;
        }}
        .dossier-meta {{
            color: #8A8583;
            font-size: 0.8rem;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def afficher_entete(sous_titre: str = "", chip: str | None = None) -> None:
    """Affiche le bandeau dégradé rouge UBA en haut de chaque page.

    `chip` (optionnel) affiche une pastille à droite du bandeau, par exemple
    le numéro et le statut du dossier actif.
    """
    if chip is None:
        chip = datetime.now().strftime("%d/%m/%Y")
    st.markdown(
        f"""
        <div class="uba-header">
            <div class="uba-header-titre">
                <h1>UBA RDC — Consumer Lending</h1>
                {f'<p>{sous_titre}</p>' if sous_titre else ''}
            </div>
            <div class="uba-header-chip">{chip}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def badge_statut(complet: bool, texte_complet: str, texte_incomplet: str) -> str:
    """Retourne le HTML d'un badge vert (conforme) ou orange (à compléter)."""
    if complet:
        return f'<span class="badge-vert">{texte_complet}</span>'
    return f'<span class="badge-orange">{texte_incomplet}</span>'


def badge_statut_dossier(statut: str) -> str:
    """Retourne le HTML du badge correspondant au statut global du dossier."""
    if statut == "Approuvé":
        return f'<span class="badge-vert-fonce">Approuvé</span>'
    if statut == "Complet":
        return f'<span class="badge-vert">Complet</span>'
    return f'<span class="badge-orange">En cours</span>'


def appliquer_sidebar_haut() -> None:
    """Bloc d'identité (logo + nom de l'application) en haut de la barre latérale,
    affiché au-dessus du menu de navigation généré par st.navigation."""
    with st.sidebar:
        col_logo, col_texte = st.columns([1, 3])
        with col_logo:
            if os.path.exists(LOGO_PATH):
                st.image(LOGO_PATH, width=44)
        with col_texte:
            st.markdown(
                """
                <div class="sidebar-brand-text">
                    <h2>UBA RDC</h2>
                    <span>Consumer Lending</span>
                </div>
                """,
                unsafe_allow_html=True,
            )
        st.markdown('<hr class="sidebar-divider">', unsafe_allow_html=True)


def appliquer_sidebar_bas(dossier: dict | None) -> None:
    """Bloc "dossier en cours" affiché sous le menu de navigation."""
    with st.sidebar:
        st.markdown('<hr class="sidebar-divider">', unsafe_allow_html=True)
        st.markdown('<div class="sidebar-section-label">Dossier en cours</div>', unsafe_allow_html=True)
        if dossier:
            st.markdown(
                f"""
                <div class="sidebar-dossier-card">
                    <div class="sidebar-dossier-nom">{dossier['nom_employe']}</div>
                    <div class="sidebar-dossier-matricule">{dossier['matricule_employe']} — {dossier['dossier_id']}</div>
                    {badge_statut_dossier(dossier['statut_dossier'])}
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            st.caption("Aucun dossier sélectionné.")
