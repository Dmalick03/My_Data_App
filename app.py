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


# Fonction de loading des données (comme dans le cours)
def load_(dataframe, title, key):
    st.markdown("""
    <style>
    div.stButton {text-align:center}
    </style>""", unsafe_allow_html=True)

    if st.button(title, key):
        st.subheader('Display data dimension')
        st.write('Data dimension: ' + str(dataframe.shape[0]) + ' rows and ' + str(dataframe.shape[1]) + ' columns.')
        st.dataframe(dataframe)

        # bouton de téléchargement en CSV
        st.download_button(
            label='Télécharger en CSV',
            data=dataframe.to_csv(index=False).encode('utf-8-sig'),
            file_name=title + '.csv',
            mime='text/csv',
            key='download_' + key
        )


# définir quelques styles liés aux box (comme dans le cours)
st.markdown('''<style> .stButton>button {
    font-size: 12px;
    height: 3em;
    width: 25em;
}</style>''', unsafe_allow_html=True)


# Menu dans la barre latérale
menu = st.sidebar.selectbox('Menu', [
    'Scraper des données',
    'Télécharger les données brutes',
    'Dashboard',
    "Formulaires d'évaluation"
])


# Option 1 : scraper des données
if menu == 'Scraper des données':
    st.info('Option en construction')

# Option 2 : télécharger les données brutes (Web Scraper)
elif menu == 'Télécharger les données brutes':
    st.subheader('Données brutes issues de Web Scraper (non nettoyées)')
    load_(pd.read_csv('data/books_webscraper_brut.csv'), 'Books to Scrape - Web Scraper', '1')
    load_(pd.read_csv('data/gaaraas_webscraper_brut.csv'), 'Gaaraas - Web Scraper', '2')

# Option 3 : dashboard des données nettoyées
elif menu == 'Dashboard':
    st.info('Option en construction')

# Formulaires d'évaluation
else:
    st.info('Option en construction')
