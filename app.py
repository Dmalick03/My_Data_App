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
    st.subheader('Dashboard des données nettoyées')

    # Choix de la source avec des boutons
    source = st.radio('Choisir les données :', ['Books to Scrape', 'Gaaraas', 'Bulletins climatologiques'], horizontal=True)

    # Connexion à la base de données
    conn = sqlite3.connect('data/data_collection.db')

    if source == 'Books to Scrape':
        df = pd.read_sql_query('''SELECT * FROM Books_table''', conn)

        col1, col2, col3 = st.columns(3)
        col1.metric('Nombre de livres', len(df))
        col2.metric('Prix moyen (£)', round(df['Prix'].mean(), 2))
        col3.metric('Note moyenne', round(df['Note'].mean(), 2))

        st.write('**Nombre de livres par catégorie (top 10)**')
        st.bar_chart(df['Catégorie'].value_counts().head(10))

        st.write('**Nombre de livres par note**')
        st.bar_chart(df['Note'].value_counts().sort_index())

        st.write('**Prix moyen par note**')
        st.bar_chart(df.groupby('Note')['Prix'].mean())

    elif source == 'Gaaraas':
        df = pd.read_sql_query('''SELECT * FROM Gaaraas_table''', conn)

        col1, col2, col3 = st.columns(3)
        col1.metric("Nombre d'annonces", len(df))
        col2.metric('Prix moyen (CFA)', int(df['Prix'].mean()))
        col3.metric('Kilométrage moyen', int(df['Kilométrage'].mean()))

        st.write("**Nombre d'annonces par marque (top 10)**")
        st.bar_chart(df['Marque'].value_counts().head(10))

        st.write('**Prix moyen par marque (top 10)**')
        st.bar_chart(df.groupby('Marque')['Prix'].mean().sort_values(ascending=False).head(10))

        st.write('**Type de boîte de vitesse**')
        st.bar_chart(df['Boîte de vitesse'].value_counts())

    else:
        df = pd.read_sql_query('''SELECT * FROM Bulletins_table''', conn)

        col1, col2, col3 = st.columns(3)
        col1.metric('Nombre de stations', df['station'].nunique())
        col2.metric('Température max record (°C)', df['tmax_maxmax'].max())
        col3.metric('Température min record (°C)', df['tmin_minmin'].min())

        st.write('**Température maximale moyenne par station**')
        st.bar_chart(df.groupby('station')['tmax_maxmax'].mean())

        st.write('**Température maximale moyenne par année**')
        st.bar_chart(df.groupby('annee')['tmax_maxmax'].mean())

    conn.close()

    # Affichage du tableau
    st.write('**Données**')
    st.dataframe(df)

# Formulaires d'évaluation
else:
    st.info('Option en construction')
