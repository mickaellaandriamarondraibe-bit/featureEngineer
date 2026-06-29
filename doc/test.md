# Guide de test du projet (étape par étape)

Ce guide explique comment tester tout le projet depuis le début.
Suis les étapes dans l'ordre.

## 1. Télécharger des images d'exemple

Il faut des photos de feuilles de maïs : des **saines** et des **malades**.

- Prends **6 images** environ (par exemple 3 saines et 3 malades).
- Tu peux les chercher sur Google Images en tapant :
  - "healthy corn leaf" (feuille de maïs saine)
  - "corn leaf rust" ou "maize polysora rust" (feuille avec la rouille)
- Enregistre les images en `.jpg`, `.jpeg` ou `.png`.

## 2. Ranger les images dans les bons dossiers

Dans le dossier `src/`, mets :

- les feuilles **saines** dans le dossier `src/saine/`
- les feuilles **malades** dans le dossier `src/malade/`

Exemple de rangement :

```
src/
  saine/
    feuille1.jpg
    feuille2.jpg
    feuille3.jpg
  malade/
    rouille1.jpg
    rouille2.jpg
    rouille3.jpg
```

> Le programme lit automatiquement tout ce qui est dans ces deux dossiers.
> Plus tu mets d'images, meilleurs seront les résultats.

## 3. Installer les outils nécessaires

Ouvre un terminal dans le dossier du projet et lance :

```
../venv/bin/python -m pip install opencv-python
../venv/bin/python -m pip install scikit-image
../venv/bin/python -m pip install scikit-learn
../venv/bin/python -m pip install pandas
```

(À faire une seule fois.)

## 4. Partie 1 — Transformer les images en nombres

Cette étape regarde chaque image et calcule ses caractéristiques
(pourcentage de rouille, rugosité, etc.).

```
cd src
../venv/bin/python caracteristique.py
```

Résultat : un tableau s'affiche, et un fichier **`features_mais.csv`** est créé
dans `src/`. C'est ce fichier qui contient les nombres de toutes tes images.

Vérifie que le fichier existe et qu'il contient bien une ligne par image.

## 5. Partie 2 — Trouver le meilleur seuil

```
cd src
../venv/bin/python partie2.py
```

Résultat attendu (les chiffres dépendent de tes images) :

```
pct_rouille    : seuil = 0.0230 , purete = 0.75
rugosite       : seuil = 0.0067 , purete = 1.0
votre_variable : seuil = 6.2422 , purete = 1.0
```

Plus la valeur "purete" est proche de **1.0**, mieux la caractéristique sépare
les feuilles saines des malades.

## 6. Partie 3 — Arbres et forêts, et comparaison

```
cd src
../venv/bin/python partie3.py
```

Résultat attendu :

```
Test reel          : [1]
Arbre Max-Minority : [1]
Foret Max-Minority : [1]
Arbre Sklearn Gini : [1]
Foret Sklearn Gini : [1]

Arbre Max-Minority -> accuracy = 1.0 , precision = 1.0 , recall = 1.0
Foret Max-Minority -> accuracy = 1.0 , precision = 1.0 , recall = 1.0
Arbre Sklearn Gini -> accuracy = 1.0 , precision = 1.0 , recall = 1.0
Foret Sklearn Gini -> accuracy = 1.0 , precision = 1.0 , recall = 1.0
```

Chaque modèle reçoit une note (entre 0 et 1, plus c'est proche de 1 mieux c'est).

## 7. Vérifier que tout marche

Tout est bon si :

- le fichier `features_mais.csv` a été créé (étape 4),
- la Partie 2 affiche un seuil et une pureté pour chaque caractéristique (étape 5),
- la Partie 3 affiche les prédictions et les notes des 4 modèles (étape 6).

## Remarques utiles

- Si une commande dit "No module named ...", c'est qu'il manque un outil :
  refais l'étape 3.
- Si tu n'as que **6 images**, le test ne porte que sur 1 ou 2 images : les notes
  seront souvent à 1.0. C'est normal. Pour des résultats fiables, ajoute beaucoup
  plus de photos dans `saine/` et `malade/`, puis relance à partir de l'étape 4.
- L'ordre est important : il faut **toujours** lancer la Partie 1 en premier
  (elle crée le fichier `features_mais.csv` dont les Parties 2 et 3 ont besoin).
