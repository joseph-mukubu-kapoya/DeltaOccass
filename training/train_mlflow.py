# ===== train_mlflow.py : lancer les trois essais et les suivre dans MLflow =====
# A lancer depuis la racine du projet : python training/train_mlflow.py
import mlflow
import mlflow.sklearn
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score, root_mean_squared_error
from sklearn.model_selection import KFold, cross_val_score, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

# ===== 1. Charger et découper les données (comme dans le notebook) =====
df = pd.read_csv("data/ford_clean.csv")
X = df.drop(columns=["price"])
y = df["price"]
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42)
PLIS = KFold(n_splits=5, shuffle=True, random_state=42)


# ===== 2. Construire le pipeline : encodage des textes + modèle =====
def construire(regresseur):
    encodage = ColumnTransformer(
        [("categories", OneHotEncoder(handle_unknown="ignore"),
          ["model", "transmission", "fuelType"])],
        remainder="passthrough")
    return Pipeline([("encodage", encodage), ("modele", regresseur)])


# ===== 3. Lancer UN essai et l'enregistrer dans MLflow =====
def lancer_essai(nom, regresseur, parametres):
    with mlflow.start_run(run_name=nom):
        modele = construire(regresseur)

        # RMSE de validation croisée, sur le train seul : sert à choisir le modèle
        rmse_cv = -cross_val_score(
            modele, X_train, y_train, cv=PLIS, n_jobs=5,
            scoring="neg_root_mean_squared_error").mean()

        modele.fit(X_train, y_train)
        pred = modele.predict(X_test)

        # --- Paramètres : les réglages de cet essai ---
        mlflow.log_param("algorithme", type(regresseur).__name__)
        mlflow.log_params(parametres)
        mlflow.log_param("features", ",".join(X.columns))

        # --- Métriques : les résultats de cet essai ---
        mlflow.log_metric("rmse_cv", rmse_cv)
        mlflow.log_metric("mae", mean_absolute_error(y_test, pred))
        mlflow.log_metric("rmse", root_mean_squared_error(y_test, pred))
        mlflow.log_metric("r2", r2_score(y_test, pred))

        # --- Artifact : le modèle, avec son encodage ---
        mlflow.sklearn.log_model(modele, name="model",
                                 serialization_format="cloudpickle")
        print(f"{nom} -> RMSE validation : {rmse_cv:.0f} "
              f"| MAE test : {mean_absolute_error(y_test, pred):.0f} "
              f"| R2 test : {r2_score(y_test, pred):.3f}")


# ===== 4. Programme principal =====
if __name__ == "__main__":
    mlflow.set_tracking_uri("sqlite:///mlflow.db")
    mlflow.set_experiment("prix-voitures")

    # Essai 1 : régression linéaire, le point de comparaison
    lancer_essai("essai-1", LinearRegression(), {})

    # Essai 2 : forêt peu profonde
    p = {"n_estimators": 100, "max_depth": 10, "min_samples_leaf": 1}
    lancer_essai("essai-2", RandomForestRegressor(**p, random_state=42, n_jobs=4), p)

    # Essai 3 : forêt plus profonde, au moins 2 voitures par feuille
    p = {"n_estimators": 100, "max_depth": 20, "min_samples_leaf": 2}
    lancer_essai("essai-3", RandomForestRegressor(**p, random_state=42, n_jobs=4), p)
