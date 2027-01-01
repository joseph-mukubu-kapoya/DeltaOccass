# DeltaOccass : prédire le prix d'une voiture d'occasion

Projet du module MLOps, École Polytechnique de Sousse, 2026-2027.
Binôme : Joseph Mukubu Kapoya et Adem Boukadi.

À partir des caractéristiques d'une Ford d'occasion (modèle, année, kilométrage…), l'API estime son prix en livres sterling. Les données viennent du jeu Kaggle « 100,000 UK Used Car Data set ».

## La chaîne

```mermaid
flowchart LR
    A[data/<br>ford.csv nettoyé] --> B[training/<br>essais suivis par MLflow]
    B --> C[registry/<br>prix-voiture-model<br>alias champion]
    C --> D[api/<br>FastAPI<br>/health et /predict]
    D --> E[docker/<br>image et Compose]
    E --> F[GHCR<br>image publiée]
    F --> G[k8s/<br>2 réplicas]
    H[git push] --> I[CI/CD<br>GitHub Actions et Jenkins]
    I -->|entraîne, teste, construit| F
```

## Le modèle

| Essai | RMSE validation | MAE test | RMSE test | R² test |
|---|---|---|---|---|
| Régression linéaire | 1 948 £ | 1 389 £ | 1 877 £ | 0,838 |
| Random Forest, profondeur 10 | 1 334 £ | 898 £ | 1 240 £ | 0,930 |
| **Random Forest, profondeur 20** | **1 254 £** | **831 £** | **1 166 £** | **0,938** |

Le choix est expliqué dans [docs/REFLEXION.md](docs/REFLEXION.md).

## Installation

Il faut Python 3.11. Toutes les commandes se lancent depuis la racine du projet.

```powershell
py -3.11 -m venv venv
.\venv\Scripts\Activate.ps1
pip install pandas==3.0.5 scikit-learn==1.9.1 mlflow==3.17.1 jupyter matplotlib
python data/prepare_data.py
```

Le notebook `notebooks/prix_voiture_model.ipynb` contient l'exploration et la comparaison des essais.

## Suivre les essais avec MLflow

```powershell
python training/train_mlflow.py   # lance les trois essais
python training/lire_runs.py      # les compare et affiche le meilleur
mlflow ui                         # interface : http://localhost:5000
```

## Organisation du dépôt

| Dossier | Contenu |
|---|---|
| `data/` | Données brutes, nettoyage et données nettoyées |
| `notebooks/` | Exploration et premier modèle |
| `training/` | Essais suivis par MLflow et comparaison des runs |
| `docs/` | Réflexion sur les choix du projet |

## Branches

`develop` contient la dernière version. Chaque partie a sa branche, fusionnée dans `develop` : `projet-modele`, `projet-git`, `projet-mlflow`, `projet-api`, `projet-docker`, `projet-cicd`, `projet-k8s`.
