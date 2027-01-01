# ===== register_model.py : inscrire le meilleur run dans le Registry =====
# A lancer depuis la racine, après training/train_mlflow.py :
#   python registry/register_model.py
import mlflow
from mlflow import MlflowClient

NOM = "prix-voiture-model"
mlflow.set_tracking_uri("sqlite:///mlflow.db")

# 1. Retrouver le meilleur run : le plus petit RMSE de validation
runs = mlflow.search_runs(
    experiment_names=["prix-voitures"],
    filter_string="metrics.rmse_cv > 0",
    order_by=["metrics.rmse_cv ASC"])
meilleur = runs.iloc[0]
run_id = meilleur["run_id"]
print("Meilleur run :", meilleur["tags.mlflow.runName"], "| id :", run_id[:8], "...")

# 2. Inscrire son modèle dans le catalogue (crée une nouvelle version)
resultat = mlflow.register_model(f"runs:/{run_id}/model", NOM)
print("Modèle enregistré :", NOM, "| version", resultat.version)

# 3. Poser l'alias « champion » sur cette version
MlflowClient().set_registered_model_alias(NOM, "champion", resultat.version)
print("Alias 'champion' -> version", resultat.version)
