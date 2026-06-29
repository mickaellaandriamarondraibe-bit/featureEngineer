import pandas as pd
import numpy as np
from partie2 import trouver_meilleur_split, purete
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score


def classe_majoritaire(y):
    nb_saine = 0
    nb_malade = 0
    for valeur in y:
        if valeur == 0:
            nb_saine += 1
        else:
            nb_malade += 1
    if nb_saine >= nb_malade:
        return 0
    else:
        return 1


def build_tree(X, y, depth, max_depth):
    if purete(y) == 1 or depth >= max_depth:
        return {"feuille": True, "classe": classe_majoritaire(y)}

    meilleure_colonne = None
    meilleur_seuil = None
    meilleure_purete = 0

    for colonne in X.columns:
        seuil, p = trouver_meilleur_split(list(X[colonne]), y)
        if seuil is not None and p > meilleure_purete:
            meilleure_purete = p
            meilleur_seuil = seuil
            meilleure_colonne = colonne

    if meilleure_colonne is None:
        return {"feuille": True, "classe": classe_majoritaire(y)}

    valeurs = list(X[meilleure_colonne])

    index_gauche = []
    index_droite = []
    for i in range(len(y)):
        if valeurs[i] <= meilleur_seuil:
            index_gauche.append(i)
        else:
            index_droite.append(i)

    if len(index_gauche) == 0 or len(index_droite) == 0:
        return {"feuille": True, "classe": classe_majoritaire(y)}

    X_gauche = X.iloc[index_gauche].reset_index(drop=True)
    y_gauche = [y[i] for i in index_gauche]
    X_droite = X.iloc[index_droite].reset_index(drop=True)
    y_droite = [y[i] for i in index_droite]

    noeud_gauche = build_tree(X_gauche, y_gauche, depth + 1, max_depth)
    noeud_droite = build_tree(X_droite, y_droite, depth + 1, max_depth)

    return {
        "feuille": False,
        "colonne": meilleure_colonne,
        "seuil": meilleur_seuil,
        "gauche": noeud_gauche,
        "droite": noeud_droite,
    }


def predire_un(arbre, ligne):
    if arbre["feuille"]:
        return arbre["classe"]
    if ligne[arbre["colonne"]] <= arbre["seuil"]:
        return predire_un(arbre["gauche"], ligne)
    else:
        return predire_un(arbre["droite"], ligne)


def predire(arbre, X):
    resultats = []
    for i in range(len(X)):
        resultats.append(predire_un(arbre, X.iloc[i]))
    return resultats


def build_forest(X, y, n_arbres, max_depth):
    arbres = []
    n = len(y)
    for k in range(n_arbres):
        index = np.random.choice(n, n, replace=True)
        X_echantillon = X.iloc[index].reset_index(drop=True)
        y_echantillon = [y[i] for i in index]
        arbre = build_tree(X_echantillon, y_echantillon, 0, max_depth)
        arbres.append(arbre)
    return arbres


def predire_foret(arbres, X):
    resultats = []
    for i in range(len(X)):
        ligne = X.iloc[i]
        votes = []
        for arbre in arbres:
            votes.append(predire_un(arbre, ligne))
        resultats.append(classe_majoritaire(votes))
    return resultats


def afficher(nom, vrai, pred):
    a = accuracy_score(vrai, pred)
    p = precision_score(vrai, pred, zero_division=0)
    r = recall_score(vrai, pred, zero_division=0)
    print(nom, "-> accuracy =", a, ", precision =", p, ", recall =", r)


if __name__ == "__main__":
    np.random.seed(42)

    df = pd.read_csv("features_mais.csv")

    X = df[["pct_rouille", "rugosite", "votre_variable"]]
    y = list(df["label_malade"])
    ids = list(df["ID_Image"])

    X_train, X_test, y_train, y_test, id_train, id_test = train_test_split(X, y, ids, test_size=0.2, random_state=42)
    X_train = X_train.reset_index(drop=True)
    X_test = X_test.reset_index(drop=True)

    arbre = build_tree(X_train, y_train, 0, 5)
    pred_arbre = predire(arbre, X_test)

    foret = build_forest(X_train, y_train, 100, 5)
    pred_foret = predire_foret(foret, X_test)

    arbre_sk = DecisionTreeClassifier(criterion="gini")
    arbre_sk.fit(X_train, y_train)
    pred_arbre_sk = list(arbre_sk.predict(X_test))

    foret_sk = RandomForestClassifier(n_estimators=100)
    foret_sk.fit(X_train, y_train)
    pred_foret_sk = list(foret_sk.predict(X_test))

    print("Test reel          :", y_test)
    print("Arbre Max-Minority :", pred_arbre)
    print("Foret Max-Minority :", pred_foret)
    print("Arbre Sklearn Gini :", pred_arbre_sk)
    print("Foret Sklearn Gini :", pred_foret_sk)
    print()

    afficher("Arbre Max-Minority", y_test, pred_arbre)
    afficher("Foret Max-Minority", y_test, pred_foret)
    afficher("Arbre Sklearn Gini", y_test, pred_arbre_sk)
    afficher("Foret Sklearn Gini", y_test, pred_foret_sk)

    print()
    print("Diagnostic final (Foret Max-Minority) :")
    for i in range(len(X_test)):
        if pred_foret[i] == 1:
            etat = "Feuille MALADE"
        else:
            etat = "Feuille SAINE"
        print("Image", id_test[i], "->", etat)
