# Le but du projet expliqué simplement

## But final

Construire un programme qui **regarde une photo de feuille de maïs** et qui dit
tout seul si elle est **SAINE** ou **MALADE** (atteinte de la rouille).
C'est un outil d'aide pour les agriculteurs de Madagascar.

Le projet est découpé en 4 parties. Chaque partie est une étape qui rapproche du
but final.

---

## But de la Partie 1 pour le but final

**Transformer une image en nombres.**

Un ordinateur ne comprend pas une "photo", il comprend des nombres.
La Partie 1 regarde chaque image et calcule 3 nombres qui la décrivent :
- combien de rouille il y a (pct_rouille),
- à quel point la surface est abîmée/rugueuse (rugosite),
- une 3e mesure (votre_variable).

Sans cette étape, le programme n'aurait rien à analyser.
Résultat : un tableau de nombres (le fichier `features_mais.csv`).

---

## But de la Partie 2 pour le but final

**Apprendre à séparer les saines des malades avec un seuil.**

La Partie 2 cherche un **nombre frontière (seuil)** pour chaque mesure.
Exemple : "si la rugosité dépasse tel nombre, la feuille est plutôt malade".

C'est la brique de base de la décision : trouver la meilleure façon de couper le
groupe de feuilles en deux paquets (plutôt sain / plutôt malade).

Sans cette étape, le programme ne saurait pas sur quel nombre se baser pour décider.

---

## But de la Partie 3 pour le but final

**Construire le "cerveau" qui devine, et choisir le meilleur.**

La Partie 3 utilise les seuils de la Partie 2 pour fabriquer des modèles qui
devinent saine/malade :
- un **arbre** (une suite de questions),
- une **forêt** (plusieurs arbres qui votent).

On les compare à des outils tout prêts (scikit-learn) et on regarde leurs notes
(accuracy, précision, rappel) pour **choisir le meilleur modèle** à utiliser.

C'est ici qu'on obtient enfin le **diagnostic** : pour chaque feuille testée, le
programme affiche "Feuille SAINE" ou "Feuille MALADE".

Sans cette étape, on aurait des seuils mais aucun programme capable de décider.

---

## But de la Partie 4 pour le but final

**Rendre l'outil utilisable par un vrai agriculteur.**

La Partie 4 crée une petite **application web** (avec Streamlit) :
- l'agriculteur charge une photo de feuille,
- l'application calcule les nombres (Partie 1), utilise le modèle (Partie 3),
- elle affiche le résultat en clair : message rouge "ATTENTION : Feuille Malade"
  ou message vert "Feuille Saine".

C'est l'aboutissement du but final : un outil simple, sur un écran, qui donne le
diagnostic à quelqu'un qui ne connaît rien au code.

---

## Résumé en une image

```
Partie 1            Partie 2           Partie 3              Partie 4
photo -> nombres -> trouver seuils -> modele qui devine -> appli pour l'agriculteur
                                       (SAINE / MALADE)      (affiche le resultat)
```
