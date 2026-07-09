import os
import pickle
import pandas as pd
import streamlit as st

# On reutilise le code des 3 parties (rien n'est reecrit ici)
from caracteristique import extraire_caracteristiques
from partie2 import trouver_meilleur_split
from partie3 import predire_un, predire_foret, appliquer_regle_saine

COLONNES = ["pct_rouille", "rugosite", "madensité"]
DOSSIER_UPLOAD = "uploads"
CHEMIN_MODELE = "modele.pkl"


# On charge les modeles entraines UNE SEULE FOIS (pickle.load), au lieu de les
# re-entrainer a chaque photo. @st.cache_resource garde le resultat en memoire.
@st.cache_resource
def charger_modeles(chemin=CHEMIN_MODELE):
    with open(chemin, "rb") as fichier:
        return pickle.load(fichier)

st.set_page_config(page_title="Diagnostic Mais", page_icon="🌽", layout="centered")
st.title("🌽 Diagnostic de la rouille du mais")
st.caption("Interface pour tester les 4 parties du TP")

# Historique des detections (Partie 4) : garde en memoire, pendant la session,
# les images deja analysees et leur diagnostic, pour la galerie.
if "historique" not in st.session_state:
    st.session_state["historique"] = []


# -------------------------------------------------------------------
# 1) On charge une image (sert pour la Partie 1 et la Partie 3)
# -------------------------------------------------------------------
st.sidebar.header("📷 Charger une feuille")
fichier = st.sidebar.file_uploader("Choisis une photo", type=["jpg", "jpeg", "png"])

features = None
chemin_image = None
if fichier is not None:
    os.makedirs(DOSSIER_UPLOAD, exist_ok=True)
    chemin_image = os.path.join(DOSSIER_UPLOAD, fichier.name)
    with open(chemin_image, "wb") as f:
        f.write(fichier.getbuffer())
    # Partie 1 : on transforme l'image en nombres
    features = extraire_caracteristiques(chemin_image, None)


onglet1, onglet2, onglet3, onglet4 = st.tabs(
    ["Partie 1 : Image → Nombres", "Partie 2 : Seuils", "Partie 3 : Diagnostic",
     "Partie 4 : Galerie"]
)


# -------------------------------------------------------------------
# PARTIE 1
# -------------------------------------------------------------------
with onglet1:
    st.header("Partie 1 — Transformer l'image en nombres")
    if features is None:
        st.info("⬅️ Charge une photo dans la barre de gauche pour voir ses 3 nombres.")
    else:
        col_img, col_nb = st.columns(2)
        with col_img:
            st.image(chemin_image, caption=fichier.name, use_container_width=True)
        with col_nb:
            st.metric("pct_rouille (% de rouille)", round(features["pct_rouille"], 4) * 100 )
            st.metric("rugosite (texture)", round(features["rugosite"], 4))
            st.metric("madensité (densite taches)", round(features["madensité"], 4))


# -------------------------------------------------------------------
# PARTIE 2
# -------------------------------------------------------------------
with onglet2:
    st.header("Partie 2 — Trouver le meilleur seuil de chaque mesure")
    if not os.path.exists("features_mais.csv"):
        st.error("Le fichier features_mais.csv est introuvable. Lance d'abord caracteristique.py.")
    else:
        df = pd.read_csv("features_mais.csv")
        y = list(df["label_malade"])

        lignes = []
        for colonne in COLONNES:
            seuil, p = trouver_meilleur_split(list(df[colonne]), y)
            lignes.append({"Mesure": colonne, "Meilleur seuil": seuil, "Purete": p})

        st.write("Pour chaque mesure, voici le nombre-frontiere qui separe le mieux saines / malades :")
        st.dataframe(pd.DataFrame(lignes), use_container_width=True)
        st.caption("Purete = 1.0 -> separation parfaite. Purete = 0.5 -> totalement melange.")


# -------------------------------------------------------------------
# PARTIE 3
# -------------------------------------------------------------------
with onglet3:
    st.header("Partie 3 — Le diagnostic (arbre & foret)")
    if not os.path.exists(CHEMIN_MODELE):
        st.error("Le fichier modele.pkl est introuvable. "
                 "Lance d'abord : python entrainer_modele.py")
    elif features is None:
        st.info("⬅️ Charge une photo pour obtenir son diagnostic.")
    else:
        # La feuille a diagnostiquer (les nombres de la Partie 1)
        ligne_test = pd.Series({c: features[c] for c in COLONNES})
        X_test = pd.DataFrame([ligne_test])

        # On charge les modeles deja entraines (pickle) au lieu de re-entrainer
        modeles = charger_modeles()

        # --- Modeles "from scratch" (ton code maison) ---
        pred_arbre = predire_un(modeles["arbre_maison"], ligne_test)
        pred_foret = predire_foret(modeles["foret_maison"], X_test)[0]

        # --- Modeles scikit-learn ---
        pred_arbre_sk = int(modeles["arbre_sklearn"].predict(X_test)[0])
        pred_foret_sk = int(modeles["foret_sklearn"].predict(X_test)[0])

        # Garde-fou : peu de rouille ET peu de taches -> saine (evite les faux
        # positifs sur feuille saine tres eclairee, ex. reflets sur la nervure)
        pr, md = features["pct_rouille"], features["madensité"]
        pred_arbre     = appliquer_regle_saine(pred_arbre, pr, md)
        pred_foret     = appliquer_regle_saine(pred_foret, pr, md)
        pred_arbre_sk  = appliquer_regle_saine(pred_arbre_sk, pr, md)
        pred_foret_sk  = appliquer_regle_saine(pred_foret_sk, pr, md)

        def etat(p):
            return "🔴 MALADE" if p == 1 else "🟢 SAINE"

        # On memorise cette analyse dans la galerie (Partie 4). Le verdict retenu
        # est celui de la foret maison. On evite les doublons par nom de fichier.
        noms_deja = [h["nom"] for h in st.session_state["historique"]]
        if fichier.name not in noms_deja:
            st.session_state["historique"].append({
                "nom": fichier.name,
                "chemin": chemin_image,
                "diagnostic": pred_foret,
            })

        st.subheader(f"Verdict de la foret maison : {etat(pred_foret)}")

        st.write("Comparaison des 4 modeles :")
        st.table(pd.DataFrame([
            {"Modele": "Arbre (maison)", "Diagnostic": etat(pred_arbre)},
            {"Modele": "Foret (maison)", "Diagnostic": etat(pred_foret)},
            {"Modele": "Arbre (sklearn)", "Diagnostic": etat(pred_arbre_sk)},
            {"Modele": "Foret (sklearn)", "Diagnostic": etat(pred_foret_sk)},
        ]))
        st.caption("Un garde-fou force le verdict SAINE quand il y a tres peu de rouille "
                   "ET tres peu de taches (evite les faux positifs sur feuille saine tres eclairee).")


# -------------------------------------------------------------------
# PARTIE 4 — GALERIE D'HISTORIQUE DES DETECTIONS
# -------------------------------------------------------------------
with onglet4:
    st.header("Partie 4 — Galerie d'historique des détections")
    historique = st.session_state["historique"]

    if len(historique) == 0:
        st.info("⬅️ Aucune image analysée pour l'instant. Charge une photo pour "
                "qu'elle apparaisse ici avec son diagnostic.")
    else:
        col_info, col_btn = st.columns([3, 1])
        with col_info:
            st.write(f"{len(historique)} image(s) analysée(s) pendant cette session :")
        with col_btn:
            if st.button("🗑️ Vider"):
                st.session_state["historique"] = []
                st.rerun()

        # Galerie : 3 miniatures par ligne, la plus recente en premier,
        # avec le diagnostic affiche sous chaque image.
        NB_COLONNES = 3
        recentes = list(reversed(historique))
        for debut in range(0, len(recentes), NB_COLONNES):
            colonnes = st.columns(NB_COLONNES)
            for colonne, entree in zip(colonnes, recentes[debut:debut + NB_COLONNES]):
                with colonne:
                    if os.path.exists(entree["chemin"]):
                        st.image(entree["chemin"], use_container_width=True)
                    if entree["diagnostic"] == 1:
                        st.error("🔴 MALADE")
                    else:
                        st.success("🟢 SAINE")
                    st.caption(entree["nom"])
