from pathlib import Path
import time

import pandas as pd
import requests
from bs4 import BeautifulSoup

RAW_DIR = Path(__file__).parent / "../data_brut" / "federation"
PUBLICATIONS_PATH = RAW_DIR / "federation_publications_raw.csv"
DREETS_PATH = RAW_DIR / "thema-13-nov-25-2.pdf"

API = "https://www.federationsolidarite.org/wp-json/wp/v2"
DREETS_PDF = "https://paca.dreets.gouv.fr/sites/paca.dreets.gouv.fr/IMG/pdf/thema-13-nov-25-2.pdf"
HEADERS = {"User-Agent": "Mozilla/5.0"}
TIMEOUT = (10, 60)


def get(url, **params):
    response = requests.get(url, params=params, headers=HEADERS, timeout=TIMEOUT)
    response.raise_for_status()
    time.sleep(0.2)
    return response


def lister(type_contenu):
    publications = []
    page = 1
    while True:
        response = requests.get(
            f"{API}/{type_contenu}",
            params={
                "per_page": 100,
                "page": page,
                "_fields": "id,date,link,title,content",
            },
            headers=HEADERS,
            timeout=TIMEOUT,
        )
        if response.status_code == 400:
            # WordPress renvoie 400 quand la page demandee depasse le total.
            break
        response.raise_for_status()
        time.sleep(0.2)
        elements = response.json()
        if not elements:
            break
        publications.extend(elements)
        print(f"{type_contenu} page {page}: {len(elements)} publications")
        page += 1
    return publications


def analyser(item, type_contenu):
    contenu = BeautifulSoup(item["content"]["rendered"], "html.parser")
    titre = BeautifulSoup(item["title"]["rendered"], "html.parser").get_text(" ", strip=True)
    texte = contenu.get_text(" ", strip=True)
    liens_pdf = sorted({
        lien["href"].split("#")[0]
        for lien in contenu.select("a[href]")
        if ".pdf" in lien["href"].lower()
    })
    return {
        "id": item["id"],
        "type": type_contenu,
        "date": item["date"][:10],
        "titre": titre,
        "url": item["link"],
        "liens_pdf": " | ".join(liens_pdf),
        "texte": texte,
    }


def telecharger_dreets():
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    if DREETS_PATH.exists():
        return DREETS_PATH
    response = get(DREETS_PDF)
    DREETS_PATH.write_bytes(response.content)
    return DREETS_PATH


def collecter():
    if PUBLICATIONS_PATH.exists():
        publications = pd.read_csv(PUBLICATIONS_PATH)
    else:
        lignes = []
        for type_contenu in ["ressource", "article"]:
            for item in lister(type_contenu):
                lignes.append(analyser(item, type_contenu))
        publications = pd.DataFrame(lignes).drop_duplicates(subset=["url"])
        RAW_DIR.mkdir(parents=True, exist_ok=True)
        publications.to_csv(PUBLICATIONS_PATH, index=False, encoding="utf-8-sig")

    dreets = telecharger_dreets()
    return publications, dreets


if __name__ == "__main__":
    publications, dreets = collecter()
    print(f"Publications collectees: {len(publications)}")
    print(f"PDF DREETS: {dreets}")
