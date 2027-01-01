# ===== train_autolog.py : le suivi automatique de MLflow =====
# A lancer depuis la racine du projet : python training/train_autolog.py
import mlflow
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

df = pd.read_csv("data/ford_clean.csv")
X_train, X_test, y_train, y_test = train_test_split(
    df.drop(columns=["price"]), df["price"], test_size=0.2, random_state=42)

mlflow.set_tracking_uri("sqlite:///mlflow.db")
mlflow.set_experiment("prix-voitures")

# MLflow note seul les paramètres, des métriques d'entraînement et le modèle
mlflow.sklearn.autolog(serialization_format="cloudpickle")

with mlflow.start_run(run_name="essai-auto"):
    modele = Pipeline([
        ("encodage", ColumnTransformer(
            [("categories", OneHotEncoder(handle_unknown="ignore"),
              ["model", "transmission", "fuelType"])],
            remainder="passthrough")),
        ("modele", RandomForestRegressor(
            n_estimators=50, max_depth=10, random_state=42, n_jobs=4))])
    modele.fit(X_train, y_train)  # l'enregistrement se déclenche ici
    # Pour une régression, score() renvoie le R²
    print("R2 test :", round(modele.score(X_test, y_test), 3))
