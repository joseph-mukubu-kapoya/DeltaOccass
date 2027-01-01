# ===== enregistrer_local.py : inscrire un champion dans mlflow.db, sans serveur =====
# Raccourci pour démarrer vite après un git clone, sans relancer les trois essais :
#   python registry/enregistrer_local.py
from enregistrer_modele import enregistrer

enregistrer("sqlite:///mlflow.db")
