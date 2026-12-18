# Analyse des cinq livres du corpus Fondation

Le corpus fourni ne contient que les pages impaires. Nous avons construit un référentiel par livre à partir du texte extrait avec pypdf, puis identifié les mentions sur chaque page. Nous avons compté une co-occurrence entre deux personnages distincts lorsque la distance du dernier token de la première mention au premier token de la seconde était au plus de 25. Le comptage reste à l'intérieur des pages disponibles ; les poids sont cumulés à l'échelle du livre.

Cette expérience utilise le pipeline de base (sans les compléments V5/V6 propres à l'évaluation Kaggle). Les résultats ci-dessous ont été régénérés avec pypdf 5.9.0 et NetworkX 3.6.1. Ils remplacent les comptages du premier rendu, qui différaient dans l'environnement de vérification ; la cause exacte de la différence n'a pas été isolée. Les dépendances sont fixées dans `requirements.txt`. La V10 modifie seulement la distance pour les chapitres Kaggle ; les cinq graphes PDF restent ceux de cette expérience séparée.

| Livre | Pages PDF | Mentions | Nœuds | Liens | Poids cumulé | Exemple de lien |
|---|---:|---:|---:|---:|---:|---|
| Fondation | 108 | 985 | 54 | 209 | 563 | Gaal Dornick – Seldon (28) |
| Fondation et Empire | 116 | 1056 | 42 | 165 | 602 | Bayta – Toran (44) |
| Fondation foudroyée | 231 | 2528 | 77 | 513 | 1873 | Pelorat – Trevize (66) |
| Seconde Fondation | 120 | 1161 | 50 | 220 | 785 | Channis – Mulet (22) |
| Terre et Fondation | 246 | 2591 | 56 | 284 | 2144 | Joie – Trevize (194) |

Dans *Fondation et Empire*, Bayta et Toran forment le lien de poids maximal (44). Bayta est aussi liée à Magnifico (25). Dans *Fondation foudroyée*, Pelorat et Trevize sont associés 66 fois ; dans *Terre et Fondation*, ils le sont 145 fois et Joie est associée à Trevize 194 fois. Dans *Fondation*, les liens Gaal Dornick–Seldon (28), Hober Mallow–Sutt (21) et Hardin–Lewis Pirenne (17) illustrent plusieurs groupes narratifs. Ces nombres ne sont pas directement comparables entre livres de longueurs différentes ; ils décrivent la proximité textuelle, pas nécessairement une relation sociale.

## Erreurs et limites

Dans *Seconde Fondation*, le nœud « Seconde Fondation » est une institution et génère un lien de poids 30 avec le Mulet. Dans *Fondation foudroyée*, « Gaïa » est ambigu et son lien avec Trevize a un poids de 36. Les variantes d'un même nom peuvent rester séparées, et les rapprochements à travers les pages paires absentes ne peuvent pas être retrouvés. Ces erreurs de reconnaissance se répercutent sur le graphe. Le nombre de nœuds détectés ne doit donc pas être interprété comme le nombre exact de personnages du roman.

## Exécution

```sh
python -m src.graphes_corpus
```

Les cinq graphes sont dans `results/corpus/`. Les données PDF doivent être récupérées auprès de l'enseignant et placées dans `corpus/`.
