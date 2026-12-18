# Vérification du rendu final V10

Environnement de vérification : Python 3.13.5, NetworkX 3.6.1, pypdf 5.9.0.

- `python -B -m unittest discover -s tests -v` : 29 tests réussis, aucune erreur.
- `python -B generer_json_v6.py` : 37 JSON validés, 290 personnages cumulés, 3003 mentions.
- `python -B -m src.graphes_ponctuation` : 37 graphes de chapitre, 2 graphes de livre et un CSV identique à la soumission V10 fournie ; nouvelle génération dans un dossier distinct identique.
- Relecture du CSV et de chaque GraphML, comptage exhaustif des paires à partir des positions converties : mêmes alias, nœuds et poids. 382 arêtes, 1364 co-occurrences, 24 nœuds isolés ; 47 arêtes de moins que V6.
- Les cinq graphes PDF ont été relus et leurs comptes vérifiés : 279 nœuds cumulés, 1391 arêtes, 5967 co-occurrences. Ils correspondent à l'expérience de base déjà régénérée et testée sur le Mac de Sabrina le 13 décembre 2026. Une nouvelle exécution complète des PDF n'a pas été achevée lors de la mise à jour V10 ; cette partie du code et ses résultats sont conservés.

SHA-256 du CSV V10 : `714d9ad99515b379fa4eb595ebeb23774eedc23cf8f5a26ee4d2983f367f8d74`.

Le meilleur score observé est 0,74517 (quatrième place sur la capture du 15 décembre 2026). Les tests ne permettent pas de mesurer la reconnaissance des personnages en l'absence des annotations officielles. La publication du dépôt et le classement définitif ne sont pas vérifiés ici.
