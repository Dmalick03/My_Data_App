import streamlit as st
import pandas as pd
import sqlite3


# Titre de l'application (comme dans le cours)
st.markdown("<h1 style='text-align: center; color: black;'>MY DATA APP</h1>", unsafe_allow_html=True)

st.markdown("""
Cette application permet de scraper, télécharger et visualiser des données collectées.
* **Python libraries :** pandas, streamlit, selenium, sqlite3
* **Sources de données :** [Books to Scrape](https://books.toscrape.com/), [Gaaraas - Dakar Auto](https://www.gaaraas.com/fr/users/dakar-auto), Bulletins climatologiques (PDF)
""")


# Menu dans la barre latérale
menu = st.sidebar.selectbox('Menu', [
    'Scraper des données',
    'Télécharger les données brutes',
    'Dashboard',
    "Formulaires d'évaluation"
])

st.write("Option choisie :", menu)
