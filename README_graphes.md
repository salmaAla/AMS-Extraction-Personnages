# Co-occurrences et graphes de personnages

Depuis la racine du projet, lancer la génération avec le `.venv` existant.

```sh
.venv/bin/python -B -m src.graphes
```

Le script utilise les JSON de `intermediate_v2` et NetworkX. Il écrit 37 graphes dans
`results/chapitres`, deux graphes dans `results/livres` et le CSV
`results/soumission.csv`, prêt à être importé sur le leaderboard. Chaque ligne du
CSV contient l'identifiant du chapitre et son graphe GraphML.

Chaque nœud représente un `character_id`, y compris un personnage isolé.
L'attribut `names` contient les alias séparés par des points-virgules, comme
dans l'annexe 3.2 du sujet. Le poids d'un lien non orienté donne le nombre de
paires de mentions admissibles pour ces deux personnages. La distance est
mesurée du dernier token de la première mention au premier token de la seconde,
avec 25 inclus. Pour les graphes de livre, les positions de chaque chapitre
sont décalées du nombre de tokens des chapitres précédents. Une co-occurrence
peut ainsi traverser une frontière de chapitre si ses deux mentions sont
suffisamment proches.

Les deux graphes de livre couvrent *Prélude à Fondation* et *Les Cavernes
d'acier*, les livres pour lesquels l'extraction V2 fournit des mentions.
Les PDF de pages impaires dans `corpus` ne sont pas couverts par cette extraction.

La fenêtre mesure une proximité dans le texte. Une scène de dialogue peut
produire un lien de poids élevé quand les mêmes personnages sont nommés
plusieurs fois. Une erreur de détection ou d'alias en amont peut créer ou
affaiblir un lien.

Pour relancer les tests de co-occurrences depuis la racine du projet :

```sh
.venv/bin/python -B -m unittest discover -s tests -v
```
