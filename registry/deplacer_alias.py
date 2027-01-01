# ===== deplacer_alias.py : changer de champion, puis revenir en arrière =====
# A lancer depuis la racine : python registry/deplacer_alias.py
import mlflow
from mlflow import MlflowClient

NOM = "prix-voiture-model"
mlflow.set_tracking_uri("sqlite:///mlflow.db")
client = MlflowClient()

# 1. Inscrire l'essai 2, un peu moins bon, comme nouvelle version
runs = mlflow.search_runs(experiment_names=["prix-voitures"],
                          filter_string="tags.mlflow.runName = 'essai-2'")
v = mlflow.register_model(f"runs:/{runs.iloc[0]['run_id']}/model", NOM)
print("Nouvelle version créée :", v.version)

# 2. Où pointe « champion » aujourd'hui ?
actuel = client.get_model_version_by_alias(NOM, "champion").version
print("Champion actuel : version", actuel)

# 3. Déplacer l'alias, puis le remettre sur la bonne version
client.set_registered_model_alias(NOM, "champion", v.version)
print("Après déplacement : champion -> version",
      client.get_model_version_by_alias(NOM, "champion").version)
client.set_registered_model_alias(NOM, "champion", actuel)
print("Après retour : champion -> version",
      client.get_model_version_by_alias(NOM, "champion").version)
