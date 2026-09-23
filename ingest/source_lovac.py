import os
import pandas as pd
import requests



SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
RAW_DIR = os.path.join(SCRIPT_DIR, "../data_brut")
URL = "https://www.data.gouv.fr/api/1/datasets/r/2e0417b4-902d-4c60-90e7-bf5df148cb87"
NOM_FICHIER = "lovac_communes.csv"

def telecharger():
    os.makedirs(RAW_DIR, exist_ok=True)
    chemin = os.path.join(RAW_DIR, NOM_FICHIER)
    if os.path.exists(chemin):
        print(f"[OK] Fichier déjà présent : {NOM_FICHIER}")
        return chemin
    print(f"[...] Téléchargement de {NOM_FICHIER}...")
    res = requests.get(URL, headers={"User-Agent": "Mozilla/5.0"}, stream=True, timeout=600)
    res.raise_for_status()
    with open(chemin, "wb") as f:
        for chunk in res.iter_content(1 << 20):
            f.write(chunk)
    print(f"[OK] Téléchargement terminé : {NOM_FICHIER}")
    return chemin


if __name__ == "__main__":
    fichier = telecharger()
