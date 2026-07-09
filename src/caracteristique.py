import cv2
import numpy as np
import pandas as pd
from skimage.filters import sobel
import os


def getLienImage():
    dossier_images1 = "saine"
    dossier_images2 = "malade"

    liens_images = []

    for nom_fichier in os.listdir(dossier_images1):
        if nom_fichier.endswith((".jpg", ".jpeg", ".png")):
            lien_complet = os.path.join(dossier_images1, nom_fichier)
            liens_images.append((lien_complet, 0))  # 0 = saine

    for nom_fichier in os.listdir(dossier_images2):
        if nom_fichier.endswith((".jpg", ".jpeg", ".png")):
            lien_complet = os.path.join(dossier_images2, nom_fichier)
            liens_images.append((lien_complet, 1))  # 1 = malade

    return liens_images


def bgr_to_hsv(lien_image):
    image = cv2.imread(lien_image)

    if image is None:
        print("Erreur : impossible de charger l'image :", lien_image)
        return None, None

    image_hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)

    return image, image_hsv


def masque_feuille(image_hsv):
    # On isole la feuille pour ne PAS compter le fond (sol, terre, ombre)
    # comme de la rouille. La feuille est ancree sur le vert : le sol n'est
    # jamais vert, donc il est exclu.
    vert = cv2.inRange(image_hsv, np.array([25, 25, 25]), np.array([95, 255, 255]))
    vert = cv2.morphologyEx(vert, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))

    # On garde la plus grande zone verte connectee (= la feuille)
    nb, labels, stats, _ = cv2.connectedComponentsWithStats(vert, connectivity=8)
    if nb <= 1:
        # Aucune zone verte trouvee : on retombe sur l'image entiere
        return np.ones(image_hsv.shape[:2], np.uint8) * 255

    plus_grande = 1 + int(np.argmax([stats[i, cv2.CC_STAT_AREA] for i in range(1, nb)]))
    feuille = (labels == plus_grande).astype(np.uint8) * 255

    # On relie les morceaux separes par la rouille
    feuille = cv2.morphologyEx(feuille, cv2.MORPH_CLOSE, np.ones((35, 35), np.uint8))

    # On rebouche UNIQUEMENT les trous internes (= pustules de rouille au milieu
    # de la feuille). Un trou qui touche le bord de l'image est du fond (sol,
    # ombre) : on le laisse exclu. C'est ce qui evite de compter le sol quand la
    # feuille traverse l'image en diagonale.
    trous = cv2.bitwise_not(feuille)
    nb_trous, lab_trous, stats_trous, _ = cv2.connectedComponentsWithStats(trous, connectivity=8)
    h, w = feuille.shape
    for i in range(1, nb_trous):
        x, y, larg, haut, _ = stats_trous[i]
        touche_bord = (x == 0 or y == 0 or x + larg == w or y + haut == h)
        if not touche_bord:  # trou interne = pustule -> on le reintegre a la feuille
            feuille[lab_trous == i] = 255
    return feuille


def extraire_caracteristiques(lien_image, label_malade):
    image, image_hsv = bgr_to_hsv(lien_image)

    if image is None:
        return None

    # Couleurs HSV de la rouille : orange, marron, jaune
    orange_min = np.array([5, 100, 100])
    orange_max = np.array([20, 255, 255])
    marron_min = np.array([10, 50, 20])
    marron_max = np.array([25, 255, 180])
    jaune_min = np.array([22, 120, 120])
    jaune_max = np.array([32, 255, 255])


    # Masques des couleurs
    mask_orange = cv2.inRange(image_hsv, orange_min, orange_max)
    mask_marron = cv2.inRange(image_hsv, marron_min, marron_max)
    mask_jaune = cv2.inRange(image_hsv, jaune_min, jaune_max)

    # Masque global de la rouille
    masque_rouille = cv2.bitwise_or(mask_orange, cv2.bitwise_or(mask_marron, mask_jaune))

    # On restreint la rouille A LA FEUILLE (on retire le sol/fond marron)
    feuille = masque_feuille(image_hsv)
    masque_rouille = cv2.bitwise_and(masque_rouille, feuille)

    # Nombre de pixels rouillés
    nombre_rouille = cv2.countNonZero(masque_rouille)

    # Aire de la feuille (et non de l'image entiere) -> % de rouille sur la feuille
    aire_feuille = cv2.countNonZero(feuille)

    # Nombre total de pixels (sert pour la normalisation de la densite)
    nb_pixel_total = image.shape[0] * image.shape[1]

    # X1 : pourcentage de rouille SUR LA FEUILLE
    pct_rouille = nombre_rouille / aire_feuille if aire_feuille > 0 else 0.0

    # X2 : rugosité avec Sobel
    image_gris = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    image_gris = image_gris / 255.0

    gradient_sobel = sobel(image_gris)
    rugosite = np.var(gradient_sobel)

    # X3 : variable personnelle
    # Ici : densité des taches de rouille, rendue INVARIANTE A LA RESOLUTION
    nb_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(masque_rouille,connectivity=8)

    nombre_taches_rouille = 0
    # Le seuil d'aire est proportionnel a la taille de l'image (0.01% des pixels)
    # au lieu d'un 20 fixe -> une petite et une grande photo comptent pareil
    aire_min = max(5, nb_pixel_total * 0.0001)

    for i in range(1, nb_labels):  # on commence à 1 car 0 = fond noir
        aire = stats[i, cv2.CC_STAT_AREA]

        if aire >= aire_min:
            nombre_taches_rouille += 1

    # Nombre de taches par megapixel -> comparable d'une image a l'autre
    madensité = nombre_taches_rouille / (nb_pixel_total / 1e6)

    # ID de l'image
    id_image = os.path.basename(lien_image)


    return {
        "ID_Image": id_image,
        "pct_rouille": pct_rouille,
        "rugosite": rugosite,
        "madensité": madensité,
        "label_malade": label_malade
    }


if __name__ == "__main__":
    liens_images = getLienImage()

    donnees = []

    for lien_image, label_malade in liens_images:
        caracteristiques = extraire_caracteristiques(lien_image, label_malade)

        if caracteristiques is not None:
            donnees.append(caracteristiques)

    df = pd.DataFrame(donnees)

    print(df)

    # Sauvegarde du tableau
    df.to_csv("features_mais.csv", index=False)