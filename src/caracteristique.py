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


def extraire_caracteristiques(lien_image, label_malade):
    image, image_hsv = bgr_to_hsv(lien_image)

    if image is None:
        return None

    # Couleurs HSV de la rouille : orange, marron, jaune
    orange_min = np.array([5, 100, 100])
    orange_max = np.array([20, 255, 255])
    marron_min = np.array([10, 50, 20])
    marron_max = np.array([25, 255, 180])
    jaune_min = np.array([20, 100, 100])
    jaune_max = np.array([35, 255, 255])

    # Masques des couleurs
    mask_orange = cv2.inRange(image_hsv, orange_min, orange_max)
    mask_marron = cv2.inRange(image_hsv, marron_min, marron_max)
    mask_jaune = cv2.inRange(image_hsv, jaune_min, jaune_max)

    # Masque global de la rouille
    masque_rouille = cv2.bitwise_or(mask_orange, cv2.bitwise_or(mask_marron, mask_jaune))

    # Nombre de pixels rouillés
    nombre_rouille = cv2.countNonZero(masque_rouille)

    # Nombre total de pixels
    nb_pixel_total = image.shape[0] * image.shape[1]

    # X1 : pourcentage de rouille
    pct_rouille = nombre_rouille / nb_pixel_total

    # X2 : rugosité avec Sobel
    image_gris = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    image_gris = image_gris / 255.0

    gradient_sobel = sobel(image_gris)
    rugosite = np.var(gradient_sobel)

    # X3 : variable personnelle
    # Ici : densité des taches de rouille
    nb_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(masque_rouille,connectivity=8)

    nombre_taches_rouille = 0
    aire_min = 20

    for i in range(1, nb_labels):  # on commence à 1 car 0 = fond noir
        aire = stats[i, cv2.CC_STAT_AREA]

        if aire >= aire_min:
            nombre_taches_rouille += 1

    votre_variable = (nombre_taches_rouille / nb_pixel_total) * 10000

    # ID de l'image
    id_image = os.path.basename(lien_image)


    return {
        "ID_Image": id_image,
        "pct_rouille": pct_rouille,
        "rugosite": rugosite,
        "votre_variable": votre_variable,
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