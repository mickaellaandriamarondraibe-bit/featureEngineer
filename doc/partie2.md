# Partie 2 : Trouver le bon "point de séparation"

## L'idée en une phrase

On a des feuilles de maïs. Certaines sont **saines** (on les note `0`) et
d'autres sont **malades** (on les note `1`).
Le but de cette partie : trouver un **nombre seuil** qui sépare le mieux possible
les feuilles saines des feuilles malades.

## Quelques mots à connaître

- **Caractéristique (ou feature)** : un nombre qui décrit une feuille.
  Exemple : `pct_rouille` = le pourcentage de rouille sur la feuille.
- **Label** : la réponse, ce qu'on veut deviner. Ici `0` = saine, `1` = malade.
- **Seuil** : un nombre frontière. Exemple : "si le pourcentage de rouille est
  plus grand que 0.05, je dis que la feuille est malade". Ici `0.05` est le seuil.
- **Split (découpage)** : couper le groupe de feuilles en deux paquets à l'aide
  d'un seuil. Un paquet "à gauche" et un paquet "à droite".

## 1. La "pureté" d'un paquet

Imagine un panier de feuilles. La **pureté** dit à quel point le panier ne
contient qu'**une seule sorte** de feuille.

On calcule : on regarde la sorte la plus nombreuse, et on divise par le total.

### Exemples simples

- Panier avec 10 feuilles : 9 saines + 1 malade
  → la sorte la plus nombreuse = 9 saines
  → pureté = 9 / 10 = **0.9** (presque pur, c'est bien)

- Panier avec 10 feuilles : 5 saines + 5 malades
  → pureté = 5 / 10 = **0.5** (très mélangé, c'est mauvais)

- Panier avec 10 feuilles : 10 malades, 0 saine
  → pureté = 10 / 10 = **1.0** (parfait, que des malades)

**Plus la pureté est proche de 1, mieux c'est.**

Dans le code, c'est la fonction `purete(y)` : elle compte les `0` et les `1`,
prend le plus grand des deux, et divise par le total.

## 2. Comment on trouve le meilleur seuil

On veut couper notre groupe de feuilles en deux paquets bien rangés (un paquet
plutôt sain, un paquet plutôt malade).

Étapes :

1. On **range les valeurs** du plus petit au plus grand.
2. On essaie plusieurs seuils. Chaque seuil testé est le **milieu** entre deux
   valeurs voisines.
3. Pour chaque seuil, on fait deux paquets :
   - **Gauche** = les feuilles dont la valeur est **plus petite ou égale** au seuil
   - **Droite** = les feuilles dont la valeur est **plus grande** que le seuil
4. On calcule un **score** qui mesure si les deux paquets sont bien rangés. C'est
   la pureté des deux paquets, mais en tenant compte de leur taille :

   ```
   score = (taille gauche / total) x pureté(gauche)
         + (taille droite / total) x pureté(droite)
   ```

   (un gros paquet compte plus qu'un petit paquet)
5. On garde le seuil qui donne le **plus grand score**.

### Un exemple fait à la main

On a 4 feuilles. Leur valeur et leur état :

| valeur | état          |
|--------|---------------|
| 1      | saine (0)     |
| 2      | saine (0)     |
| 8      | malade (1)    |
| 9      | malade (1)    |

On teste le seuil **5** :

- Paquet **Gauche** (valeur ≤ 5) : les feuilles 1 et 2 → toutes saines
  → pureté = 2/2 = **1.0**
- Paquet **Droite** (valeur > 5) : les feuilles 8 et 9 → toutes malades
  → pureté = 2/2 = **1.0**
- score = (2/4) x 1.0 + (2/4) x 1.0 = **1.0**

Score de 1.0 = séparation parfaite ! Le seuil `5` range parfaitement les saines
d'un côté et les malades de l'autre.

## 3. Le code (fichier `partie2.py`)

La fonction principale s'appelle `trouver_meilleur_split`. On lui donne :
- `X_column` : la liste des valeurs d'une caractéristique (ex : tous les
  pourcentages de rouille)
- `y` : la liste des états (0 ou 1)

Elle renvoie le **meilleur seuil** et **son score**.

## 4. Comment lancer le programme

```
cd src
../venv/bin/python partie2.py
```

## 5. Ce que ça affiche

```
pct_rouille    : seuil = 0.0230 , purete = 0.75
rugosite       : seuil = 0.0067 , purete = 1.0
votre_variable : seuil = 6.2422 , purete = 1.0
```

### Comment lire ce résultat

Pour chaque caractéristique, le programme a trouvé le meilleur seuil et son score :

- `rugosite` et `votre_variable` ont un score de **1.0** : avec ces deux
  caractéristiques, on peut séparer **parfaitement** les feuilles saines des
  malades. Ce sont les meilleures pour décider.
- `pct_rouille` a un score de **0.75** : elle sépare moins bien, il reste un peu
  de mélange dans un des paquets.
