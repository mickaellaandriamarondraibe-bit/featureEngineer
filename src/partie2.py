import pandas as pd


def purete(y):
    n = len(y)
    if n == 0:
        return 0
    nb_saine = 0
    nb_malade = 0
    for valeur in y:
        if valeur == 0:
            nb_saine += 1
        else:
            nb_malade += 1
    return max(nb_saine, nb_malade) / n


def trouver_meilleur_split(X_column, y):
    valeurs = sorted(set(X_column))

    meilleur_seuil = None
    meilleure_purete = 0

    for i in range(len(valeurs) - 1):
        seuil = (valeurs[i] + valeurs[i + 1]) / 2

        gauche = []
        droite = []
        for j in range(len(X_column)):
            if X_column[j] <= seuil:
                gauche.append(y[j])
            else:
                droite.append(y[j])

        n = len(y)
        p_split = (len(gauche) / n) * purete(gauche) + (len(droite) / n) * purete(droite)

        if p_split > meilleure_purete:
            meilleure_purete = p_split
            meilleur_seuil = seuil

    return meilleur_seuil, meilleure_purete


if __name__ == "__main__":
    df = pd.read_csv("features_mais.csv")

    y = list(df["label_malade"])

    for colonne in ["pct_rouille", "rugosite", "votre_variable"]:
        X_column = list(df[colonne])
        seuil, p = trouver_meilleur_split(X_column, y)
        print(colonne, ": seuil =", seuil, ", purete =", p)
