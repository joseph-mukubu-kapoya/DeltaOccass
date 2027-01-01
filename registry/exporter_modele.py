# ===== exporter_modele.py : copier le champion dans api/model =====
# Ce dossier sera placé dans l'image Docker : l'API n'aura pas besoin du Registry.
# A lancer depuis la racine : python registry/exporter_modele.py
import shutil

import mlflow
import mlflow.sklearn

mlflow.set_tracking_uri("sqlite:///mlflow.db")
modele = mlflow.sklearn.load_model("models:/prix-voiture-model@champion")

# save_model refuse d'écrire dans un dossier non vide : on retire l'ancien export
shutil.rmtree("api/model", ignore_errors=True)
mlflow.sklearn.save_model(modele, "api/model", serialization_format="cloudpickle")
print("Champion exporté dans api/model/")
