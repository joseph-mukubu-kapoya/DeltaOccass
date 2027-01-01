# ===== entrainer_ci.py : entraîner le modèle dans la CI, sans serveur MLflow =====
# A lancer depuis la racine du projet : python ci/entrainer_ci.py
import shutil

import mlflow.sklearn
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

df = pd.read_csv("data/ford_clean.csv")
X, y = df.drop(columns=["price"]), df["price"]

# Réglages de l'essai 3, le meilleur. random_state=42 : même résultat à chaque fois
modele = Pipeline([
    ("encodage", ColumnTransformer(
        [("categories", OneHotEncoder(handle_unknown="ignore"),
          ["model", "transmission", "fuelType"])],
        remainder="passthrough")),
    ("modele", RandomForestRegressor(
        n_estimators=100, max_depth=20, min_samples_leaf=2,
        random_state=42, n_jobs=4))])
modele.fit(X, y)

# save_model refuse un dossier non vide : on retire l'ancien (utile pour Jenkins)
shutil.rmtree("api/model", ignore_errors=True)
mlflow.sklearn.save_model(modele, "api/model", serialization_format="cloudpickle")
print("Modèle entraîné et écrit dans api/model/")
