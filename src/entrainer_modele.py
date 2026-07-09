import pandas as pd
import pickle
# but : entrainer les modeles UNE SEULE FOIS et les sauvegarder avec pickle,
# pour que l'application (app.py) les charge instantanement au lieu de les
# re-entrainer a chaque photo.

from partie3 import build_tree, build_forest
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier

COLONNES = ["pct_rouille", "rugosite", "madensité"]


def entrainer_et_sauvegarder(chemin_csv="features_mais.csv", chemin_modele="modele.pkl"):
    df = pd.read_csv(chemin_csv)
    X = df[COLONNES]
    y = list(df["label_malade"])

    # On entraine les 4 modeles (2 maison + 2 scikit-learn)
    modeles = {
        "arbre_maison": build_tree(X, y, 0, 5),
        "foret_maison": build_forest(X, y, 100, 5),
        "arbre_sklearn": DecisionTreeClassifier(criterion="gini").fit(X, y),
        "foret_sklearn": RandomForestClassifier(n_estimators=100).fit(X, y),
        "colonnes": COLONNES,
    }

    # pickle.dump ecrit les modeles dans un fichier binaire
    with open(chemin_modele, "wb") as fichier:
        pickle.dump(modeles, fichier)

    print(f"Modeles entraines et sauvegardes dans '{chemin_modele}'")


if __name__ == "__main__":
    entrainer_et_sauvegarder()
