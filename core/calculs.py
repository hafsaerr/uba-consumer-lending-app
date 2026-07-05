"""
Moteur de calcul financier : plafonds, DSR, amortissement, TEG et prime d'assurance.

Aucun frais de dossier n'est appliqué (Fees: NIL) : le TEG n'intègre donc que
le taux nominal et le coût de la prime d'assurance, pas de frais additionnels.
"""

from __future__ import annotations

import os
import pandas as pd

# ---------------------------------------------------------------------------
# Règles produits (plafonds, durées, taux) — source : simulateur Excel UBA RDC
# ---------------------------------------------------------------------------

TYPES_CREDIT = [
    "Prêt consommation",
    "Prêt de rentrée scolaire",
    "Prêt d'urgence",
    "Prêt automobile",
    "Découvert revolving personnel",
]

# Crédits remboursés en mensualités constantes vs. remboursement in fine (bullet)
CREDITS_AMORTISSABLES = {
    "Prêt consommation",
    "Prêt de rentrée scolaire",
    "Prêt d'urgence",
    "Prêt automobile",
}
CREDITS_BULLET = {"Découvert revolving personnel"}

DSR_MAX = 1 / 3  # 33,33 % du salaire net mensuel


def calculer_plafond(type_credit: str, salaire_net: float, salaire_brut: float,
                      salaire_annuel_base: float) -> dict:
    """Retourne le plafond individuel, la durée max (mois) et le taux annuel
    applicables au type de crédit sélectionné, selon les règles UBA RDC."""
    if type_credit == "Prêt consommation":
        plafond = 30_000.0
        duree_max = 48
        taux_annuel = 0.05
    elif type_credit == "Prêt de rentrée scolaire":
        plafond = salaire_brut  # 1 mois de salaire brut
        duree_max = 12
        taux_annuel = 0.03
    elif type_credit == "Prêt d'urgence":
        plafond = min(salaire_brut, 3_000.0)  # 1 mois de salaire brut, plafonné à 3000 USD
        duree_max = 12
        taux_annuel = 0.03
    elif type_credit == "Prêt automobile":
        plafond = 1.2 * salaire_annuel_base  # 120 % du salaire annuel de base
        duree_max = 60
        taux_annuel = 0.05
    elif type_credit == "Découvert revolving personnel":
        plafond = min(0.5 * salaire_net, 1_500.0)  # 50 % du salaire net, plafonné à 1500 USD
        duree_max = 6
        taux_annuel = 0.03
    else:
        raise ValueError(f"Type de crédit inconnu : {type_credit}")

    return {"plafond_individuel": plafond, "duree_max_mois": duree_max, "taux_annuel": taux_annuel}


def valider_montant(montant_demande: float, plafond_individuel: float) -> tuple[bool, str]:
    """Vérifie que le montant demandé respecte le plafond individuel du produit."""
    if montant_demande <= 0:
        return False, "Le montant demandé doit être supérieur à zéro."
    if montant_demande > plafond_individuel:
        return False, (
            f"Montant demandé ({montant_demande:,.2f} USD) supérieur au plafond "
            f"individuel autorisé ({plafond_individuel:,.2f} USD)."
        )
    return True, "Montant conforme au plafond."


def calculer_dsr(nouvelle_mensualite: float, autres_mensualites: float, salaire_net: float) -> dict:
    """Calcule le taux d'endettement (DSR) cumulé et vérifie le plafond de 33,33 %."""
    if salaire_net <= 0:
        raise ValueError("Le salaire net doit être supérieur à zéro pour calculer le DSR.")
    dsr = (autres_mensualites + nouvelle_mensualite) / salaire_net
    conforme = dsr <= DSR_MAX
    return {"dsr": dsr, "dsr_max": DSR_MAX, "conforme": conforme}


# ---------------------------------------------------------------------------
# Tableaux d'amortissement
# ---------------------------------------------------------------------------

def generer_amortissement_classique(montant: float, taux_annuel: float, duree_mois: int) -> dict:
    """Amortissement à mensualités constantes (crédits consommation, rentrée
    scolaire, urgence, automobile)."""
    taux_mensuel = taux_annuel / 12
    if taux_mensuel == 0:
        mensualite = montant / duree_mois
    else:
        mensualite = montant * taux_mensuel / (1 - (1 + taux_mensuel) ** (-duree_mois))

    lignes = []
    capital_restant = montant
    for echeance in range(1, duree_mois + 1):
        interets = capital_restant * taux_mensuel
        principal = mensualite - interets
        # Ajustement de la dernière échéance pour annuler tout écart d'arrondi
        if echeance == duree_mois:
            principal = capital_restant
            mensualite_echeance = principal + interets
        else:
            mensualite_echeance = mensualite
        capital_fin = capital_restant - principal
        lignes.append({
            "Echeance": echeance,
            "Capital_debut": round(capital_restant, 2),
            "Interets": round(interets, 2),
            "Principal": round(principal, 2),
            "Mensualite": round(mensualite_echeance, 2),
            "Capital_fin": round(max(capital_fin, 0.0), 2),
        })
        capital_restant = capital_fin

    df = pd.DataFrame(lignes)
    return {"tableau": df, "mensualite": round(mensualite, 2)}


def generer_amortissement_bullet(montant: float, taux_annuel: float, duree_mois: int) -> dict:
    """Remboursement in fine (découvert revolving) : capital remboursé en une
    seule fois à l'échéance, intérêts prélevés mensuellement."""
    taux_mensuel = taux_annuel / 12
    interet_mensuel = montant * taux_mensuel

    lignes = []
    for echeance in range(1, duree_mois + 1):
        if echeance == duree_mois:
            principal = montant
            capital_fin = 0.0
        else:
            principal = 0.0
            capital_fin = montant
        lignes.append({
            "Echeance": echeance,
            "Capital_debut": round(montant, 2),
            "Interets": round(interet_mensuel, 2),
            "Principal": round(principal, 2),
            "Mensualite": round(interet_mensuel + principal, 2),
            "Capital_fin": round(capital_fin, 2),
        })

    df = pd.DataFrame(lignes)
    return {"tableau": df, "mensualite": round(interet_mensuel, 2)}


def generer_tableau_amortissement(type_credit: str, montant: float, taux_annuel: float,
                                   duree_mois: int) -> dict:
    """Sélectionne le mode de remboursement (classique ou in fine) selon le type de crédit."""
    if type_credit in CREDITS_BULLET:
        return generer_amortissement_bullet(montant, taux_annuel, duree_mois)
    return generer_amortissement_classique(montant, taux_annuel, duree_mois)


# ---------------------------------------------------------------------------
# Prime d'assurance (barème par interpolation)
# ---------------------------------------------------------------------------

BAREME_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "bareme_assurance.csv")


def charger_bareme_assurance(chemin: str = BAREME_PATH) -> pd.DataFrame:
    """Charge le barème d'assurance depuis le CSV.

    >>> BRANCHEMENT DU VRAI BARÈME <<<
    Remplacer le contenu de bareme_assurance.csv par les vraies valeurs du
    simulateur Excel UBA (colonnes attendues : duree_mois, age_min, age_max,
    taux_prime_pct). Le taux_prime_pct est appliqué au capital emprunté pour
    obtenir la prime totale sur toute la durée du prêt.
    """
    return pd.read_csv(chemin)


def calculer_prime_assurance(montant: float, duree_mois: int, age: int,
                              bareme: pd.DataFrame | None = None) -> dict:
    """Calcule la prime d'assurance par interpolation linéaire sur la durée,
    au sein de la tranche d'âge de l'emprunteur.

    Valeurs d'exemple pour l'instant (taux croissant avec la durée et l'âge) :
    voir bareme_assurance.csv — à remplacer par le vrai barème du simulateur Excel.
    """
    if bareme is None:
        bareme = charger_bareme_assurance()

    tranche = bareme[(bareme["age_min"] <= age) & (bareme["age_max"] >= age)]
    if tranche.empty:
        # Repli sur la tranche d'âge la plus proche si l'âge est hors barème
        if age < bareme["age_min"].min():
            tranche = bareme[bareme["age_min"] == bareme["age_min"].min()]
        else:
            tranche = bareme[bareme["age_max"] == bareme["age_max"].max()]

    tranche = tranche.sort_values("duree_mois")
    taux_pct = float(
        pd.Series(tranche["taux_prime_pct"].values, index=tranche["duree_mois"].values)
        .reindex(sorted(set(tranche["duree_mois"]) | {duree_mois}))
        .interpolate(method="index")
        .loc[duree_mois]
    )
    prime = montant * taux_pct / 100
    return {"prime_assurance": round(prime, 2), "taux_prime_pct": round(taux_pct, 4)}


# ---------------------------------------------------------------------------
# TEG (Taux Effectif Global)
# ---------------------------------------------------------------------------

def calculer_teg(montant_finance: float, flux_mensualites: list[float],
                  prime_assurance: float) -> dict:
    """Calcule le TEG annuel par résolution du taux mensuel actuariel (Newton-
    Raphson) qui égalise le montant net perçu par l'emprunteur (capital moins
    prime d'assurance prélevée) et la valeur actualisée des mensualités.

    Pas de frais de dossier à intégrer (Fees: NIL) : seul l'impact de la
    prime d'assurance différencie le TEG du taux nominal.
    """
    montant_net = montant_finance - prime_assurance
    n = len(flux_mensualites)

    def f(r):
        return sum(cf / (1 + r) ** t for t, cf in enumerate(flux_mensualites, start=1)) - montant_net

    def f_prime(r):
        return sum(-t * cf / (1 + r) ** (t + 1) for t, cf in enumerate(flux_mensualites, start=1))

    r = (sum(flux_mensualites) / montant_net - 1) / n if montant_net > 0 else 0.01  # estimation initiale
    r = max(r, 0.0001)
    for _ in range(100):
        fr = f(r)
        fpr = f_prime(r)
        if fpr == 0:
            break
        r_next = r - fr / fpr
        if r_next <= -0.99:
            r_next = (r - 0.99) / 2
        if abs(r_next - r) < 1e-10:
            r = r_next
            break
        r = r_next

    teg_annuel = (1 + r) ** 12 - 1
    return {"taux_mensuel_actuariel": r, "teg_annuel": round(teg_annuel, 5)}
