# Co-occurrences et graphes

Chaque paire de mentions de personnages distincts est comptée une seule fois si l'écart entre le dernier token de la première mention et le premier token de la suivante est inférieur ou égal à 25. Les positions sont triées ; la boucle s'arrête dès que la distance dépasse le seuil. Deux alias d'un même personnage ne créent pas de boucle. Les identifiants sont rangés dans un ordre fixe pour cumuler les poids sans distinguer A–B de B–A.

`src/cooccurrences.py` calcule les poids. `src/graphes.py` crée un graphe non orienté avec NetworkX, ajoute tous les personnages (y compris les nœuds isolés), renseigne l'attribut `names` avec les alias séparés par des points-virgules et exporte les GraphML et le CSV `ID,graphml`. Il produit aussi deux graphes cumulés des livres Kaggle.

La V10 ajoute `src/graphes_ponctuation.py`, qui convertit les indices lexicaux du JSON V6 en indices comptant aussi les nombres et les signes de ponctuation. Le seuil et le calcul des poids ne changent pas. Voir `README_V10.md`.

## Exécution finale

```sh
python generer_json_v6.py
python -m src.graphes_ponctuation
python -m unittest discover -s tests -v
```

Résultats : 37 graphes de chapitre, 2 graphes de livre, `results_v10/soumission.csv` (score observé 0,74517). Pour reproduire la comparaison V6 :

```sh
python -m src.graphes --intermediaire intermediate_v6 --destination results_v6
```

## Corpus Fondation (PDF)

```sh
python -m src.graphes_corpus
```

Les cinq GraphML sont écrits dans `results/corpus/`. Les pages impaires étant séparées par une page absente, aucune co-occurrence n'est comptée entre deux pages du PDF. L'extraction est celle de base et la distance reste lexicale. Voir `ANALYSE_CORPUS.md`.

## Vérification

29 tests réussis. Les 37 graphes V10 ont été comparés à un comptage exhaustif des paires. Les alias et identifiants sont identiques à V6. Ces contrôles ne prouvent pas la justesse de la reconnaissance des personnages.
