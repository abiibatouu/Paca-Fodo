import os
import pandas as pd
import requests

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
RAW_DIR = os.path.join(SCRIPT_DIR, "../data_brut")
URL = "https://www.insee.fr/fr/statistiques/fichier/2521169/comparateur.parquet"
NOM_FICHIER = "comparateur.parquet"

def telecharger():
    os.makedirs(RAW_DIR, exist_ok=True)
    chemin = os.path.join(RAW_DIR, NOM_FICHIER)
    if os.path.exists(chemin):
        print(f"[OK] Fichier déjà présent : {NOM_FICHIER}")
        return chemin
    print(f" Téléchargement de {NOM_FICHIER}...")
    res = requests.get(URL, headers={"User-Agent": "Mozilla/5.0"}, stream=True, timeout=600)
    res.raise_for_status()
    with open(chemin, "wb") as f:
        for chunk in res.iter_content(1 << 20):
            f.write(chunk)
    print(f"[OK] Téléchargement terminé : {NOM_FICHIER}")
    return chemin


if __name__ == "__main__":
    fichier = telecharger()