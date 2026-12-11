from src.pipeline import traiter_chapitre
from src.alias import regrouper_alias


def construire_referentiel(fichiers, antidictionnaire):
    noms = set()

    for fichier in fichiers:
        donnees = traiter_chapitre(
            fichier, fichier.stem, antidictionnaire
        )

        for personnage in donnees["characters"]:
            for alias in personnage["names"]:
                noms.add(alias.casefold())

    return regrouper_alias(noms)