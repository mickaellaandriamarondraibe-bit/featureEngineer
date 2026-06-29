# Partie 3 : Construire un "robot qui devine" (arbre et forêt)

## L'idée en une phrase

On veut un programme qui regarde les nombres d'une feuille de maïs et **devine**
tout seul si elle est saine ou malade.
On va le faire de deux façons : à la main (notre code), puis avec une boîte à
outils toute prête (**scikit-learn**), et on compare.

## Quelques mots à connaître

- **Arbre de décision** : une suite de questions "oui / non" pour deviner une
  réponse. Comme un jeu de "qui est-ce ?".
  Exemple : "La rugosité est-elle plus petite que 0.006 ? Si oui → malade, si
  non → saine."
- **Forêt (Random Forest)** : plusieurs arbres qui votent. Chaque arbre donne sa
  réponse, et on garde la réponse la plus choisie. Comme demander l'avis à
  plusieurs personnes au lieu d'une seule.
- **Entraînement (train)** : on montre au programme des feuilles dont on connaît
  déjà la réponse, pour qu'il apprenne.
- **Test** : on lui montre des feuilles qu'il n'a jamais vues, pour vérifier s'il
  devine bien.
- **scikit-learn** : une boîte à outils Python toute prête qui sait déjà faire des
  arbres et des forêts.

## Avant de lancer : installer la boîte à outils

```
../venv/bin/python -m pip install scikit-learn
```

## Comment lancer le programme

```
cd src
../venv/bin/python partie3.py
```

## 1. L'arbre de décision fait "à la main"

La fonction `build_tree` construit l'arbre. Elle réutilise le "meilleur seuil"
de la Partie 2 pour choisir les bonnes questions.

Comment elle réfléchit :

1. **Quand est-ce qu'on s'arrête ?** Si le paquet ne contient qu'une seule sorte
   de feuille (que des saines OU que des malades), pas besoin de poser plus de
   questions : on donne la réponse. On s'arrête aussi si l'arbre devient trop
   profond (trop de questions).
2. Sinon, on cherche la **meilleure question** (la meilleure caractéristique avec
   son meilleur seuil, comme en Partie 2).
3. Cette question coupe les feuilles en deux paquets : "gauche" et "droite".
4. On recommence la même chose sur chaque paquet (c'est ce qu'on appelle
   "récursif" : la fonction s'appelle elle-même).

### À quoi ressemble un arbre dans le code

C'est rangé comme une boîte qui contient d'autres boîtes :

```python
{
  "colonne": "rugosite",     <- la question porte sur la rugosité
  "seuil": 0.0067,           <- le seuil de la question
  "gauche":  reponse = malade,   <- si valeur <= seuil
  "droite":  reponse = saine     <- si valeur > seuil
}
```

Pour deviner, on part du haut et on suit les questions jusqu'à tomber sur une
réponse (saine ou malade).

## 2. La forêt faite "à la main"

`build_forest` fabrique **plusieurs arbres** au lieu d'un seul. Deux idées
importantes :

- **Tirage au sort des feuilles** : chaque arbre apprend sur un paquet de feuilles
  tirées au hasard (certaines feuilles peuvent être répétées). Du coup, chaque
  arbre est un peu différent.
- **Vote** : pour deviner, on demande à tous les arbres, et on garde la réponse la
  plus fréquente.

Pourquoi c'est mieux ? Si un arbre se trompe, les autres peuvent le corriger grâce
au vote. La forêt est donc **plus fiable** qu'un seul arbre.

## 3. Les modèles tout prêts (scikit-learn)

On coupe les données en deux : **80% pour apprendre**, **20% pour tester**.
Ensuite on entraîne deux modèles déjà fabriqués par scikit-learn :

- un **arbre** (`DecisionTreeClassifier`)
- une **forêt** de 100 arbres (`RandomForestClassifier`)

Comme ça on peut comparer notre code maison avec des outils professionnels.

## 4. Comment on note les modèles

On utilise trois notes (toutes entre 0 et 1, plus c'est proche de 1 mieux c'est) :

- **Accuracy (exactitude)** : sur toutes les feuilles testées, combien ont la
  bonne réponse.
- **Précision** : quand le modèle dit "malade", à quel point il a raison.
- **Rappel (recall)** : parmi les vraies feuilles malades, combien le modèle a
  réussi à repérer.

### Ce que ça affiche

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

**Attention** : on n'a que **4 images** en tout. Donc une seule sert au test.
Les 4 modèles devinent juste pour cette image (note = 1.0 partout). C'est normal,
mais ça ne prouve pas grand-chose. Pour avoir de vrais résultats, il faudrait
**beaucoup plus de photos** dans les dossiers `saine/` et `malade/`.

## 5. Ce qu'on remarque

- Notre code "à la main" donne presque les mêmes résultats que scikit-learn :
  l'idée est la même (poser des questions pour séparer saines et malades).
- La **forêt** est en général plus fiable qu'un seul arbre, parce que plusieurs
  avis valent mieux qu'un seul.

## 6. Quel modèle choisir pour les agriculteurs à Madagascar ?

Il y a deux types d'erreurs, et elles n'ont pas la même gravité :

- **Dire "saine" alors qu'elle est malade** : très grave ! La maladie continue de
  se répandre et détruit la récolte.
- **Dire "malade" alors qu'elle est saine** : l'agriculteur traite pour rien et
  dépense de l'argent inutilement. Moins grave.

Comme la première erreur est la plus dangereuse, on veut surtout un bon **rappel**
(repérer le maximum de feuilles malades).
On conseille donc d'utiliser la **forêt**, car elle est plus fiable et plus stable
qu'un seul arbre.
