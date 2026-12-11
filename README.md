# AMS-Extraction-Personnages
Projet AMS - Extraction automatique de réseaux de personnages - M1 ILSEN - Sabrina Rahaoui et Salma Alaoui

# AMS – Extraction automatique de réseaux de personnages

Sabrina Rahaoui et Salma Alaoui  
Master 1 ILSEN – 2026/2027

## 1. Installation

Cloner le dépôt GitHub :

```bash
git clone https://github.com/salmaAla/AMS-Extraction-Personnages.git
cd AMS-Extraction-Personnages
```

Créer et activer un environnement virtuel Python :

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Installer les bibliothèques nécessaires :

```bash
python -m pip install networkx pypdf
```

## 2. Récupération des corpus

Le corpus d'évaluation est disponible sur Kaggle :

https://www.kaggle.com/competitions/reseaux-de-personnages-de-fondation-session-4/data

Après téléchargement et décompression, placer les fichiers à la racine du projet en respectant l'organisation suivante :

```text
reseaux-de-personnages-de-fondation-session-4/
├── prelude_a_fondation/
└── les_cavernes_d_acier/
```

Les cinq fichiers PDF de pages impaires fournis par l'enseignant doivent être placés dans le dossier `corpus/`, en conservant leurs noms d'origine.

## 3. Exécution du programme

Les commandes suivantes doivent être exécutées depuis la racine du projet.

### Extraction des personnages et résolution des alias

```bash
python generer_json_v2.py
```

Cette commande génère les 37 fichiers JSON dans le dossier `intermediate_v2/`.

### Construction des graphes et génération de la soumission Kaggle

```bash
python -m src.graphes
```

Les résultats sont enregistrés dans le dossier `results/` :

- `chapitres/` : les 37 graphes de chapitre au format GraphML.
- `livres/` : les deux graphes des livres du corpus d'évaluation.
- `soumission.csv` : le fichier à déposer sur Kaggle.

### Construction des graphes des cinq livres du corpus Fondation

```bash
python -m src.graphes_corpus
```

Les cinq graphes sont enregistrés dans le dossier `results/corpus/`.

## 4. Exécution des tests

```bash
python -m unittest discover -s tests -v
```

## 5. Documentation

- [Extraction des personnages](README_extraction.md)
- [Co-occurrences et construction des graphes](README_graphes.md)
- [Analyse des réseaux du corpus Fondation](ANALYSE_CORPUS.md)
