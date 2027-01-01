# ===== charger_modele.py : recharger le modèle d'un run précis =====
# A lancer depuis la racine : python registry/charger_modele.py [nom-du-run]
import sys

import mlflow
import mlflow.sklearn
import pandas as pd

nom = sys.argv[1] if len(sys.argv) > 1 else "essai-1"
mlflow.set_tracking_uri("sqlite:///mlflow.db")
runs = mlflow.search_runs(experiment_names=["prix-voitures"],
                          filter_string=f"tags.mlflow.runName = '{nom}'")
if runs.empty:
    sys.exit(f"Aucun run nommé {nom} : lancez training/train_mlflow.py")

# "runs:/<id>/model" : le modèle conservé dans ce run
modele = mlflow.sklearn.load_model(f"runs:/{runs.iloc[0]['run_id']}/model")
print("Run :", nom, "| modèle :", type(modele.named_steps["modele"]).__name__)

voiture = pd.DataFrame([{
    "model": "Fiesta", "year": 2017, "transmission": "Manual", "mileage": 15000,
    "fuelType": "Petrol", "tax": 145, "mpg": 57.7, "engineSize": 1.0}])
print("Prix estimé :", round(modele.predict(voiture)[0]), "£")
