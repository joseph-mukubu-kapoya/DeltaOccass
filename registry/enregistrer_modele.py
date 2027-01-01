# ===== enregistrer_modele.py : entraîner et inscrire le champion sur un serveur MLflow =====
# Utilisé par Docker Compose au premier démarrage. A la main, depuis la racine :
#   python registry/enregistrer_modele.py
import os

import mlflow
import mlflow.sklearn
import pandas as pd
from mlflow import MlflowClient
from mlflow.exceptions import MlflowException
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

NOM = "prix-voiture-model"


def champion_existe(client):
    try:
        client.get_model_version_by_alias(NOM, "champion")
        return True
    except MlflowException as erreur:
        # Seul « introuvable » veut dire « pas encore de champion » ;
        # toute autre erreur (réseau, serveur) doit rester visible
        if erreur.error_code in ("RESOURCE_DOES_NOT_EXIST", "INVALID_PARAMETER_VALUE"):
            return False
        raise


def enregistrer(tracking_uri):
    mlflow.set_tracking_uri(tracking_uri)
    client = MlflowClient()

    # Au redémarrage, le volume contient déjà le champion : rien à refaire
    if champion_existe(client):
        print("Le champion existe déjà : rien à faire")
        return

    mlflow.set_experiment("prix-voitures-docker")
    df = pd.read_csv("data/ford_clean.csv")
    X, y = df.drop(columns=["price"]), df["price"]

    # Réglages de l'essai 3, le meilleur ; entraîné cette fois sur toutes les données
    parametres = {"n_estimators": 100, "max_depth": 20, "min_samples_leaf": 2}
    modele = Pipeline([
        ("encodage", ColumnTransformer(
            [("categories", OneHotEncoder(handle_unknown="ignore"),
              ["model", "transmission", "fuelType"])],
            remainder="passthrough")),
        ("modele", RandomForestRegressor(**parametres, random_state=42, n_jobs=4))])
    modele.fit(X, y)

    with mlflow.start_run(run_name="champion"):
        mlflow.log_params(parametres)
        info = mlflow.sklearn.log_model(
            modele, name="model", registered_model_name=NOM,
            serialization_format="cloudpickle")

    version = info.registered_model_version
    client.set_registered_model_alias(NOM, "champion", version)
    print(f"Version {version} de {NOM} enregistrée avec l'alias champion")


if __name__ == "__main__":
    enregistrer(os.getenv("MLFLOW_TRACKING_URI", "http://localhost:5000"))
