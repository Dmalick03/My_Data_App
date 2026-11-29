import streamlit as st
import pandas as pd
import sqlite3
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service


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

# Lancement du navigateur sur le serveur (remplace gs.Chrome() de Colab)
def lancer_driver():
    options = webdriver.ChromeOptions()
    options.add_argument('--headless')
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    options.binary_location = '/usr/bin/chromium'
    return webdriver.Chrome(service=Service('/usr/bin/chromedriver'), options=options)


# Scraping Books to Scrape (même code que le notebook)
def scraper_books(driver, nb_pages):
    rating_dict = {'One': 1, 'Two': 2, 'Three': 3, 'Four': 4, 'Five': 5}
    df = pd.DataFrame()

    for index_page in range(1, nb_pages + 1):
        url = f'https://books.toscrape.com/catalogue/page-{index_page}.html'
        driver.get(url)
        time.sleep(1)
        containers = driver.find_elements(By.CSS_SELECTOR, 'article.product_pod')

        data = []
        for container in containers:
            try:
                rating_class = container.find_element(By.CSS_SELECTOR, 'p.star-rating').get_attribute('class')
                dic = {
                    'Titre': container.find_element(By.CSS_SELECTOR, 'h3 a').get_attribute('title'),
                    'Prix': container.find_element(By.CSS_SELECTOR, 'p.price_color').text,
                    'Disponibilité': container.find_element(By.CSS_SELECTOR, 'p.instock.availability').text,
                    'Nombre de produits': len(containers),
                    'Note': rating_dict[rating_class.split()[-1]],
                    'Lien': container.find_element(By.CSS_SELECTOR, 'h3 a').get_attribute('href')
                }
                data.append(dic)
            except:
                pass

        for dic in data:
            try:
                driver.get(dic['Lien'])
                time.sleep(0.5)
                number_reviews = None
                tax = None
                for row in driver.find_elements(By.CSS_SELECTOR, 'table.table.table-striped tr'):
                    th = row.find_element(By.TAG_NAME, 'th').text
                    td = row.find_element(By.TAG_NAME, 'td').text
                    if th == 'Number of reviews':
                        number_reviews = td
                    if th == 'Tax':
                        tax = td
                description_elements = driver.find_elements(By.CSS_SELECTOR, '#product_description + p')
                breadcrumb = driver.find_elements(By.CSS_SELECTOR, 'ul.breadcrumb li')
                dic['Nombre de reviews'] = number_reviews
                dic['Description'] = description_elements[0].text if len(description_elements) > 0 else ''
                dic['Catégorie'] = breadcrumb[2].text if len(breadcrumb) > 2 else ''
                dic['Tax'] = tax
            except:
                pass

        DF = pd.DataFrame(data)
        df = pd.concat([df, DF], axis=0).reset_index(drop=True)

    return df


# Scraping Gaaraas (même code que le notebook)
def scraper_gaaraas(driver, nb_pages):
    df = pd.DataFrame()

    for index_page in range(1, nb_pages + 1):
        url = f'https://www.gaaraas.com/fr/users/dakar-auto?page={index_page}'
        driver.get(url)
        time.sleep(3)
        containers = driver.find_elements(By.CSS_SELECTOR, "a[href*='/vehicle_listings/']")

        if len(containers) == 0:
            break

        data = []
        for container in containers:
            try:
                lines = container.text.split('\n')
                titre = None
                region = None
                prix = None
                kilometrage = None
                boite = None

                for i in range(len(lines)):
                    line = lines[i].strip()
                    if titre is None and line[:4].isdigit() and len(line) > 5:
                        titre = line
                        region = lines[i + 1].strip()
                    if line == 'PRIX':
                        prix = lines[i + 1].strip()
                    if line.startswith('KILOM'):
                        kilometrage = lines[i + 1].strip()
                    if line in ['Automatique', 'Manuelle']:
                        boite = line

                mots = titre.split()
                dic = {
                    'Marque': mots[1],
                    'Modèle': ' '.join(mots[2:]),
                    'Année': mots[0],
                    'Prix': prix,
                    'Kilométrage': kilometrage,
                    'Boîte de vitesse': boite,
                    'Région': region
                }
                data.append(dic)
            except:
                pass

        DF = pd.DataFrame(data)
        df = pd.concat([df, DF], axis=0).reset_index(drop=True)

    return df


# Menu dans la barre latérale
menu = st.sidebar.selectbox('Menu', [
    'Scraper des données',
    'Télécharger les données brutes',
    'Dashboard',
    "Formulaires d'évaluation"
])


# Option 1 : scraper des données
if menu == 'Scraper des données':
    st.subheader('Scraper des données avec Selenium')

    # Choix de la source et du nombre de pages
    source = st.radio('Choisir le site :', ['Books to Scrape', 'Gaaraas'], horizontal=True)

    if source == 'Books to Scrape':
        nb_pages = st.slider('Nombre de pages à scraper', 1, 50, 1)
    else:
        nb_pages = st.slider('Nombre de pages à scraper', 1, 100, 1)

    if st.button('Lancer le scraping'):
        try:
            with st.spinner('Scraping en cours, veuillez patienter...'):
                driver = lancer_driver()

                if source == 'Books to Scrape':
                    df = scraper_books(driver, nb_pages)
                    table = 'Books_scraping_app'
                else:
                    df = scraper_gaaraas(driver, nb_pages)
                    table = 'Gaaraas_scraping_app'

                driver.quit()

            # Enregistrement dans la base de données SQL
            conn = sqlite3.connect('data/data_collection.db')
            df.to_sql(table, conn, index=False, if_exists='append')
            conn.commit()
            conn.close()

            st.success(f'{len(df)} lignes récupérées et enregistrées dans la table {table}')
            st.dataframe(df)

            st.download_button(
                label='Télécharger en CSV',
                data=df.to_csv(index=False).encode('utf-8-sig'),
                file_name='donnees_scrapees.csv',
                mime='text/csv'
            )

        except Exception as e:
            st.error(f'Erreur pendant le scraping : {e}')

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
    st.subheader("Formulaires d'évaluation de l'application")
    st.write("Merci de prendre quelques minutes pour évaluer l'application. Choisissez l'un des deux formulaires :")

    col1, col2 = st.columns(2)
    col1.link_button('Formulaire Kobo', 'https://ee.kobotoolbox.org/x/WQEX5TC3')
    col2.link_button('Formulaire Google Forms', 'https://docs.google.com/forms/d/e/1FAIpQLSfi8Oto2PT9giEKVRtVg5mR55SraWoXzjhJpd4dTQgGGnenww/viewform')
