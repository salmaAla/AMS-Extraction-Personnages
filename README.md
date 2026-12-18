# Extraction automatique de réseaux de personnages — AMS

Sabrina Rahaoui et Salma Alaoui — M1 ILSEN, 2026–2027.

Le programme identifie les personnages, regroupe leurs alias puis construit des graphes de co-occurrences dans des textes littéraires. Sabrina s'est occupée principalement de l'extraction et des alias ; Salma, du calcul des co-occurrences, des graphes et de l'export.

**Version finale : V10**, score Kaggle **0,74517**, quatrième place observée le 15 décembre 2026. La V10 conserve les personnages et les alias de V6 (0,72336) et modifie uniquement la tokenisation utilisée pour calculer la distance de 25 tokens. Le fichier final est [soumission.csv](soumission.csv).

## Installation

Depuis la racine du dépôt, entrez dans le dossier du projet et créez un environnement avec Python 3.12 ou une version compatible. Exécutez toutes les commandes suivantes dans `Projet_AMS/`.

```sh
cd Projet_AMS
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Les versions de NetworkX et pypdf sont fixées dans `requirements.txt`. La V10 a été vérifiée sous Python 3.13.5 ; les 25 tests de la V6 avaient aussi été exécutés sous Python 3.14.7 sur le Mac de Sabrina.

## Données d'entrée

Les textes doivent être récupérés depuis la [compétition Kaggle session 4](https://www.kaggle.com/competitions/reseaux-de-personnages-de-fondation-session-4/data) et auprès de l'enseignant pour les PDF. Le dépôt public ne redistribue pas les textes originaux. Les placer selon cette arborescence :

```text
reseaux-de-personnages-de-fondation-session-4/
  prelude_a_fondation/chapter_1.txt.preprocessed ... chapter_19.txt.preprocessed
  les_cavernes_d_acier/chapter_1.txt.preprocessed ... chapter_18.txt.preprocessed
corpus/
  Fondation_impaires.pdf
  Fondation_et_empire_impaires.pdf
  Fondation_foudroyée_impaires.pdf
  Seconde_Fondation_impaires.pdf
  Terre_et_Fondation_impaires.pdf
```

## Reproduire la version finale

```sh
python -m unittest discover -s tests -v
python generer_json_v6.py
python -m src.graphes_ponctuation
```

La première commande lance les tests ; les deux suivantes produisent les 37 JSON V6 et les 37 graphes de chapitre, deux graphes de livre et le CSV V10. Les textes originaux sont nécessaires pour convertir les positions des mentions en indices de tokens incluant les nombres et la ponctuation. Les JSON et graphes déjà calculés sont livrés pour consultation.

Pour vérifier l'identité du CSV :

```sh
shasum -a 256 results_v10/soumission.csv
```

Empreinte attendue : `714d9ad99515b379fa4eb595ebeb23774eedc23cf8f5a26ee4d2983f367f8d74`.

## Cinq graphes du corpus Fondation

```sh
python -m src.graphes_corpus
```

Les graphes sont écrits dans `results/corpus/`. Cette expérience utilise l'extraction de base et une distance en tokens lexicaux, sans les extensions V6/V10. Les pages impaires sont traitées sans créer de liens à travers les pages manquantes. Voir `ANALYSE_CORPUS.md`.

## Organisation

- `src/` : extraction, alias, référentiel, validation, co-occurrences et export ; `graphes_ponctuation.py` réalise la V10.
- `intermediate_v2/paf0.json` : exemple de référence V2 utilisé par un test de co-occurrences. Les autres résultats V2 ne sont pas inclus ; leur bilan reste dans le tableau de comparaison.
- `intermediate_v6/`, `results_v6/` : extraction retenue et graphes V6 de comparaison (0,72336).
- `results_v10/` : graphes et CSV définitifs (0,74517).
- `results/corpus/` : cinq graphes PDF de l'expérience de base.
- `tests/` : 29 tests automatisés.
- `README_extraction.md`, `README_graphes.md`, `README_V6.md`, `README_V10.md` : détails des méthodes.

Le score Kaggle combine les scores F1 des nœuds et des arêtes. Les annotations officielles ne sont pas disponibles ; les tests locaux ne mesurent donc pas la précision ni le rappel de la reconnaissance des personnages. Les exceptions propres au corpus et les limites sont décrites dans l'article et les documents de méthode.
