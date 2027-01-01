# ===== app.py : l'API qui estime le prix d'une Ford d'occasion =====
# A lancer depuis la racine : uvicorn app:app --app-dir api --port 8000
import os
from typing import Literal

import mlflow
import mlflow.sklearn
import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI(title="API Prix voiture")

# ===== 1. Configuration : lue dans les variables d'environnement =====
TRACKING_URI = os.getenv("MLFLOW_TRACKING_URI", "sqlite:///mlflow.db")
MODEL_URI = os.getenv("MODEL_URI", "models:/prix-voiture-model@champion")

# ===== 2. Charger le champion UNE SEULE FOIS, au démarrage =====
mlflow.set_tracking_uri(TRACKING_URI)
model = mlflow.sklearn.load_model(MODEL_URI)
print(f"Modèle chargé depuis : {MODEL_URI}")


# ===== 3. Décrire les données attendues (validées par Pydantic) =====
# Les bornes suivent les données d'entraînement : hors de ces limites,
# le modèle répondrait au hasard, donc l'API refuse (code 422).
class Voiture(BaseModel):
    model: Literal[
        "B-MAX", "C-MAX", "EcoSport", "Edge", "Escort", "Fiesta", "Focus",
        "Fusion", "Galaxy", "Grand C-MAX", "Grand Tourneo Connect", "KA", "Ka+",
        "Kuga", "Mondeo", "Mustang", "Puma", "Ranger", "S-MAX", "Streetka",
        "Tourneo Connect", "Tourneo Custom", "Transit Tourneo"]
    year: int = Field(ge=1996, le=2020)
    transmission: Literal["Manual", "Automatic", "Semi-Auto"]
    mileage: int = Field(ge=0, le=200000, description="Distance en miles")
    fuelType: Literal["Petrol", "Diesel", "Hybrid", "Electric", "Other"]
    tax: int = Field(ge=0, le=600, description="Taxe annuelle en livres")
    mpg: float = Field(gt=0, le=210, description="Miles par gallon")
    engineSize: float = Field(gt=0, le=5, description="Cylindrée en litres")

    model_config = {"json_schema_extra": {"examples": [{
        "model": "Fiesta", "year": 2017, "transmission": "Manual",
        "mileage": 15000, "fuelType": "Petrol", "tax": 145,
        "mpg": 57.7, "engineSize": 1.0}]}}


# ===== 4. Route /health : l'API est-elle en vie ? =====
@app.get("/health")
def health():
    return {"status": "ok"}


# ===== 5. Route /predict : recevoir une voiture, renvoyer son prix =====
@app.post("/predict")
def predict(voiture: Voiture):
    # Le pipeline contient l'encodage : on lui donne les données telles quelles
    ligne = pd.DataFrame([voiture.model_dump()])
    prix = round(float(model.predict(ligne)[0]))
    return {"prix": prix, "devise": "GBP",
            "message": f"Prix estimé : {prix} £"}
