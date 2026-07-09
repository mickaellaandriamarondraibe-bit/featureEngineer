### Partie 1 
Creation de script qui parcou les images  (En attente et mettre l'image directement)4
#### dependence
python3 -m pip install opencv-python

#### Compilation
cd src
../venv/bin/python caracteristique.py

##### I - Feature Engineering - Du Pixel aux Caractéristiques
###### Etape 1 : Extraction de couleur (Espace HSV) :
    Documentation : 
    -https://datascience.stackexchange.com/questions/8847/feature-extraction-of-images-in-python 
    -extraire des features grace a une image en python

    Illustration du but : 
    ![alt text](image/RGB-image-transformed-to-HSV-color-space-and-its-respective-channels-Color-figure.png)

    Methode a utiliser :    
     -creer un fichier caracteristique.py 
     -consulter :
           I- https://fr.scribd.com/document/869465430/Tutorie1
           II - https://www.geeksforgeeks.org/python/change-rgb-image-color-with-hsv-values-with-python-opencv/  pour voir la methode 
     -appliquer dans le fichier 
1.1 -Creer la fonction bgr_to_hsv
1.2 -Creer la fonction masque de couleur : 
    #je creer la couleur HSV [Teinte , Saturation , Luminosité] avec array 
    #je cherche la couleur de l'image_hsv qui est comprise entre orange_min, orange_max exemple
    #je vais creer le masque et transformer les couleur des image en noir et blanc pour les couleur que je veux isoler
1.3 -Caractéristique X1 : 
    - Je fusion les 3 masque de couleur pour avoir un seul masque rouille 
    - Calculer la somme des pixel de l'image en utilisant la    fonction  image.shape[0] * image.shape[1]
    - application de la formule :(Nombre de pixels de rouille / Nombre
total de pixels de la feuille).

###### Etape 2 : Extraction de texture et rugosité (Filtre de Sobel) :
  Documentation : https://www.delftstack.com/fr/howto/python/opencv-sobel/   (Pour le filtre de Solbe())

    - Detection des contours grace au filtre de Soble()
        * installation  du module pour pouvoir utiliser skimage
        * stocker le contour du masque rouille en utilisant sobel(masque-rouille)
    - Calcule de variance :
        * variance = np.var(gradient_sobel)

###### Etape 3 : Extraction d’un feature de votre choix     
    - je choisi la densite comme variable X3 , car pour moi une feuille malade malgre que elle possede des tache rouille , ule feuille malade a plutot des petit tache rouille eparpiller partout 
    - j'ai decoider de prendre le nombre de taches rouillées séparées et la diviser selon la taille de l'image 



