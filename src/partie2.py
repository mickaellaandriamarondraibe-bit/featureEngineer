import pandas as pd
# but partie 2 : trouver  le meilleur seuil

def purete(y): #purete = % de la couleur dominante dans un paquet. [1,1,1] = 100% malades car tous 1 dans tableau = pureté 1.0)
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
    # on prent tout les valeur de cette colonne 
    # rugosité (X) :  [0.012,  0.0022,  0.0023,  0.0012]
    valeurs = sorted(set(X_column)) # enleve les  doublons de donneé car milieu(0.0022, 0.0022) = 0.0022    ← un seuil INUTILE

    meilleur_seuil = None
    meilleure_purete = 0

    for i in range(len(valeurs) - 1): 
        seuil = (valeurs[i] + valeurs[i + 1]) / 2 # somme milieu(0.0012, 0.0022) = 0.0017

        gauche = []
        droite = []
        for j in range(len(X_column)):
            if X_column[j] <= seuil: #  0.012 <= 0.017 ? si oui remplir gauche par 1 ou 0 si non remplir droite 
                gauche.append(y[j])  
            else:
                droite.append(y[j])

        n = len(y)
        p_split = (len(gauche) / n) * purete(gauche) + (len(droite) / n) * purete(droite) #(2/4)*purete([1,1]) + (2/4)*purete([1,0]) == 0.75

        if p_split > meilleure_purete:
            meilleure_purete = p_split
            meilleur_seuil = seuil

    return meilleur_seuil, meilleure_purete


if __name__ == "__main__":
    df = pd.read_csv("features_mais.csv") #on recuperer le tableau creer en csv

    y = list(df["label_malade"]) #on met dans y tout les label saine et malade 0 et 1 

    for colonne in ["pct_rouille", "rugosite", "madensité"]:
        X_column = list(df[colonne])
        seuil, p = trouver_meilleur_split(X_column, y)
        print(colonne, ": seuil =", seuil, ", purete =", p)
