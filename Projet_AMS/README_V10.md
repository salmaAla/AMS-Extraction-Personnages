# Version finale V10 — distance avec ponctuation

La V10 conserve intégralement les 37 JSON V6, les 290 nœuds, leurs alias et les 3 003 mentions. La reconnaissance des personnages n'est pas modifiée.

Dans `src/graphes_ponctuation.py`, les indices lexicaux des occurrences sont convertis en indices de tokens à partir de leurs positions de caractères dans les textes originaux. La nouvelle tokenisation compte les mots, les nombres consécutifs et les caractères non blancs restants (notamment la ponctuation), avec conservation des tirets internes aux mots. La distance est toujours mesurée de la fin de la première mention au début de la suivante, avec un seuil inclusif de 25 tokens. Le comptage et la pondération sont ceux de la V6.

## Reproduction

Depuis la racine du projet après installation des dépendances :

```sh
python -m unittest discover -s tests -v
python generer_json_v6.py
python -m src.graphes_ponctuation
```

La sortie finale est `results_v10/soumission.csv`. Les résultats V6 restent disponibles pour comparaison. Les cinq graphes PDF sont produits par le pipeline de base, séparément.

| Indicateur | V6 | V10 |
|---|---:|---:|
| Chapitres | 37 | 37 |
| Nœuds | 290 | 290 |
| Mentions | 3003 | 3003 |
| Arêtes | 429 | 382 |
| Poids cumulé | 1778 | 1364 |
| Nœuds isolés | 16 | 24 |
| Score Kaggle | 0,72336 | 0,74517 |

Le passage à V10 supprime 47 arêtes ; les ensembles d'arêtes changent dans 20 chapitres. Le gain est de 0,02181 sur Kaggle. Cela suggère une amélioration de l'appariement des liens, mais ne permet pas de déterminer lesquels des liens supprimés étaient incorrects. La quatrième place est celle observée le 15 décembre 2026, non le classement final.

29 tests réussis, dont quatre tests de conversion des indices. Les 37 graphes concordent avec un comptage exhaustif des paires admissibles. Deux générations du CSV sont identiques (SHA-256 : `714d9ad99515b379fa4eb595ebeb23774eedc23cf8f5a26ee4d2983f367f8d74`).
