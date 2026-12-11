# Mes résultats sur le corpus Fondation

Dans le binôme, Sabrina s'est occupée de détecter les personnages et de regrouper leurs alias. De mon côté, j'ai repris sa méthode d'extraction pour les cinq PDF du corpus, puis j'ai calculé les co-occurrences et construit un graphe pour chaque livre.

J'ai compté une co-occurrence quand deux personnages différents étaient mentionnés à 25 tokens ou moins sur la même page. J'ai mesuré la distance du dernier token du premier nom au premier token du nom suivant. Comme on avait seulement les pages impaires, j'ai fait le calcul page par page pour éviter de rapprocher deux mentions séparées par une page manquante. Ensuite, j'ai additionné les résultats pour chaque livre.

## Ce que j'ai trouvé

| Livre | Pages PDF | Mentions détectées | Nœuds | Liens | Poids cumulé | Exemple de lien |
|---|---:|---:|---:|---:|---:|---|
| Fondation | 108 | 1 033 | 47 | 214 | 643 | Gaal Dornick – Seldon (27) |
| Fondation et Empire | 116 | 1 090 | 37 | 161 | 668 | Bayta – Toran (48) |
| Fondation foudroyée | 231 | 2 626 | 65 | 460 | 2 115 | Pelorat – Trevize (75) |
| Seconde Fondation | 120 | 1 214 | 46 | 213 | 898 | Channis – le Mulet (24) |
| Terre et Fondation | 246 | 2 666 | 50 | 261 | 2 321 | Joie – Trevize (220) |

Dans *Fondation et Empire*, Bayta et Toran reviennent souvent ensemble. J'ai compté 48 co-occurrences entre eux sur les pages disponibles. J'ai aussi retrouvé Pelorat et Trevize dans deux livres, avec 75 co-occurrences dans *Fondation foudroyée* et 169 dans *Terre et Fondation*. Les PDF ont des nombres de pages différents, donc je regarde surtout quels liens ressortent dans chaque livre.

## Les erreurs que j'ai repérées

Dans *Seconde Fondation*, j'ai trouvé un lien de poids 37 entre le Mulet et « Seconde Fondation ». Ici, « Seconde Fondation » désigne une institution. Son classement comme personnage crée un lien en trop. Dans *Fondation*, j'ai aussi remarqué que « Seldon » et « Hari Seldon » avaient chacun leur nœud. Comme c'est le même personnage, cette erreur répartit ses liens entre deux nœuds.

## Comment je relance le calcul

Depuis la racine du projet, je lance `.venv/bin/python -B -m src.graphes_corpus`. Le script lit les cinq PDF de `corpus` et crée les graphes dans `results/corpus`.
