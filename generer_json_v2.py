from pathlib import Path

from src.extraction import (
    charger_antidictionnaire,
    lire_chapitre,
    tokeniser
)

from src.pipeline import traiter_chapitre, exporter_json
from src.validation import valider_chapitre
from src.referentiel import construire_referentiel


corpus = Path("reseaux-de-personnages-de-fondation-session-4")

destination = Path("intermediate_v2")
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

    print(f"\nLivre : {dossier}")
    print(f"Groupes du referentiel : {len(referentiel)}")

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