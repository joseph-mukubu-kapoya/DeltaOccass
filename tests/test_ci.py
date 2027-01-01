# ===== test_ci.py : tests automatiques de l'API, sans serveur =====
# A lancer depuis la racine, une fois api/model créé : pytest tests/test_ci.py -v
import os
import sys
from pathlib import Path

import pytest

API = Path(__file__).resolve().parent.parent / "api"
# app.py lit MODEL_URI à l'import : on lui indique le modèle exporté
os.environ["MODEL_URI"] = (API / "model").as_posix()
sys.path.insert(0, str(API))

from app import app  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

client = TestClient(app)

VOITURE = {"model": "Fiesta", "year": 2017, "transmission": "Manual",
           "mileage": 15000, "fuelType": "Petrol", "tax": 145,
           "mpg": 57.7, "engineSize": 1.0}


def prix(**changements):
    reponse = client.post("/predict", json=dict(VOITURE, **changements))
    assert reponse.status_code == 200
    return reponse.json()["prix"]


def test_health():
    reponse = client.get("/health")
    assert reponse.status_code == 200
    assert reponse.json() == {"status": "ok"}


def test_prix_realiste():
    # Dans les données, 90 % des Fiesta 2017 comparables valent entre 7 900 et 12 000 £
    assert 7900 < prix() < 12000


def test_voiture_ancienne_moins_chere():
    assert prix(year=2012, mileage=80000) < prix()


def test_mustang_plus_chere():
    assert prix(model="Mustang", engineSize=5.0, mpg=23.5) > prix()


@pytest.mark.parametrize("champ, valeur", [
    ("year", "abc"),         # texte au lieu d'un nombre
    ("year", 2060),          # année hors des données
    ("mileage", -5),         # kilométrage négatif
    ("model", "Clio"),       # pas une Ford
    ("fuelType", "Eau"),     # carburant inconnu
    ("engineSize", 0),       # cylindrée nulle
])
def test_donnee_invalide_refusee(champ, valeur):
    reponse = client.post("/predict", json=dict(VOITURE, **{champ: valeur}))
    assert reponse.status_code == 422
    assert reponse.json()["detail"][0]["loc"][-1] == champ


def test_champ_manquant_refuse():
    incomplete = {k: v for k, v in VOITURE.items() if k != "year"}
    assert client.post("/predict", json=incomplete).status_code == 422
