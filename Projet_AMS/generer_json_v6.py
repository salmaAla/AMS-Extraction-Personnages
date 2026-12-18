from pathlib import Path
from collections import defaultdict

from src.extraction import (
    charger_antidictionnaire,
    lire_chapitre,
    tokeniser
)

from src.pipeline import traiter_chapitre, exporter_json
from src.validation import valider_chapitre
from src.ameliorations import enrichir_groupes, mentions_avec_titres
from src.alias import construire_personnages
from src.ameliorations_v6 import construire_lexique, ajouter_mentions, qualifier_fonctions
from src.referentiel import construire_referentiel, corriger_referentiel, enrichir_referentiel


corpus = Path("reseaux-de-personnages-de-fondation-session-4")

destination = Path("intermediate_v6")
destination.mkdir(exist_ok=True)

antidictionnaire = charger_antidictionnaire(
    "ressources/antidictionnaire.txt"
)

livres = [
    ("prelude_a_fondation", "paf", 19),
    ("les_cavernes_d_acier", "lca", 18)
]

total = 0
total_personnages = 0
total_occurrences = 0

for dossier, prefixe, nombre_chapitres in livres:

    fichiers = [
        corpus / dossier / f"chapter_{numero}.txt.preprocessed"
        for numero in range(1, nombre_chapitres + 1)
    ]

    referentiel = construire_referentiel(
        fichiers, antidictionnaire
    )

    referentiel = corriger_referentiel(referentiel, dossier)
    referentiel = enrichir_referentiel(referentiel, fichiers, antidictionnaire)
    referentiel = enrichir_groupes(referentiel, fichiers, antidictionnaire)

    lexique = construire_lexique([lire_chapitre(f) for f in fichiers], referentiel, antidictionnaire)
    print("Lexique complémentaire :", lexique)
    print(f"\nLivre : {dossier}")
    print(f"Groupes du referentiel : {len(referentiel)}")

    # Déduire les titulaires de fonctions à partir des mentions V5 du livre.
    chapitres=[]
    roles_livre=defaultdict(set)
    for numero, fichier in enumerate(fichiers):

        chapter_id = f"{prefixe}{numero}"

        donnees = traiter_chapitre(
            fichier,
            chapter_id,
            antidictionnaire,
            referentiel
        )

        texte = lire_chapitre(fichier)
        tokens = tokeniser(texte)
        donnees["occurrences"] = mentions_avec_titres(texte, donnees["occurrences"], referentiel)
        for o in donnees["occurrences"]:
            mots=tokeniser(o["alias"].casefold())
            if len(mots)>1 and mots[0] in {"empereur", "roi", "reine", "commissaire", "inspecteur", "maire", "lieutenant", "général", "colonel"}:
                roles_livre[mots[0]].add(o["character_id"])
        chapitres.append((donnees, texte, tokens, chapter_id))
    qualifications=qualifier_fonctions(chapitres, roles_livre)
    print("Fonctions qualifiées :", qualifications)
    for donnees, texte, tokens, chapter_id in chapitres:
        donnees["occurrences"] = ajouter_mentions(texte, donnees["occurrences"], lexique, referentiel, roles_livre, qualifications)
        donnees["characters"] = construire_personnages(donnees["occurrences"])

        valider_chapitre(donnees, tokens)

        exporter_json(
            donnees,
            destination / f"{chapter_id}.json"
        )

        nb_personnages = len(donnees["characters"])
        nb_occurrences = len(donnees["occurrences"])

        total += 1
        total_personnages += nb_personnages
        total_occurrences += nb_occurrences

        print(
            f"{chapter_id} : "
            f"{nb_personnages} personnages, "
            f"{nb_occurrences} occurrences - OK"
        )

print(f"\nTotal : {total} fichiers JSON generes")
print(f"Personnages cumules : {total_personnages}")
print(f"Occurrences : {total_occurrences}")