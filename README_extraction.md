# Extraction des personnages

## Objectif

Dans le cadre du projet AMS, je me suis occupée de l'identification des personnages dans les textes de Prélude à Fondation et Les Cavernes d'Acier.

Mon travail consiste à détecter les noms des personnages, à regrouper les différents noms qui désignent une même personne et à retrouver leurs positions dans chaque chapitre.

Ces informations sont ensuite utilisées par ma binôme Salma Alaoui pour calculer les co-occurrences et construire les graphes.

## Méthode utilisée

Je suis repartie des méthodes utilisées lors du premier travail sur les n-grammes.

J'ai d'abord découpé les textes en phrases puis en tokens. Les apostrophes sont considérées comme des séparateurs et les tirets à l'intérieur des mots sont conservés.

Pour détecter les noms des personnages, j'ai utilisé plusieurs critères :

- La présence de majuscules
- Les fréquences d'apparition des noms
- Les titres précédant les noms
- Les verbes de parole
- Les pronoms présents autour des noms
- L'antidictionnaire pour éliminer certains mots

J'ai ensuite utilisé un système de scores pour sélectionner les candidats.

Pour la résolution des alias, j'ai regroupé les noms qui peuvent désigner un même personnage. Par exemple, Hari Seldon et Seldon peuvent être associés au même identifiant.

J'ai également pris en compte les cas où plusieurs personnages portent le même nom de famille afin de limiter les regroupements incorrects.

Dans la deuxième version, j'ai ajouté un référentiel par livre pour retrouver des personnages qui n'étaient pas détectés dans certains chapitres.

## Organisation du code

| Fichier | Rôle |
|---|---|
| src/extraction.py | Tokenisation, extraction et sélection des candidats |
| src/alias.py | Regroupement des alias et gestion des occurrences |
| src/pipeline.py | Enchaînement des étapes de traitement |
| src/referentiel.py | Construction du référentiel de personnages par livre |
| src/validation.py | Vérification des positions et de la cohérence des données |
| generer_json.py | Script utilisé lors de la première version |
| generer_json_v2.py | Génération des résultats de la deuxième version |
| ressources/antidictionnaire.txt | Liste des mots à exclure |

Le fichier main.py correspond au travail réalisé précédemment sur les n-grammes.

## Format intermédiaire

Pour faciliter le travail en binôme, nous avons choisi d'utiliser un fichier JSON par chapitre.

Chaque fichier contient :

- L'identifiant du chapitre
- Les personnages détectés et leurs alias
- Les occurrences des personnages
- Les positions de début et de fin de chaque occurrence

Les positions commencent à 0 et correspondent aux indices des tokens dans le chapitre.

Ce format permet à ma binôme de calculer les distances entre les occurrences sans avoir à refaire l'extraction des personnages.

## Exécution

La partie extraction V2 utilise uniquement des modules de la bibliothèque standard de Python.

Depuis la racine du projet, il faut exécuter la commande suivante :

`python3 generer_json_v2.py`

Les 37 fichiers JSON sont générés dans le dossier intermediate_v2.

Les résultats de la première version sont conservés dans le dossier intermediate. Le code ayant évolué depuis leur génération, ces fichiers servent de référence pour la comparaison.

## Résultats

| Indicateur | V1 | V2 |
|---|---:|---:|
| Nombre de chapitres | 37 | 37 |
| Personnages cumulés | 126 | 287 |
| Occurrences | 1742 | 2794 |
| Chapitres sans personnage détecté | 2 | 0 |

Le nombre de personnages est cumulé sur l'ensemble des chapitres. Un personnage présent dans plusieurs chapitres est donc compté plusieurs fois.

La deuxième version permet de retrouver davantage de noms et d'occurrences. Les deux chapitres dans lesquels aucun personnage n'était détecté dans la première version contiennent maintenant des personnages.

## Vérifications

J'ai vérifié les positions des occurrences, leur correspondance avec les tokens du texte et leur association aux personnages.

J'ai aussi effectué plusieurs tests dans le terminal pour vérifier le regroupement des alias et les cas où plusieurs personnages portent le même nom.

Les 37 chapitres de la deuxième version passent la validation technique.

## Limites

Certaines erreurs restent présentes. Des noms de lieux peuvent être confondus avec des noms de personnages et certains alias sont difficiles à associer à une seule personne.

Les scores et les seuils utilisés ont été choisis progressivement à partir des observations faites pendant les tests.

Le référentiel par livre permet de retrouver davantage de personnages mais peut aussi propager certaines erreurs de détection.

L'augmentation du nombre d'occurrences ne suffit donc pas à confirmer que la deuxième version est plus précise. Les résultats devront être comparés avec les scores obtenus sur Kaggle.