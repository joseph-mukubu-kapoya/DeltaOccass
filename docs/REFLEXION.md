# Réflexion sur le projet « prix d'une voiture d'occasion »

## Partie 1 : le modèle

### Le problème

Prédire le prix d'une Ford d'occasion, en livres sterling, à partir de huit informations : modèle, année, boîte de vitesses, kilométrage (en miles), carburant, taxe, consommation (mpg) et cylindrée. La réponse est un nombre : c'est une régression.

### Les données

Le fichier `ford.csv` (Kaggle, « 100,000 UK Used Car Data set ») contient 17 965 annonces. Après nettoyage, il en reste 17 759.

| Problème trouvé | Lignes retirées | Pourquoi |
|---|---|---|
| Doublons exacts | 154 | La même ligne pourrait se retrouver dans le train et dans le test |
| Année 2060 | 1 | Valeur impossible |
| Cylindrée à 0 sur un moteur thermique | 51 | Valeur non renseignée |

Les noms de modèles commençaient aussi par un espace, que nous avons retiré.

### Les trois essais

Même découpage pour tous : 80 % train, 20 % test, `random_state=42`.

| Essai | RMSE validation | MAE test | RMSE test | R² test |
|---|---|---|---|---|
| 1. Régression linéaire | 1 948 £ | 1 389 £ | 1 877 £ | 0,838 |
| 2. Random Forest, 100 arbres, profondeur 10 | 1 334 £ | 898 £ | 1 240 £ | 0,930 |
| **3. Random Forest, 100 arbres, profondeur 20, 2 voitures minimum par feuille** | **1 254 £** | **831 £** | **1 166 £** | **0,938** |

### Pourquoi ces métriques

- **MAE** : l'erreur moyenne en livres, la plus simple à expliquer.
- **RMSE** : elle pénalise les grosses erreurs, les plus gênantes pour un vendeur. C'est notre critère de choix.
- **R²** : la part des variations de prix que le modèle explique.

Le choix se fait sur le RMSE de validation croisée, calculé sur le train seul. Le test n'a pas servi à choisir.

### Pourquoi l'essai 3

Son erreur de validation est la plus faible. La régression linéaire suppose que chaque année ajoute toujours le même montant, alors que la décote ralentit avec l'âge. La forêt n'a pas cette contrainte.

Nous avons aussi essayé une forêt de profondeur 20 sans minimum par feuille : elle est un peu moins bonne (1 274 £ en validation) et pèse environ 90 Mo au lieu de 47.

### Limites

- Les données s'arrêtent en 2020 : le modèle donne des prix de cette époque, pas d'aujourd'hui.
- Il ne connaît que les Ford vendues au Royaume-Uni.
- En dessous de 5 000 £, l'erreur moyenne atteint 33 % du prix, contre environ 7 % sur l'ensemble du test. Ces voitures sont rares dans les données.
- Certains modèles n'apparaissent qu'une fois (Ranger, Escort) : leur prix prédit est peu fiable.
