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
pip install -r requirements.txt -r requirements-dev.txt jupyter matplotlib
python data/prepare_data.py
```

Le notebook `notebooks/prix_voiture_model.ipynb` contient l'exploration et la comparaison des essais.

## Suivre les essais avec MLflow

```powershell
python training/train_mlflow.py   # lance les trois essais
python training/lire_runs.py      # les compare et affiche le meilleur
mlflow ui                         # interface : http://localhost:5000
```

## Registry et API

```powershell
python registry/register_model.py    # inscrit le meilleur run, alias champion
python registry/exporter_modele.py   # copie le champion dans api/model
pytest tests/test_ci.py -v           # tests automatiques, sans serveur
uvicorn app:app --app-dir api --port 8000
python tests/test_api.py             # dans un second terminal
```

Sans relancer les trois essais, `python registry/enregistrer_local.py` remplace `register_model.py`.

La page http://localhost:8000/docs permet d'essayer l'API. Exemple de requête `POST /predict` :

```json
{"model": "Fiesta", "year": 2017, "transmission": "Manual", "mileage": 15000,
 "fuelType": "Petrol", "tax": 145, "mpg": 57.7, "engineSize": 1.0}
```

Réponse :

```json
{"prix": 11179, "devise": "GBP", "message": "Prix estimé : 11179 £"}
```

Une donnée invalide (année 2060, modèle inconnu, kilométrage négatif) est refusée avec le code 422.

## Tout démarrer avec Docker

```powershell
docker compose -f docker/docker-compose.yml up -d --build
```

Cette commande démarre MLflow (http://localhost:5000), y inscrit le champion au premier lancement, puis démarre l'API (http://localhost:8000/docs). Les ports 5000 et 8000 doivent être libres.

```powershell
python tests/test_api.py                               # essayer l'API
docker compose -f docker/docker-compose.yml logs api   # lire ses messages
docker compose -f docker/docker-compose.yml down       # arrêter, en gardant les données
```

Ce champion est entraîné sur toutes les données, celui de `register_model.py` sur 80 % : les prix diffèrent donc un peu (11 350 £ au lieu de 11 179 £ pour l'exemple).

## CI/CD

À chaque push sur `develop` ou `projet-*`, [GitHub Actions](.github/workflows/ci.yml) installe les bibliothèques, entraîne le modèle, lance les tests, construit l'image et vérifie que le conteneur répond. Depuis `develop` seulement, l'image est publiée :

```powershell
docker pull ghcr.io/joseph-mukubu-kapoya/prix-voiture-api:latest
docker run --rm -p 8000:8000 ghcr.io/joseph-mukubu-kapoya/prix-voiture-api:latest
```

Si le paquet est privé, il faut d'abord `docker login ghcr.io`.

### Jenkins et son webhook

Le [Jenkinsfile](Jenkinsfile) reprend les mêmes étapes.

1. Démarrer le serveur : `docker compose -f jenkins/docker-compose.yml up -d --build`, puis ouvrir http://localhost:8081. Le mot de passe initial s'affiche avec `docker exec jenkins-prix-voiture cat /var/jenkins_home/secrets/initialAdminPassword`. Les plugins sont déjà dans l'image : choisir « Select plugins to install », puis « None ».
2. Dans *Manage Jenkins > Credentials*, ajouter un identifiant « Username with password » d'ID `github-pat` : le compte GitHub propriétaire du dépôt et un jeton avec les droits `repo` et `write:packages`. Le jeton n'est écrit nulle part ailleurs.
3. Créer un job *Multibranch Pipeline* nommé `prix-voiture-api`, source GitHub, filtre de branches `develop projet-*`.
4. Ouvrir un tunnel : `ngrok http 8081`.
5. Sur GitHub, *Settings > Webhooks > Add webhook* : adresse `https://<adresse-ngrok>/github-webhook/` (avec la barre finale), type `application/json`, événement « push ».

Fermer ngrok après usage : il rend Jenkins visible depuis Internet.

## Kubernetes

Il faut Minikube, et l'image construite avec le modèle :

```powershell
python ci/entrainer_ci.py
docker build -f docker/Dockerfile -t prix-voiture-api:1.0 .
minikube start --driver=docker --cpus=2 --memory=2200
minikube image load prix-voiture-api:1.0
kubectl create namespace prix-voiture
kubectl apply -f k8s/
kubectl rollout status deployment/prix-voiture-api -n prix-voiture
minikube service prix-voiture-api -n prix-voiture --url   # laisser ouvert, puis tester l'adresse affichée
```

Mise à jour sans coupure, puis retour arrière :

```powershell
docker tag prix-voiture-api:1.0 prix-voiture-api:2.0
minikube image load prix-voiture-api:2.0
kubectl set image deployment/prix-voiture-api api=prix-voiture-api:2.0 -n prix-voiture
kubectl rollout status deployment/prix-voiture-api -n prix-voiture
kubectl rollout undo deployment/prix-voiture-api -n prix-voiture
```

Si `kubectl` répond `x509: certificate signed by unknown authority`, l'antivirus intercepte peut-être la connexion. Avec Avast, ajouter `https://127.0.0.1` aux exceptions du bouclier web, puis relancer `minikube start`.

## Organisation du dépôt

| Dossier | Contenu |
|---|---|
| `data/` | Données brutes, nettoyage et données nettoyées |
| `notebooks/` | Exploration et premier modèle |
| `training/` | Essais suivis par MLflow et comparaison des runs |
| `registry/` | Inscription, chargement et export du modèle champion |
| `api/` | API FastAPI |
| `tests/` | Tests de l'API |
| `docker/` | Image de l'API et Docker Compose |
| `ci/` | Entraînement dans la CI |
| `.github/workflows/` | Pipeline GitHub Actions |
| `jenkins/` | Serveur Jenkins (image et plugins) |
| `k8s/` | Manifestes Kubernetes |
| `docs/` | Réflexion sur les choix du projet |

## Branches

`develop` contient la dernière version. Chaque partie a sa branche, fusionnée dans `develop` : `projet-modele`, `projet-git`, `projet-mlflow`, `projet-api`, `projet-docker`, `projet-cicd`, `projet-k8s`.
