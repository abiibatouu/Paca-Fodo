import os
import zipfile
import requests

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
RAW_DIR = os.path.normpath(os.path.join(SCRIPT_DIR, "..", "data_brut"))
URL = "https://www.insee.fr/fr/statistiques/fichier/8202319/base-cc-diplomes-formation-2021_csv.zip"
NOM_FICHIER = "base-cc-diplomes-formation-2021_csv.zip"
CHEMIN_ZIP = os.path.join(RAW_DIR, NOM_FICHIER)
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
    "Accept": "application/zip, application/octet-stream, */*",
    "Accept-Encoding": "identity",
}
MAX_TENTATIVES = 3


def fichier_valide(chemin):
    if not os.path.exists(chemin):
        return False
    if os.path.getsize(chemin) < 4_000:
        return False
    try:
        with open(chemin, "rb") as f:
            entete = f.read(4)
        if entete != b"PK\x03\x04":
            return False

        with zipfile.ZipFile(chemin) as archive:
            noms = archive.namelist()
            csvs = [n for n in noms if n.lower().endswith(".csv") and "meta" not in n.lower()]
            return len(csvs) > 0
    except (zipfile.BadZipFile, OSError, ValueError):
        return False


def telecharger():
    os.makedirs(RAW_DIR, exist_ok=True)

    if fichier_valide(CHEMIN_ZIP):
        print(f"[OK] ZIP valide déjà présent : {CHEMIN_ZIP}")
        return CHEMIN_ZIP

    if os.path.exists(CHEMIN_ZIP):
        print(f"[WARN] ZIP invalide, suppression puis redownload : {CHEMIN_ZIP}")
        os.remove(CHEMIN_ZIP)

    chemin_partiel = CHEMIN_ZIP + ".part"
    session = requests.Session()

    for tentative in range(1, MAX_TENTATIVES + 1):
        print(f"[...] Téléchargement de {NOM_FICHIER} (tentative {tentative}/{MAX_TENTATIVES})...")
        try:
            response = session.get(
                URL,
                headers=HEADERS,
                stream=True,
                timeout=(20, 180),
                allow_redirects=True,
            )

            ctype = response.headers.get("Content-Type", "")
            if response.status_code != 200 or "text/html" in ctype.lower() or "application/json" in ctype.lower():
                print(f"[!] Réponse inattendue : statut={response.status_code}, content-type={ctype}")
                if "text" in ctype.lower():
                    print(response.text[:300].replace("\n", " ")[:300])
                response.close()
                continue

            with open(chemin_partiel, "wb") as f:
                for chunk in response.iter_content(1024 * 1024):
                    if chunk:
                        f.write(chunk)

            response.close()

            if fichier_valide(chemin_partiel):
                os.replace(chemin_partiel, CHEMIN_ZIP)
                print(f"[OK] Téléchargement terminé et archive validée : {NOM_FICHIER}")
                return CHEMIN_ZIP

            print("[!] Fichier téléchargé mais ZIP invalide ou incomplet.")
        except requests.RequestException as erreur:
            print(f"[!] Erreur réseau : {erreur}")
        finally:
            if os.path.exists(chemin_partiel):
                try:
                    os.remove(chemin_partiel)
                except OSError:
                    pass

    raise RuntimeError(
        f"Impossible de télécharger une archive ZIP valide après {MAX_TENTATIVES} tentatives : {URL}"
    )


if __name__ == "__main__":
    telecharger()