# Profils de vulnérabilité des communes de la région PACA

Projet de Fouille de données – M2 SID, Aix-Marseille Université, 2026-2027
Lina Barbare, Elodie Ishimwe, Abibatou Ndiaye

## Objectif

Le sans-abrisme n'est pas mesuré à l'échelle communale. On caractérise donc les communes de la région PACA par les deux facteurs qui y exposent : la **fragilité socio-économique** des habitants et la **tension sur le logement**.

Le projet regroupe les communes en 4 à 6 profils de vulnérabilité avec des méthodes de clustering non supervisé (K-Means, CAH, DBSCAN), puis décrit chaque profil pour aider à mieux répartir les dispositifs d'aide sociale (maraudes, places d'hébergement d'urgence, veille sociale).

## Organisation du dépôt

```
ingest/        scripts de téléchargement, de scraping et d'appel d'API
data_brut/     fichiers bruts téléchargés
data_clean/    fichiers nettoyés, une table par source + les tables finales
exploration/   notebooks de nettoyage, d'analyse et de clustering
```

## Sources de données

| Source | Accès | Ce qu'on en tire | Usage |
|---|---|---|---|
| INSEE – Comparateur de territoires | téléchargement | population, superficie, niveau de vie médian, taux de pauvreté | clustering |
| INSEE – Base logement 2021 | téléchargement | vacance, propriétaires / locataires, HLM, suroccupation | clustering |
| INSEE – Base diplômes 2021 | téléchargement | part de diplômés du supérieur | clustering |
| INSEE – Base emploi 2021 | téléchargement | taux d'activité, taux de chômage | clustering |
| data.gouv – Carte des loyers 2024 | téléchargement | loyer moyen au m² (appartements) | clustering |
| data.gouv – LOVAC | téléchargement | vacance de plus de 2 ans dans le parc privé | clustering |
| Fondation pour le Logement | scraping (BeautifulSoup) | faits chiffrés sur le mal-logement en PACA | interprétation |
| Fédération des acteurs de la solidarité | API REST WordPress | publications sur l'hébergement et le 115 | contexte |
| DREETS PACA | parsing PDF (pdfplumber) | recours au 115 par département (2024) | interprétation et validation |

Les sources Fondation, Fédération et DREETS sont départementales, régionales ou nationales : elles n'entrent pas dans le clustering des communes (6 valeurs pour 100 communes), mais servent à interpréter et valider les profils.

## Notebooks (dans l'ordre)

| Notebook | Rôle | Sortie |
|---|---|---|
| `exploration_comparateur`, `logement`, `3_exploration_diplomes`, `exploration_emploie`, `loyer_appartement`, `lovac_communes` | nettoyage de chaque source INSEE / data.gouv | `data_clean/*_paca.parquet` |
| `table_finale_paca` | fusion des sources et sélection des 100 communes les plus peuplées | `table_finale_paca.parquet` |
| `fondation` | extraction des chiffres des articles scrapés | `data_clean/fondation/` |
| `federation` | extraction des chiffres des publications de la FAS | `data_clean/federation/` |
| `dreets` | extraction des tableaux du 115 par département | `data_clean/dreets/dreets_115_departements.csv` |
| `analyse_exploratoire` | distributions, valeurs extrêmes, communes atypiques | — |
| `choix_variables` | corrélations, choix et transformation des variables | `table_clustering.parquet` |
| `clustering` | standardisation, ACP, K-Means, CAH, DBSCAN | `scores_acp.parquet` (en cours) |

## Ce qui est fait

1. **Collecte** : toutes les sources sont téléchargées, scrapées ou interrogées par API (`ingest/`, résultats dans `data_brut/`).

2. **Nettoyage par source** : chaque source est filtrée sur les 946 communes de PACA et enregistrée dans `data_clean/`.

3. **Table finale** (`table_finale_paca.ipynb`) : fusion sur le code commune ; Marseille recalculée à partir de ses 16 arrondissements (loyer, vacance privée) ; sélection des 100 communes les plus peuplées (seuil : 9 408 habitants) ; une seule valeur manquante (vacance privée de Mandelieu), remplacée par la médiane. Résultat : **100 communes × 27 colonnes, sans valeur manquante**.

4. **Sources textuelles et PDF**
   - **Fondation** : extraction des nombres avec leur phrase d'origine, rattachement à un territoire (mots entiers, accents retirés) et à un thème ; suppression du bloc « articles récents / dons » récupéré par erreur à la fin de chaque article. Une sélection de faits PACA vérifiés est conservée pour le rapport.
   - **Fédération** : même méthode ; la source est essentiellement nationale (14 indicateurs PACA sur 899) et sert au contexte.
   - **DREETS** : lecture des deux tableaux départementaux du PDF par la position des mots (`extract_words`), contrôles de cohérence, chiffres ramenés à 1 000 habitants.

5. **Analyse exploratoire** (`analyse_exploratoire.ipynb`) : distributions, tableau d'alertes (asymétrie, valeurs extrêmes selon la règle de l'IQR), boîtes à moustaches, communes extrêmes. Les valeurs extrêmes correspondent à des situations réelles (Beausoleil, Tarascon) et sont conservées.

6. **Choix des variables** (`choix_variables.ipynb`, 4 étapes)
   - *Pertinence* : on écarte les effectifs (population, logements…), qui mesurent la taille et non le profil.
   - *Redondance* (seuil |r| > 0,85) : on retire `part_proprietaires` (r = −1 avec les locataires) et `mediane_niveau_vie` (r = −0,91 avec la pauvreté) ; pauvreté et chômage (0,86) sont tous deux conservés.
   - *Qualité* : log sur les variables d'asymétrie > 1,5 (densité, suroccupation, vacance privée) ; création de `part_res_secondaires` pour capter le profil touristique.
   - *Équilibre* : 4 variables socio-économiques, 7 logement, 1 territoriale.

   Résultat : `table_clustering.parquet`, **100 communes × 12 variables**.

7. **Standardisation et ACP** (`clustering.ipynb`)
   - Standardisation (moyenne 0, écart-type 1) : avant, les écarts-types allaient de 0,47 à 14,8.
   - ACP : **4 axes retenus** (77,7 % de la variance ; Kaiser et coude indiquent 3, F4 = 0,95 est conservé car il porte le profil industriel).

   | Axe | Variance | Interprétation |
   |---|---|---|
   | F1 | 39,5 % | fragilité socio-économique |
   | F2 | 21,1 % | tension immobilière urbaine |
   | F3 | 9,3 % | tourisme résidentiel (stations balnéaires vs villes denses à HLM) |
   | F4 | 7,9 % | villes tertiaires vs villes industrielles |

## Où on en est

L'ACP est terminée. Les communes forment un nuage continu plutôt que des groupes nettement séparés, avec quelques communes atypiques (Beausoleil, Cannes, Avignon).

## Prochaines étapes

1. **K-Means** sur les 4 axes de l'ACP : choix de k (méthode du coude, score de silhouette).
2. **CAH** (méthode de Ward, dendrogramme).
3. **DBSCAN** (repérage des communes atypiques).
4. **Comparaison** des trois partitions (indice de Rand ajusté), et vérification avec un K-Means sur les 12 variables standardisées.
5. **Interprétation** des clusters : valeurs brutes moyennes par cluster, faits de la Fondation, croisement avec le 115 par département (DREETS).
6. **Rapport** et soutenance.

## Limites identifiées

- La sélection des 100 communes les plus peuplées sous-représente les départements alpins (4 communes sur 100) : les profils décrivent surtout la PACA urbaine et littorale.
- Les variables ne datent pas toutes de la même année (INSEE 2021, loyers 2024, LOVAC).
- Le taux de vacance très bas de certaines communes balnéaires (0,2 % à La Londe-les-Maures) s'explique probablement par le classement des logements inoccupés en résidences secondaires.
- L'extraction automatique des chiffres dans les textes laisse un bruit résiduel : seuls les chiffres relus dans leur phrase d'origine sont cités.

## Installation

```
pip install -r requirements
```

## Structure du projet (version sûre)

Le projet est déjà fonctionnel, donc le rangement doit se faire sans casser les chemins utilisés dans les notebooks.

La structure recommandée pour la suite est la suivante :

```text
projet_fouille/
├── data/
│   ├── raw/
│   ├── clean/
│   ├── processed/
│   └── README.md
├── docs/
│   └── project_structure.md
├── notebooks/
│   └── README.md
├── outputs/
├── src/
│   └── project_paths.py
├── data_brut/
├── data_clean/
├── exploration/
├── ingest/
├── README.md
├── requirements
├── resume_projet.md
└── .gitignore
```

Les dossiers historiques (`data_brut/`, `data_clean/`, `exploration/`) sont conservés pour garantir la compatibilité avec les fichiers existants. Les nouveaux dossiers permettent d’organiser le projet sans casser le pipeline actuel.

### Sécurité des chemins

Éviter les concaténations de chaînes comme :

```python
dossier + "comparateur_paca.parquet"
```

Préférer :

```python
from pathlib import Path
import pandas as pd

root = Path.cwd()
path = root / "data_clean" / "comparateur_paca.parquet"
df = pd.read_parquet(path)
```

ou, si on veut un helper du projet :

```python
from src.project_paths import legacy_clean_file

path = legacy_clean_file("comparateur_paca.parquet")
```

Cette méthode évite les erreurs de chemin si le notebook est relancé depuis un autre dossier ou si le projet est réorganisé plus tard.
