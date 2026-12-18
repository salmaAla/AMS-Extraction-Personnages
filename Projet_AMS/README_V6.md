# Version V6 — référence de reconnaissance

La V6 conserve la chaîne de traitement de l'étape précédente et ajoute des heuristiques lexicales appliquées aux textes : détection de noms rares à l'aide d'indices humains explicites, reconnaissance de noms numérotés et de formes longues, récupération de noms coupés, rapprochement de diminutifs lorsqu'une correspondance est unique, distinction de fonctions qualifiées et exclusion de certains impératifs ou titres d'ouvrages. Un titre autonome peut être rapproché de son titulaire unique dans le référentiel ; cette hypothèse peut être erronée.

```sh
python generer_json_v6.py
python -m src.graphes --intermediaire intermediate_v6 --destination results_v6
python -m unittest discover -s tests -v
```

37 chapitres, 290 nœuds cumulés, 3003 mentions, 429 arêtes, 1778 co-occurrences et 16 nœuds isolés. Les 25 tests de la V6 passaient ; la suite finale inclut désormais 29 tests. Les 37 graphes et leurs attributs ont été vérifiés avec un comptage indépendant. La soumission a été régénérée à l'identique du fichier fourni par le binôme (SHA-256 : `5918dc963ffeaac25d6110d71d0661970201db4314d5f22b763cf003b712b283`).

Le score observé sur Kaggle est **0,72336** (nom de dépôt `soumission_V5.csv`, 6e position constatée le 13 décembre 2026). La version initiale avait obtenu 0,53832. Les trois tentatives suivantes ont donné des scores inférieurs ; V10 dépasse ensuite ce score en modifiant uniquement la tokenisation des distances. Voir `README_V10.md`. Les annotations officielles ne sont pas disponibles et les tests techniques ne mesurent pas la précision ni le rappel de la reconnaissance. La méthode et les limites sont décrites dans l'article.

Les cinq PDF Fondation sont traités séparément par le pipeline de base, avec les mêmes règles de distance et de pondération. Leurs résultats ne sont pas une mesure de performance V6.
