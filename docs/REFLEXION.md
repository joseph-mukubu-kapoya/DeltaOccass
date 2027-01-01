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

## Partie 3 : le suivi avec MLflow

**Quel est le meilleur modèle, et peut-on le prouver ?** Oui. `training/lire_runs.py` trie les runs de l'expérience `prix-voitures` par RMSE de validation croissant : l'essai 3 arrive en tête avec 1 254 £. Contrairement au F1 des TP, le RMSE est une erreur, donc le plus petit est le meilleur.

**Peut-on retrouver le modèle d'un essai précis ?** Oui. Chaque run garde ses paramètres, ses métriques et son modèle, encodage compris. Rien n'est écrasé.

**Un camarade peut-il refaire le même travail ?** Oui pour les résultats : données versionnées, `random_state` fixé, versions notées. Mais `mlflow.db` et `mlruns/` restent sur notre poste : il doit relancer les scripts pour obtenir ses propres runs.

## Partie 4 : le registry et l'API

**Comment désigner le modèle officiel ?** Avec l'alias `champion` : l'adresse `models:/prix-voiture-model@champion` mène toujours à la bonne version. `registry/deplacer_alias.py` montre qu'on change de champion, puis qu'on revient en arrière, sans toucher au code.

**Comment une application utilise-t-elle le modèle ?** Elle envoie une voiture en JSON à `POST /predict` et reçoit un prix. Elle n'a besoin ni de scikit-learn ni de MLflow.

**Que se passe-t-il quand le champion change ?** On déplace l'alias et on redémarre l'API. Les applications clientes ne changent pas.

**Pourquoi un pipeline plutôt que `get_dummies` comme dans les TP ?** L'encodage est enregistré avec le modèle. L'API envoie les données telles quelles et ne peut pas les encoder autrement qu'à l'entraînement.

**Pourquoi des bornes strictes dans l'API ?** Une année 2060 ou un modèle « Clio » donnerait un prix sans valeur. L'API répond 422 et indique le champ en cause.

## Partie 5 : Docker

**Pourquoi un service `enregistrement` ?** Au premier démarrage, le serveur MLflow est vide et l'API ne trouverait pas de champion. Ce service entraîne et inscrit le modèle, puis s'arrête. L'API attend qu'il ait fini : une seule commande suffit, même après un `git clone`. Aux démarrages suivants, il voit que le champion existe et ne fait rien.

**Pourquoi installer les bibliothèques avant de copier le code ?** Docker garde en cache les étapes inchangées. Modifier `app.py` ne relance pas l'installation.

**Pourquoi `http://mlflow:5000` et non `localhost` ?** Dans un conteneur, `localhost` désigne ce conteneur lui-même. Compose donne à chaque service une adresse qui porte son nom.

## Partie 6 : la CI/CD

**Pourquoi entraîner le modèle dans le pipeline ?** Le modèle est un fichier binaire de 47 Mo, absent de Git. Les données et `random_state` étant fixés, le pipeline le recrée à chaque fois.

**Pourquoi publier seulement depuis `develop` ?** Les branches `projet-*` contiennent du travail en cours. Elles sont testées, mais seule la version fusionnée est livrée.

**Pourquoi démarrer le conteneur avant de publier ?** Les tests vérifient le code, pas l'image. Une image à laquelle il manquerait le modèle passerait les tests et planterait au démarrage.

**Que fait le webhook ?** À chaque push, GitHub prévient Jenkins. ngrok est nécessaire parce que Jenkins tourne sur notre poste, que GitHub ne peut pas joindre.

## Partie 7 : Kubernetes

**Qu'apporte Kubernetes par rapport à Compose ?** Deux copies de l'API derrière une adresse unique, le remplacement automatique d'une copie perdue et des mises à jour sans coupure.

**Comment la coupure est-elle évitée ?** Avec `maxUnavailable: 0`, un ancien Pod ne s'arrête que lorsqu'un nouveau répond à `/health`. La pause `preStop` de 5 secondes laisse le temps au Service de ne plus lui envoyer de requêtes.

**Ce que nous avons vérifié sur Minikube :**

| Essai | Résultat |
|---|---|
| Passage de 1.0 à 2.0 pendant un envoi continu de requêtes | 133 réponses 200 sur 133 |
| Déploiement d'une image qui n'existe pas (9.9) | Les deux Pods en place continuent de répondre |
| `rollout undo` | Retour à l'image 2.0 |
| Suppression d'un Pod | Un remplaçant est créé aussitôt |

L'image 2.0 était la 1.0 sous un autre nom, comme au TP7 : l'essai porte sur le mécanisme de mise à jour, pas sur un nouveau modèle.
