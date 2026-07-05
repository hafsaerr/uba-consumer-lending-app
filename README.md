# UBA RDC — Consumer Lending

Application Streamlit qui regroupe en une seule interface les trois outils
utilisés par le pôle Consumer Lending d'UBA RDC pour traiter les dossiers de
crédit du personnel : checklist documentaire, formulaire de dossier et
simulateur financier (amortissement, TEG, prime d'assurance).

## Fonctionnalités

- **Saisie / reprise de dossier** : création d'un nouveau dossier ou
  recherche d'un dossier existant par nom ou matricule employé.
- **Vérification documentaire** : checklist dynamique selon le type de
  crédit (5 types de crédit UBA RDC).
- **Calcul financier** : validation des plafonds et du DSR, tableau
  d'amortissement (classique ou in fine), TEG, prime d'assurance.
- **Génération de documents** : export PDF de synthèse du dossier aux
  couleurs UBA.

## Installation locale

Prérequis : Python 3.11+.

```bash
cd uba-consumer-lending-app
python -m venv .venv
source .venv/bin/activate        # Windows : .venv\Scripts\activate
pip install -r requirements.txt
```

## Lancement local

```bash
streamlit run app.py
```

L'application est accessible sur http://localhost:8501.

Au premier lancement, la base SQLite `dossiers.db` est créée automatiquement
à la racine du projet et préchargée avec 3 dossiers fictifs de démonstration
(consultables via "Reprendre un dossier existant" sur l'écran d'accueil).

Pour repartir d'une base vide, supprimez simplement le fichier `dossiers.db`
et relancez l'application.

## Déploiement sur Render

Le fichier `render.yaml` à la racine du projet décrit le service Render :

1. Créez un nouveau **Blueprint** sur Render et pointez-le vers ce dépôt.
2. Render détecte `render.yaml` et configure automatiquement :
   - `buildCommand: pip install -r requirements.txt`
   - `startCommand: streamlit run app.py --server.port $PORT --server.address 0.0.0.0`
3. Déployez. Aucune variable d'environnement supplémentaire n'est requise.

**Important — persistance des données** : le plan gratuit de Render utilise
un système de fichiers éphémère. Le fichier `dossiers.db` sera réinitialisé
à chaque redéploiement ou redémarrage du service. Pour une utilisation en
production, montez un
[disque persistant Render](https://render.com/docs/disks) sur le répertoire
du projet, ou migrez `core/db.py` vers une base PostgreSQL managée.

## Brancher le vrai barème d'assurance

Le calcul de la prime d'assurance (`core/calculs.py`, fonction
`calculer_prime_assurance`) lit le fichier `bareme_assurance.csv` à la
racine du projet. Ce fichier contient actuellement des **valeurs
d'exemple**. Pour brancher le vrai barème du simulateur Excel :

1. Ouvrez `bareme_assurance.csv`.
2. Remplacez les lignes par les vraies valeurs, en conservant les colonnes :
   - `duree_mois` : durée du prêt en mois (le barème doit couvrir toutes les
     durées possibles, ou au moins quelques paliers — les durées
     intermédiaires sont interpolées linéairement) ;
   - `age_min`, `age_max` : bornes de la tranche d'âge de l'emprunteur ;
   - `taux_prime_pct` : taux de prime (en %) appliqué au capital emprunté
     pour toute la durée du prêt.
3. Aucune modification de code n'est nécessaire : le fichier est rechargé à
   chaque calcul.

Le calcul du TEG (`calculer_teg`) et de l'amortissement
(`generer_tableau_amortissement`) n'ont pas besoin d'être modifiés — ils
consomment directement le résultat de `calculer_prime_assurance`.

## Structure du projet

```
uba-consumer-lending-app/
├── app.py                          # Écran d'accueil (nouveau / reprendre un dossier)
├── pages/
│   ├── 1_saisie_dossier.py         # Module 1 — Identité employé et rémunération
│   ├── 2_verification_documentaire.py  # Module 2 — Checklist documentaire
│   ├── 3_calcul_financier.py       # Module 3 — Plafonds, DSR, amortissement, TEG, prime
│   └── 4_generation_documents.py   # Module 4 — Export PDF
├── core/
│   ├── db.py                       # Connexion SQLite + CRUD dossiers
│   ├── calculs.py                  # Amortissement, TEG, prime d'assurance, DSR
│   ├── checklist.py                # Règles documentaires par type de crédit
│   ├── pdf_export.py               # Génération du PDF de synthèse (reportlab)
│   └── theme.py                    # CSS et bandeau d'en-tête charte UBA
├── assets/logo_uba.png             # Placeholder — à remplacer par le vrai logo UBA
├── bareme_assurance.csv            # Barème de la prime d'assurance (valeurs d'exemple)
├── requirements.txt
├── render.yaml
└── dossiers.db                     # Créé automatiquement au premier lancement
```

## Règles métier implémentées

| Type de crédit | Plafond individuel | Durée max | Taux annuel | Remboursement |
|---|---|---|---|---|
| Prêt consommation | 30 000 USD | 48 mois | 5 % | Mensualités constantes |
| Prêt de rentrée scolaire | 1 mois de salaire brut | 12 mois | 3 % | Mensualités constantes |
| Prêt d'urgence | 1 mois de salaire brut, plafonné à 3 000 USD | 12 mois | 3 % | Mensualités constantes |
| Prêt automobile | 120 % du salaire annuel de base | 60 mois | 5 % | Mensualités constantes |
| Découvert revolving personnel | 50 % du salaire net mensuel, plafonné à 1 500 USD | 6 mois | 3 % | In fine (bullet) |

- Le DSR cumulé (mensualités existantes + nouvelle mensualité) ne doit pas
  dépasser 33,33 % du salaire net mensuel.
- Aucun frais de dossier n'est appliqué (`Fees: NIL`) : le TEG n'intègre que
  le taux nominal et le coût de la prime d'assurance.
- Le dépassement du plafond individuel ou du DSR bloque l'enregistrement des
  calculs et la génération du dossier (messages d'erreur affichés dans le
  module Calcul financier).

## Remplacer le logo

Remplacez `assets/logo_uba.png` par le logo officiel UBA RDC (format PNG,
fond transparent recommandé). Aucune modification de code n'est nécessaire.
