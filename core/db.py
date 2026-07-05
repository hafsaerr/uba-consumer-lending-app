"""
Couche d'accès aux données : connexion SQLite et fonctions CRUD sur les dossiers.
"""

from __future__ import annotations

import json
import os
import sqlite3
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "dossiers.db")

_COLONNES = [
    "dossier_id", "matricule_employe", "nom_employe", "grade", "filiere",
    "salaire_net", "salaire_brut", "salaire_annuel_base", "anciennete",
    "type_credit", "montant_demande", "duree_mois", "taux_annuel",
    "age_emprunteur", "autres_mensualites",
    "dsr_calcule", "statut_checklist", "tableau_amortissement",
    "teg_calcule", "prime_assurance", "statut_dossier",
    "date_creation", "date_derniere_modification",
]


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """Crée la table dossiers si elle n'existe pas encore."""
    conn = get_connection()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS dossiers (
            dossier_id TEXT PRIMARY KEY,
            matricule_employe TEXT NOT NULL,
            nom_employe TEXT NOT NULL,
            grade TEXT,
            filiere TEXT,
            salaire_net REAL,
            salaire_brut REAL,
            salaire_annuel_base REAL,
            anciennete TEXT,
            type_credit TEXT,
            montant_demande REAL,
            duree_mois INTEGER,
            taux_annuel REAL,
            age_emprunteur INTEGER,
            autres_mensualites REAL DEFAULT 0,
            dsr_calcule REAL,
            statut_checklist TEXT DEFAULT '{}',
            tableau_amortissement TEXT,
            teg_calcule REAL,
            prime_assurance REAL,
            statut_dossier TEXT DEFAULT 'En cours',
            date_creation TEXT,
            date_derniere_modification TEXT
        )
        """
    )
    conn.commit()
    conn.close()


def _prochain_dossier_id(conn: sqlite3.Connection) -> str:
    annee = datetime.now().year
    prefixe = f"UBA-{annee}-"
    cur = conn.execute(
        "SELECT dossier_id FROM dossiers WHERE dossier_id LIKE ? ORDER BY dossier_id DESC LIMIT 1",
        (f"{prefixe}%",),
    )
    row = cur.fetchone()
    if row is None:
        numero = 1
    else:
        numero = int(row["dossier_id"].split("-")[-1]) + 1
    return f"{prefixe}{numero:04d}"


def creer_dossier(donnees: dict) -> str:
    """Insère un nouveau dossier et retourne son identifiant généré."""
    conn = get_connection()
    dossier_id = _prochain_dossier_id(conn)
    maintenant = datetime.now().isoformat(timespec="seconds")

    valeurs = {col: donnees.get(col) for col in _COLONNES}
    valeurs["dossier_id"] = dossier_id
    valeurs["statut_dossier"] = donnees.get("statut_dossier", "En cours")
    valeurs["statut_checklist"] = json.dumps(donnees.get("statut_checklist", {}))
    valeurs["tableau_amortissement"] = json.dumps(donnees.get("tableau_amortissement"))
    valeurs["date_creation"] = maintenant
    valeurs["date_derniere_modification"] = maintenant

    colonnes = ", ".join(_COLONNES)
    placeholders = ", ".join(f":{c}" for c in _COLONNES)
    conn.execute(f"INSERT INTO dossiers ({colonnes}) VALUES ({placeholders})", valeurs)
    conn.commit()
    conn.close()
    return dossier_id


def mettre_a_jour_dossier(dossier_id: str, donnees: dict) -> None:
    """Met à jour les champs fournis pour un dossier existant."""
    conn = get_connection()
    champs = dict(donnees)
    if "statut_checklist" in champs and not isinstance(champs["statut_checklist"], str):
        champs["statut_checklist"] = json.dumps(champs["statut_checklist"])
    if "tableau_amortissement" in champs and not isinstance(champs["tableau_amortissement"], str):
        champs["tableau_amortissement"] = json.dumps(champs["tableau_amortissement"])
    champs["date_derniere_modification"] = datetime.now().isoformat(timespec="seconds")

    set_clause = ", ".join(f"{c} = :{c}" for c in champs)
    champs["dossier_id"] = dossier_id
    conn.execute(f"UPDATE dossiers SET {set_clause} WHERE dossier_id = :dossier_id", champs)
    conn.commit()
    conn.close()


def obtenir_dossier(dossier_id: str) -> dict | None:
    conn = get_connection()
    cur = conn.execute("SELECT * FROM dossiers WHERE dossier_id = ?", (dossier_id,))
    row = cur.fetchone()
    conn.close()
    if row is None:
        return None
    return _row_vers_dict(row)


def rechercher_dossiers(recherche: str = "") -> list[dict]:
    """Recherche des dossiers par nom ou matricule (recherche partielle, insensible à la casse)."""
    conn = get_connection()
    if recherche:
        motif = f"%{recherche.lower()}%"
        cur = conn.execute(
            """
            SELECT * FROM dossiers
            WHERE LOWER(nom_employe) LIKE ? OR LOWER(matricule_employe) LIKE ?
            ORDER BY date_derniere_modification DESC
            """,
            (motif, motif),
        )
    else:
        cur = conn.execute("SELECT * FROM dossiers ORDER BY date_derniere_modification DESC")
    lignes = cur.fetchall()
    conn.close()
    return [_row_vers_dict(r) for r in lignes]


def _row_vers_dict(row: sqlite3.Row) -> dict:
    d = dict(row)
    try:
        d["statut_checklist"] = json.loads(d["statut_checklist"] or "{}")
    except (TypeError, json.JSONDecodeError):
        d["statut_checklist"] = {}
    try:
        d["tableau_amortissement"] = json.loads(d["tableau_amortissement"]) if d["tableau_amortissement"] else None
    except (TypeError, json.JSONDecodeError):
        d["tableau_amortissement"] = None
    return d


def seed_demo_data() -> None:
    """Précharge 2-3 dossiers fictifs pour pouvoir tester le module de reprise
    de dossier immédiatement, si la base est vide."""
    conn = get_connection()
    cur = conn.execute("SELECT COUNT(*) AS n FROM dossiers")
    if cur.fetchone()["n"] > 0:
        conn.close()
        return
    conn.close()

    from core.calculs import generer_tableau_amortissement, calculer_prime_assurance, calculer_teg, calculer_dsr

    demo = [
        {
            "matricule_employe": "UBA-RDC-1042",
            "nom_employe": "Jean-Pierre Mbala",
            "grade": "MGR",
            "filiere": "Leadership",
            "salaire_net": 2800.0,
            "salaire_brut": 3400.0,
            "salaire_annuel_base": 40800.0,
            "anciennete": "6 ans",
            "type_credit": "Prêt consommation",
            "montant_demande": 12000.0,
            "duree_mois": 36,
            "taux_annuel": 0.05,
            "age_emprunteur": 38,
            "autres_mensualites": 200.0,
            "statut_checklist": {"lettre_demande": True, "formulaire_demande": True},
            "statut_dossier": "En cours",
        },
        {
            "matricule_employe": "UBA-RDC-0876",
            "nom_employe": "Grace Kabongo",
            "grade": "SO",
            "filiere": "Service",
            "salaire_net": 1500.0,
            "salaire_brut": 1850.0,
            "salaire_annuel_base": 22200.0,
            "anciennete": "3 ans",
            "type_credit": "Prêt de rentrée scolaire",
            "montant_demande": 1800.0,
            "duree_mois": 12,
            "taux_annuel": 0.03,
            "age_emprunteur": 29,
            "autres_mensualites": 0.0,
            "statut_checklist": {
                "lettre_demande": True, "formulaire_demande": True,
                "contrat_pret": True, "billet_a_ordre": True,
                "tableau_amortissement_signe": True,
            },
            "statut_dossier": "Complet",
        },
        {
            "matricule_employe": "UBA-RDC-1290",
            "nom_employe": "Patrick Ilunga",
            "grade": "DM",
            "filiere": "Leadership",
            "salaire_net": 3600.0,
            "salaire_brut": 4300.0,
            "salaire_annuel_base": 51600.0,
            "anciennete": "9 ans",
            "type_credit": "Prêt automobile",
            "montant_demande": 25000.0,
            "duree_mois": 60,
            "taux_annuel": 0.05,
            "age_emprunteur": 45,
            "autres_mensualites": 350.0,
            "statut_checklist": {
                "lettre_demande": True, "formulaire_demande": True,
                "contrat_pret": True,
            },
            "statut_dossier": "Approuvé",
        },
    ]

    for d in demo:
        resultat_amort = generer_tableau_amortissement(d["type_credit"], d["montant_demande"], d["taux_annuel"], d["duree_mois"])
        prime = calculer_prime_assurance(d["montant_demande"], d["duree_mois"], d["age_emprunteur"])
        teg = calculer_teg(d["montant_demande"], resultat_amort["tableau"]["Mensualite"].tolist(), prime["prime_assurance"])
        dsr = calculer_dsr(resultat_amort["mensualite"], d["autres_mensualites"], d["salaire_net"])

        d["tableau_amortissement"] = resultat_amort["tableau"].to_dict(orient="records")
        d["prime_assurance"] = prime["prime_assurance"]
        d["teg_calcule"] = teg["teg_annuel"]
        d["dsr_calcule"] = dsr["dsr"]
        creer_dossier(d)
