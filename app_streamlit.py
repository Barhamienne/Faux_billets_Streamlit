# ---------------------
# Interface Streamlit : Détection de faux billets
# ---------------------
import streamlit as st
import pandas as pd
import requests
import io

# URL de l'API FastAPI (adapter selon où elle tourne)
API_URL = "http://faux-billets-fastapi-3.onrender.com/predire"

# Titre de l'application
st.title("💶 Détection Automatique de Faux Billets")
st.write("Uploadez un fichier CSV contenant les caractéristiques des billets pour savoir s'ils sont vrais ou faux.")

# Upload du fichier CSV
fichier = st.file_uploader("Choisir un fichier CSV", type=["csv"])

if fichier is not None:
    # Lecture locale pour affichage
    df = pd.read_csv(fichier, sep=";")
    st.subheader("Aperçu du fichier chargé :")
    st.dataframe(df.head())

    # Envoi à l'API
    st.subheader("Résultats de la prédiction :")
    try:
        fichier.seek(0)  # Revenir au début du fichier avant envoi
        files = {"fichier": (fichier.name, fichier, "text/csv")}
        response = requests.post(API_URL, files=files)

        if response.status_code == 200:
            resultats = response.json()

            # Affichage des prédictions
            pred_df = pd.DataFrame({
                "Billet #": range(1, resultats["nombre_billets"] + 1),
                "Prédiction": resultats["predictions_texte"],
                "Code (0=Faux, 1=Vrai)": resultats["predictions_numeriques"]
            })

            st.dataframe(pred_df)

            # Statistiques
            nb_vrais = pred_df["Prédiction"].value_counts().get("Vrai", 0)
            nb_faux = pred_df["Prédiction"].value_counts().get("Faux", 0)
            st.write(f"✅ Vrais billets : {nb_vrais}")
            st.write(f"❌ Faux billets : {nb_faux}")

        else:
            st.error(f"Erreur API : {response.status_code} - {response.text}")

    except Exception as e:
        st.error(f"Erreur lors de l'envoi à l'API : {e}")

