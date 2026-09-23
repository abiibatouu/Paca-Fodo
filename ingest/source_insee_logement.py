import os
import zipfile
import requests
import pandas as pd

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
RAW_DIR = os.path.join(SCRIPT_DIR, "../data_brut")
URL = "https://www.insee.fr/fr/statistiques/fichier/8202349/base-cc-logement-2021_csv.zip"
NOM_FICHIER = "base-cc-logement-2021_csv.zip"
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
MAX_TENTATIVES = 3


def fichier_valide(chemin):
    if not os.path.exists(chemin):
        return False
    if not zipfile.is_zipfile(chemin):
        return False
    try:
        with zipfile.ZipFile(chemin) as archive:
            noms = archive.namelist()
            csvs = [n for n in noms if n.lower().endswith(".csv") and "meta" not in n.lower()]
            return len(csvs) > 0
    except (zipfile.BadZipFile, OSError):
        return False


def telecharger():
    os.makedirs(RAW_DIR, exist_ok=True)
    chemin = os.path.join(RAW_DIR, NOM_FICHIER)

    if fichier_valide(chemin):
        print(f"[OK] Archive déjà valide : {NOM_FICHIER}")
        return chemin

    if os.path.exists(chemin):
        print(f"[!] Ancienne archive invalide détectée, remplacement requis : {NOM_FICHIER}")
        os.remove(chemin)

    chemin_partiel = chemin + ".part"
    for tentative in range(1, MAX_TENTATIVES + 1):
        print(f"[...] Téléchargement de {NOM_FICHIER} (tentative {tentative}/{MAX_TENTATIVES})...")
        try:
            reponse = requests.get(
                URL,
                headers=HEADERS,
                stream=True,
                timeout=(30, 600),
            )
            reponse.raise_for_status()

            with open(chemin_partiel, "wb") as fichier:
                for morceau in reponse.iter_content(1 << 20):
                    if morceau:
                        fichier.write(morceau)
            reponse.close()

            if fichier_valide(chemin_partiel):
                os.replace(chemin_partiel, chemin)
                print(f"[OK] Téléchargement terminé et archive validée : {NOM_FICHIER}")
                return chemin

            print("[!] Fichier téléchargé mais ZIP invalide ou incomplet.")
        except requests.RequestException as erreur:
            print(f"[!] Erreur réseau : {erreur}")
        finally:
            if os.path.exists(chemin_partiel):
                os.remove(chemin_partiel)

    raise RuntimeError(
        f"Impossible de télécharger une archive ZIP valide après {MAX_TENTATIVES} tentatives : {URL}"
    )


def lire_csv_zip(chemin):
    with zipfile.ZipFile(chemin) as archive:
        membres = [n for n in archive.namelist() if n.lower().endswith(".csv") and "meta" not in n.lower()]
        if not membres:
            raise ValueError(f"Aucun CSV dans l'archive {chemin}")
        membre = membres[0]
        return pd.read_csv(archive.open(membre), sep=";", low_memory=False, encoding="latin-1")


if __name__ == "__main__":
    fichier = telecharger()
    df = lire_csv_zip(fichier)
    print(f"[OK] Fichier téléchargé : {fichier}")
    print(f"\nColonnes : {list(df.columns[:15])}")
    print(f"Lignes : {len(df):,}")
    