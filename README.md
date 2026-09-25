# Profils de vulnérabilité des communes de la région PACA

Projet de Fouille de données – M2 SID, Aix-Marseille Université, 2026-2027
Lina Barbare, Elodie Ishimwe, Abibatou Ndiaye

## Objectif

Regrouper les communes de la région PACA en 4 à 6 profils de vulnérabilité (situation sociale et économique, tension sur le logement) avec des méthodes de clustering non supervisé (K-Means, CAH, DBSCAN), puis décrire chaque profil pour aider à mieux répartir les dispositifs d'aide sociale.

## Organisation du dépôt

```
ingest/        scripts de téléchargement et de scraping
data_brut/     fichiers bruts téléchargés
data_clean/    fichiers nettoyés, une table par source + la table finale
exploration/   notebooks de nettoyage et d'analyse
```

## Sources de données

| Source | Accès | Ce qu'on en tire |
|---|---|---|
| INSEE – Comparateur de territoires | téléchargement | population, superficie, niveau de vie médian, taux de pauvreté |
| INSEE – Base logement 2021 | téléchargement | vacance, propriétaires / locataires, HLM, suroccupation |
| INSEE – Base diplômes 2021 | téléchargement | part de diplômés du supérieur |
| INSEE – Base emploi 2021 | téléchargement | taux d'activité, taux de chômage |
| data.gouv – Carte des loyers 2024 | téléchargement | loyer moyen au m² (appartements) |
| data.gouv – LOVAC | téléchargement | vacance de plus de 2 ans dans le parc privé |
| Fondation pour le logement | scraping (BeautifulSoup) | articles et chiffres sur le mal-logement |
| Fédération des acteurs de la solidarité | API WordPress | publications sur l'hébergement et le 115 |
| DREETS PACA | PDF | recours au 115 par département (2024) |

## Ce qui est fait

1. **Collecte** : toutes les sources sont téléchargées ou scrapées (`ingest/`, résultats dans `data_brut/`).
2. **Nettoyage par source** : chaque source est filtrée sur les 946 communes de PACA et enregistrée dans `data_clean/`.
3. **Table finale** (`exploration/table_finale_paca.ipynb`) :
   - fusion de toutes les sources INSEE et data.gouv sur le code commune ;
   - Marseille : loyer et vacance privée recalculés à partir des 16 arrondissements ;
   - sélection des 100 communes les plus peuplées ;
   - ajout du département et de la densité ;
   - une seule valeur manquante (vacance privée de Mandelieu), remplacée par la médiane.

   Résultat : `data_clean/table_finale_paca.parquet` (et `.csv`), **100 communes × 27 colonnes, sans valeur manquante**.

## Contenu de la table finale

- **Identifiants** : code_commune, commune, departement
- **Population** : population, superficie, densite, naissances, deces
- **Social et économique** : mediane_niveau_vie, taux_pauvrete_60, part_diplomes_sup, taux_activite, taux_chomage, population_15_64, actifs_15_64, chomeurs_15_64, emploi_forme_2
- **Logement** : logements, nb_logements, nb_res_principales, taux_vacance, part_proprietaires, part_locataires, part_hlm, taux_suroccupation, loyer_m2_appart, taux_vacance_privee_2ans

## Où on en est

Les données par commune sont prêtes. Les données Fondation, Fédération et DREETS ne sont pas encore exploitées : elles sont au niveau du département ou de la région, pas de la commune.

## Prochaines étapes

1. Extraire du PDF DREETS les indicateurs du 115 par département.
2. Décider comment utiliser les données Fondation / Fédération (variables du clustering ou simple aide à l'interprétation).
3. Analyse exploratoire : distributions, corrélations, choix des variables.
4. Standardisation, puis clustering (K-Means, CAH, DBSCAN) et ACP.
5. Description des profils obtenus et rédaction du rapport.

## Installation

```
pip install -r requirements
```
