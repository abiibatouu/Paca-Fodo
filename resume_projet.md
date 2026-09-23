# Résumé du projet de fouille de données PACA

## 1. Objectif du projet

Le vrai objectif du projet est de regrouper les communes et EPCI de la région Provence-Alpes-Côte d’Azur (PACA) en un nombre restreint de profils homogènes de vulnérabilité socio-économique et de tension sur le logement, à partir d’une base multi-source.

Il s’agit d’un projet de clustering non supervisé, sans catégories imposées a priori. L’objectif est ensuite de caractériser chaque cluster, par exemple :

- villes touristiques à forte tension immobilière,
- villes industrielles en déclin,
- territoires avec un fort maillage de logement social,
- communes plus fragiles sur le plan socio-économique.

Cette analyse doit permettre de tirer des recommandations utiles pour la répartition des ressources sociales et l’implantation des dispositifs d’aide.

---

## 2. Données sources collectées

### Source INSEE

- comparateur.parquet
- base-cc-logement-2021_csv.zip
- base-cc-diplomes-formation-2021_csv.zip
- base-cc-emploi-pop-active-2021_csv.zip

Ces fichiers ont servi à construire des variables par commune PACA, notamment :

- population,
- taux de vacance,
- part de propriétaires / locataires,
- part de logements HLM,
- part de personnes diplômées de l’enseignement supérieur,
- taux de chômage / part de population active,
- structure de l’emploi par type d’activité.

### Source loyers

- loyers_appartements_2024.csv

Cette source donne le loyer moyen au m² pour les communes, et a servi à construire :

- loyer_m2_appart

### Source LOVAC

- lovac_communes.csv

Cette source a servi à construire :

- taux_vacance_privee_2ans

### Sources Federation / Fondation

Les fichiers dans les dossiers correspondants sont des données de synthèse / publication / indicateurs. Elles ne sont pas directement construites au niveau commune comme les sources INSEE, mais elles apportent une dimension plus territoriale et qualitative :

- indicateurs,
- synthèse territoriale,
- publications brutes,
- articles / textes / sources liés à des territoires.

---

## 3. Ce qui a été fait

### 3.1. Scripts de collecte

Les scripts de [ingest](ingest) ont permis de télécharger les fichiers de données brutes dans [data_brut](data_brut).

Parmi eux :

- [ingest/source_insee_logement.py](ingest/source_insee_logement.py)
- [ingest/source_insee_diplomes.py](ingest/source_insee_diplomes.py)
- [ingest/source_emploie.py](ingest/source_emploie.py)
- [ingest/source_loyers.py](ingest/source_loyers.py)
- [ingest/source_lovac.py](ingest/source_lovac.py)

### 3.2. Construction des fichiers Parquet nettoyés

Les fichiers suivants ont été générés dans [data_clean](data_clean) :

- comparateur_paca.parquet
- logement_paca.parquet
- diplomes_paca.parquet
- emploi_paca.parquet
- loyers_paca.parquet
- lovac_paca.parquet

Ils correspondent à une première étape de nettoyage et d’agrégation des données par commune PACA.

### 3.3. Notebook de table finale PACA

Le notebook [exploration/table_finale_paca.ipynb](exploration/table_finale_paca.ipynb) réunit ces fichiers et construit une table finale en fusionnant les variables par `code_commune`.

La table finale contient notamment :

- code_commune
- commune
- departement
- population
- nb_logements
- nb_res_principales
- taux_vacance
- part_proprietaires
- part_locataires
- part_hlm
- part_diplomes_sup
- emploi_forme_2
- loyer_m2_appart
- taux_vacance_privee_2ans

### 3.4. Analyse des données Federation / Fondation

Une recherche a montré que ces fichiers ne sont pas structurés comme les autres sources :

- ils contiennent surtout `territoire`, `valeur`, `unite`, `date`, `titre`, `phrase`, `source`
- ils ne possèdent pas directement `code_commune`
- ils sont donc plus adaptés à une exploitation en table d’indicateurs territoriaux qu’à une fusion directe sur la table commune.

---

## 4. Ce qui reste à faire

### 4.1. Valider la table finale PACA

Il faut encore vérifier :

- les valeurs manquantes,
- les doublons,
- la qualité des variables,
- la cohérence du tri par population,
- l’absence de colonnes inutiles ou redondantes.

### 4.2. Exploiter les données Federation / Fondation

Il faut maintenant :

- normaliser les valeurs de `territoire`,
- repérer la bonne clé de jointure,
- éventuellement créer une table de correspondance territoire / département / commune,
- décider si on les intègre dans la table commune ou si on les garde comme table annexe.

### 4.3. Analyse descriptive

Une fois la base construite, il faut analyser :

- les communes avec le loyer le plus élevé,
- les départements les plus contrastés,
- les corrélations entre diplôme, loyer et vacance,
- les communes présentant un risque de tension locative.

### 4.4. Rédaction du rapport final

L’aboutissement attendu est un rapport structuré qui répondra à la question de recherche sur les inégalités / tensions / profils de logement dans les communes PACA.

---

## 5. Point de situation actuel

Le projet est bien avancé :

- les données brutes sont collectées,
- les traitements de base sont faits,
- les Parquet nettoyés sont présents,
- la table finale PACA est en place,
- les données Federation/Fondation sont identifiées comme des indicateurs territoriaux à intégrer avec une logique différente.

La prochaine étape logique consiste à :

1. valider la table PACA,
2. préparer les données Fondation/Fédération en table territoriale,
3. lancer l’analyse descriptive et interprétative.
