# ===== test_api.py : essayer une API déjà lancée, et lire les réponses =====
#   python tests/test_api.py [adresse]   (par défaut http://localhost:8000)
import sys

import requests

VOITURE = {"model": "Fiesta", "year": 2017, "transmission": "Manual",
           "mileage": 15000, "fuelType": "Petrol", "tax": 145,
           "mpg": 57.7, "engineSize": 1.0}


def main(url):
    print("GET /health ->", requests.get(url + "/health", timeout=10).json())

    r = requests.post(url + "/predict", json=VOITURE, timeout=10)
    print("POST /predict (Fiesta 2017) ->", r.status_code, r.json())

    ancienne = dict(VOITURE, year=2012, mileage=80000)
    r = requests.post(url + "/predict", json=ancienne, timeout=10)
    print("POST /predict (Fiesta 2012) ->", r.status_code, r.json())

    # Erreur volontaire : l'année est du texte
    r = requests.post(url + "/predict", json=dict(VOITURE, year="abc"), timeout=10)
    print("POST /predict (year='abc') ->", r.status_code)
    print("Message :", r.json()["detail"][0]["msg"])


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000")
