"""Comptage des co-occurrences de personnages dans un chapitre."""

import json
from pathlib import Path


def calculer_cooccurrences(occurrences, fenetre=25):
    """Renvoie le poids de chaque paire non orientée de character_id.

    Les bornes des mentions sont inclusives. La distance retenue est
    start_token de la seconde mention moins end_token de la première.
    Deux mentions adjacentes sont donc à distance 1.
    """
    occurrences_triees = sorted(occurrences, key=lambda mention: mention["start_token"])
    poids = {}

    for indice, premiere in enumerate(occurrences_triees):
        for suivant in range(indice + 1, len(occurrences_triees)):
            seconde = occurrences_triees[suivant]
            distance = seconde["start_token"] - premiere["end_token"]
            if distance > fenetre:
                break

            premier_id = premiere["character_id"]
            second_id = seconde["character_id"]
            if premier_id == second_id:
                continue

            paire = tuple(sorted((premier_id, second_id)))
            poids[paire] = poids.get(paire, 0) + 1

    return poids


def calculer_cooccurrences_json(fichier, fenetre=25):
    """Lit un JSON intermediate_v2 et calcule les poids de son chapitre."""
    with Path(fichier).open(encoding="utf-8") as flux:
        chapitre = json.load(flux)
    return calculer_cooccurrences(chapitre["occurrences"], fenetre)
