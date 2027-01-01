# ===== prepare_data.py : nettoyer le jeu de données Ford =====
# Entrée : data/ford.csv (Kaggle, « 100,000 UK Used Car Data set »)
# Sortie : data/ford_clean.csv, lu par tous les scripts du projet
# A lancer depuis la racine du projet : python data/prepare_data.py
import pandas as pd

df = pd.read_csv("data/ford.csv")
print("Lignes au départ :", len(df))

# 1. Les textes commencent par un espace (" Fiesta") : on le retire
for colonne in ["model", "transmission", "fuelType"]:
    df[colonne] = df[colonne].str.strip()

# 2. Doublons exacts : la même ligne pourrait se retrouver dans le train ET le test
df = df.drop_duplicates()
print("Après suppression des doublons :", len(df))

# 3. Année impossible (2060) : le jeu de données s'arrête en 2020
df = df[df["year"] <= 2020]
print("Après suppression des années impossibles :", len(df))

# 4. Cylindrée à 0 sur des moteurs thermiques : valeur non renseignée
df = df[df["engineSize"] > 0]
print("Après suppression des cylindrées nulles :", len(df))

# lineterminator : même fichier sous Windows et sous Linux
df.to_csv("data/ford_clean.csv", index=False, lineterminator="\n")
print("Fichier créé : data/ford_clean.csv", df.shape)
