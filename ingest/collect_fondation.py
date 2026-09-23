from pathlib import Path
import xml.etree.ElementTree as ET

import pandas as pd
import requests
from bs4 import BeautifulSoup
from requests import RequestException

RAW_DIR = Path(__file__).parent / "../data_brut"
ARTICLES_PATH = RAW_DIR / "fondation_articles_raw.csv"

BASE_URL = "https://www.fondationpourlelogement.fr"
HEADERS = {"User-Agent": "Mozilla/5.0"}
DELAI = 20


def lister_articles():
    """Reuse the local article catalogue when available; otherwise inspect the site sitemap."""
    if ARTICLES_PATH.exists():
        return pd.read_csv(ARTICLES_PATH)

    response = requests.get(f"{BASE_URL}/wp-sitemap-posts-post-1.xml", headers=HEADERS, timeout=DELAI)
    response.raise_for_status()
    racine = ET.fromstring(response.content)
    urls = sorted({element.text.strip() for element in racine.iter() if element.tag.endswith("loc") and element.text})
    return pd.DataFrame({"url": urls})


def lire_article(url):
    response = requests.get(url, headers=HEADERS, timeout=(10, DELAI))
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")
    contenu = soup.select_one("article") or soup.select_one("main") or soup.body
    return contenu.get_text(" ", strip=True) if contenu else ""


def collecter():
    """Collect article metadata and full text, then save the raw source."""
    articles = lister_articles()
    if "texte" not in articles.columns:
        articles["texte"] = ""

    textes_manquants = articles["texte"].isna() | articles["texte"].astype(str).str.strip().eq("")
    if not textes_manquants.any():
        return articles

    for index, article in articles.iterrows():
        if pd.isna(article["texte"]) or not str(article["texte"]).strip():
            try:
                articles.loc[index, "texte"] = lire_article(article["url"])
            except RequestException as erreur:
                print(f"Article ignore ({index + 1}/{len(articles)}) : {erreur}")
                continue
            articles.to_csv(ARTICLES_PATH, index=False, encoding="utf-8-sig")
            print(f"Article collecte ({index + 1}/{len(articles)})")

    articles.to_csv(ARTICLES_PATH, index=False, encoding="utf-8-sig")
    return articles


if __name__ == "__main__":
    articles = collecter()
    print(f"articles: {len(articles)}")
    print(f"colonnes collectees: {articles.columns.tolist()}")

# Ce script récupère les URLs des articles du site de la Fondation pour le logement
# à partir du sitemap XML WordPress : wp-sitemap-posts-post-1.xml.
# Il télécharge ensuite chaque article, extrait le texte principal du HTML
# avec BeautifulSoup, puis enregistre le résultat dans un fichier CSV
# contenant deux colonnes : url et texte.
#
# L'objectif est de constituer une base de données brute de contenus
# textuels à partir des publications du site, afin de pouvoir les analyser
# ultérieurement (fouille de texte, thématiques, comparaison, etc.).
#
# Si le fichier CSV existe déjà, le script le réutilise pour éviter de
# re-télécharger les articles déjà collectés.