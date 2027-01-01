# ===== lire_runs.py : comparer les runs et désigner le meilleur =====
# A lancer depuis la racine du projet : python training/lire_runs.py
import mlflow

mlflow.set_tracking_uri("sqlite:///mlflow.db")

# Le RMSE est une erreur : ASC (croissant) met le plus petit, donc le meilleur, en premier.
# filter_string écarte les runs sans rmse_cv (celui de train_autolog.py par exemple)
runs = mlflow.search_runs(
    experiment_names=["prix-voitures"],
    filter_string="metrics.rmse_cv > 0",
    order_by=["metrics.rmse_cv ASC"])

colonnes = ["tags.mlflow.runName", "params.algorithme", "params.max_depth",
            "metrics.rmse_cv", "metrics.mae", "metrics.rmse", "metrics.r2"]
print(runs[colonnes].round(3).to_string(index=False))

meilleur = runs.iloc[0]
print()
print("Meilleur run :", meilleur["tags.mlflow.runName"],
      "| id :", meilleur["run_id"][:8], "...")
