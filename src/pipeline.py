import json

from src.extraction import (
    lire_chapitre,
    extraire_candidats,
    charger_antidictionnaire,
    filtrer_candidats,
    calculer_scores,
    selectionner_personnages
)

from src.alias import (
    regrouper_alias,
    construire_occurrences,
    supprimer_chevauchements,
    construire_personnages
)


def traiter_chapitre(fichier, chapter_id, antidictionnaire,
                     referentiel=None):

    texte = lire_chapitre(fichier)

    candidats = extraire_candidats(texte)

    filtres = filtrer_candidats(candidats, antidictionnaire)

    if referentiel is None:
        scores = calculer_scores(texte, filtres)
        noms = selectionner_personnages(filtres, scores)
        groupes = regrouper_alias(noms)
    else:
        groupes = referentiel

    occurrences = construire_occurrences(filtres, groupes)

    occurrences = supprimer_chevauchements(occurrences)

    personnages = construire_personnages(occurrences)

    return {
        "chapter_id": chapter_id,
        "characters": personnages,
        "occurrences": occurrences
    }


def exporter_json(donnees, fichier):
    with open(fichier, "w", encoding="utf-8") as f:
        json.dump(donnees, f, ensure_ascii=False, indent=4)