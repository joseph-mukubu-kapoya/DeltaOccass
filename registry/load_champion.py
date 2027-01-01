# ===== load_champion.py : charger le champion par son alias =====
# A lancer depuis la racine : python registry/load_champion.py
import mlflow
import mlflow.sklearn
import pandas as pd

mlflow.set_tracking_uri("sqlite:///mlflow.db")

# On ne connaît ni la version ni le run : l'alias suffit
modele = mlflow.sklearn.load_model("models:/prix-voiture-model@champion")
print("Modèle chargé :", type(modele.named_steps["modele"]).__name__)
print("Variables attendues :", list(modele.feature_names_in_))

voiture = pd.DataFrame([{
    "model": "Fiesta", "year": 2017, "transmission": "Manual", "mileage": 15000,
    "fuelType": "Petrol", "tax": 145, "mpg": 57.7, "engineSize": 1.0}])
print("Prix estimé :", round(modele.predict(voiture)[0]), "£")
