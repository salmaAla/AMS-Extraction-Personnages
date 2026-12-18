# Extraction des personnages

## Principe

La partie extraction prépare le texte, sélectionne les noms de personnages, regroupe les alias et conserve leurs positions. Les apostrophes séparent les tokens, les tirets internes sont conservés et les phrases sont découpées sur la ponctuation forte. Les suites de un à trois tokens sont étudiées avec des indices lexicaux et contextuels (majuscules, titres, verbes de parole, contexte pronominal, fréquence et antidictionnaire). Les alias sont regroupés par normalisation de la casse, traitement des titres et rapprochement des formes courtes lorsqu'il n'y a pas d'ambiguïté détectée.

## Versions

- V2 : référentiel construit à l'échelle de chaque livre, puis réutilisé dans chacun de ses chapitres.
- V3 : exclusion de New York et Section Q et regroupement des formes de Baley. Ces corrections sont des exceptions propres au corpus des Cavernes d'acier, et non une reconnaissance universelle.
- Étapes suivantes : enrichissement par les indices de nomination et de contexte humain, récupération des titres et abréviations (R.), noms composés et coupures de ligne, fusion d'identités explicitement rapprochées dans le texte.
- V6 (reconnaissance conservée en V10) : lexique complémentaire pour noms rares ou numérotés, rapprochement heuristique de diminutifs, distinction des fonctions qualifiées et filtrage des impératifs, lieux et titres d'ouvrages. Ces règles peuvent également introduire des faux positifs ou des fusions incorrectes.

Les fichiers `src/ameliorations.py` et `src/ameliorations_v6.py` complètent la méthode initiale ; `src/referentiel.py` contient le référentiel et les exceptions. `src/validation.py` vérifie les positions, les alias et la cohérence des données.

## Format intermédiaire

Un JSON par chapitre contient `chapter_id`, `characters` (identifiant et liste `names`) et `occurrences` (identifiant du personnage, `alias`, `start_token`, `end_token`). Les indices commencent à zéro, les deux bornes sont inclusives. Les alias sont des formes observées dans le chapitre, à la normalisation des espaces près. Les mentions qui se chevauchent sont supprimées avant validation.

## Exécution

Installer les dépendances et placer les textes comme indiqué dans le README principal, puis lancer depuis la racine :

```sh
python generer_json_v6.py
```

Sortie : `intermediate_v6/` (37 fichiers). Les chapitres sont traités dans leur ordre. Les 37 fichiers produits passent la validation. Seul `intermediate_v2/paf0.json` est conservé comme exemple pour un test de co-occurrences. Les chiffres V2 ci-dessous proviennent des résultats de la version initiale.

| Indicateur | V2 | V6 |
|---|---:|---:|
| Chapitres | 37 | 37 |
| Personnages cumulés par chapitre | 287 | 290 |
| Mentions | 2794 | 3003 |
| Score Kaggle | 0,53832 | 0,72336 |

Le nombre de mentions n'est pas une mesure de précision. La reconnaissance V6 est conservée dans la version finale V10, qui obtient 0,74517 en modifiant uniquement la tokenisation des distances. Voir `README_V10.md`.
