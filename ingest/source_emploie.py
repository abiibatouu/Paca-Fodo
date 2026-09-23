import os
import re
import zipfile
import requests
import pandas as pd
from time import sleep
import time


SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
RAW_DIR = os.path.join(SCRIPT_DIR, "../data_brut")
URL = "https://www.insee.fr/fr/statistiques/fichier/8202916/base-cc-emploi-pop-active-2021_csv.zip"
NOM_FICHIER = "base-cc-emploi-pop-active-2021_csv.zip"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
    "Accept": "application/zip, application/octet-stream, */*",
    "Accept-Encoding": "gzip, deflate",  # Permet la compression réseau
}
MAX_TENTATIVES = 3
DEPS_PACA = ["04", "05", "06", "13", "83", "84"]


def fichier_valide(chemin):
    """Validation unique du ZIP"""
    if not os.path.exists(chemin):
        return False
    if os.path.getsize(chemin) < 4_000:
        return False
    try:
        with zipfile.ZipFile(chemin) as archive:
            noms = archive.namelist()
            csvs = [n for n in noms if n.lower().endswith(".csv") and "meta" not in n.lower()]
            return len(csvs) > 0
    except (zipfile.BadZipFile, OSError, ValueError):
        return False


def telecharger():
    os.makedirs(RAW_DIR, exist_ok=True)
    chemin = os.path.join(RAW_DIR, NOM_FICHIER)

    if fichier_valide(chemin):
        print(f"[OK] Archive déjà valide : {NOM_FICHIER}")
        return chemin

    if os.path.exists(chemin):
        print(f"[!] Archive invalide, remplacement requis")
        os.remove(chemin)

    chemin_partiel = chemin + ".part"
    session = requests.Session()

    for tentative in range(1, MAX_TENTATIVES + 1):
        print(f"[...] Tentative {tentative}/{MAX_TENTATIVES}...")
        start = time.time()
         # ... téléchargement ...
        print(f"Temps total : {time.time() - start:.1f}s")
        try:
            # Vérifier les infos du fichier SANS le télécharger
            info = session.head(URL, headers=HEADERS, timeout=10)
            taille_attendue = info.headers.get("Content-Length")
            if taille_attendue:
                print(f"    Taille attendue : {int(taille_attendue) / 1024 / 1024:.1f} MB")

            # Télécharger avec support de reprise
            debut = 0
            if os.path.exists(chemin_partiel):
                debut = os.path.getsize(chemin_partiel)
                print(f"    Reprise depuis {debut / 1024 / 1024:.1f} MB...")

            headers = HEADERS.copy()
            if debut > 0:
                headers["Range"] = f"bytes={debut}-"  # Reprise

            reponse = session.get(
                URL,
                headers=headers,
                stream=True,
                timeout=(10, 60),  # Timeouts réduits
                allow_redirects=True,
            )

            if reponse.status_code not in [200, 206]:  # 206 = partial content
                print(f"[!] Statut {reponse.status_code}")
                continue

            mode = "ab" if debut > 0 else "wb"
            with open(chemin_partiel, mode) as fichier:
                for morceau in reponse.iter_content(1024 * 1024):
                    if morceau:
                        fichier.write(morceau)

            reponse.close()

            if fichier_valide(chemin_partiel):
                os.replace(chemin_partiel, chemin)
                print(f"[OK] Téléchargement terminé ✓")
                return chemin

            print("[!] ZIP téléchargé mais invalide.")

        except requests.RequestException as erreur:
            print(f"[!] Erreur : {erreur}")
            sleep(2 ** tentative)  # Backoff exponentiel
        finally:
            if tentative == MAX_TENTATIVES and os.path.exists(chemin_partiel):
                os.remove(chemin_partiel)

    raise RuntimeError(f"Téléchargement échoué après {MAX_TENTATIVES} tentatives")


if __name__ == "__main__":
    telecharger()