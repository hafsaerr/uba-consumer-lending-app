"""
Règles documentaires (checklist) par type de crédit.

Chaque pièce est identifiée par un code stable (utilisé comme clé dans le
JSON statut_checklist stocké en base) et un libellé affiché à l'écran.
"""

from __future__ import annotations

_CHECKLIST_COMMUNE = [
    ("lettre_demande", "Lettre de demande"),
    ("formulaire_demande", "Formulaire de demande de crédit"),
]

_PIECES_PAR_TYPE = {
    "Prêt consommation": _CHECKLIST_COMMUNE + [
        ("lettre_offre_signee", "Lettre d'offre signée"),
        ("billet_a_ordre", "Billet à ordre"),
        ("tableau_amortissement_signe", "Tableau d'amortissement signé"),
        ("attestation_assurance_dc_invalidite", "Attestation d'assurance décès/invalidité"),
    ],
    "Prêt de rentrée scolaire": _CHECKLIST_COMMUNE + [
        ("contrat_pret", "Contrat de prêt"),
        ("billet_a_ordre", "Billet à ordre"),
        ("tableau_amortissement_signe", "Tableau d'amortissement signé"),
    ],
    "Prêt d'urgence": _CHECKLIST_COMMUNE + [
        ("contrat_pret", "Contrat de prêt"),
        ("billet_a_ordre", "Billet à ordre"),
        ("tableau_amortissement_signe", "Tableau d'amortissement signé"),
    ],
    "Découvert revolving personnel": _CHECKLIST_COMMUNE + [
        ("contrat_pret", "Contrat de prêt"),
        ("billet_a_ordre", "Billet à ordre"),
    ],
}


def get_checklist_pieces(type_credit: str, vehicule_neuf: bool = True) -> list[tuple[str, str]]:
    """Retourne la liste des pièces (code, libellé) requises pour le dossier.

    Cas particulier du prêt automobile : les pièces varient selon que le
    véhicule est neuf (facture pro forma) ou d'occasion (offre de vente +
    carte grise + pièce d'identité du vendeur).
    """
    if type_credit == "Prêt automobile":
        pieces = _CHECKLIST_COMMUNE + [
            ("contrat_pret", "Contrat de prêt"),
            ("billet_a_ordre", "Billet à ordre"),
        ]
        if vehicule_neuf:
            pieces.append(("facture_proforma", "Facture pro forma du véhicule"))
        else:
            pieces += [
                ("offre_vente", "Offre de vente"),
                ("carte_grise", "Carte grise du véhicule"),
                ("piece_identite_vendeur", "Pièce d'identité du vendeur"),
            ]
        pieces.append(("attestation_assurance_credit", "Attestation d'assurance-crédit"))
        return pieces

    if type_credit not in _PIECES_PAR_TYPE:
        raise ValueError(f"Type de crédit inconnu : {type_credit}")
    return _PIECES_PAR_TYPE[type_credit]


def resume_checklist(type_credit: str, statut_checklist: dict, vehicule_neuf: bool = True) -> dict:
    """Calcule le nombre de pièces cochées / requises et l'état global du dossier."""
    pieces = get_checklist_pieces(type_credit, vehicule_neuf)
    total = len(pieces)
    coches = sum(1 for code, _ in pieces if statut_checklist.get(code))
    return {
        "total": total,
        "coches": coches,
        "manquantes": total - coches,
        "complet": coches == total,
    }
