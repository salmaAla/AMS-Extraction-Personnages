from src.extraction import TITRES

TITRES_DISTINCTIFS = {
    "monsieur",
    "madame",
    "mademoiselle",
    "maître",
    "maîtresse"
}

def retirer_titres(nom):
    mots = nom.casefold().split()

    while mots and mots[0] in TITRES:
        mots.pop(0)

    return " ".join(mots)


def detecter_titres_ambigus(noms):
    titres_par_nom = {}

    for nom in noms:
        mots = nom.casefold().split()

        if len(mots) >= 2 and mots[0] in TITRES_DISTINCTIFS:
            nom_sans_titre = retirer_titres(nom)

            if nom_sans_titre not in titres_par_nom:
                titres_par_nom[nom_sans_titre] = set()

            titres_par_nom[nom_sans_titre].add(mots[0])

    return {
        nom for nom, titres in titres_par_nom.items()
        if len(titres) >= 2
    }


def regrouper_alias(noms):
    groupes = {}
    noms_ambigus = detecter_titres_ambigus(noms)
    normalisations = {}

    for nom in noms:
        nom_normalise = retirer_titres(nom)
        mots = nom.casefold().split()

        if not nom_normalise:
            continue

        if (
            nom_normalise in noms_ambigus
            and mots[0] in TITRES_DISTINCTIFS
        ):
            nom_normalise = nom.casefold()

        normalisations[nom] = nom_normalise

    noms_complets = {
        nom for nom in normalisations.values()
        if len(nom.split()) >= 2
    }

    for nom in sorted(normalisations):
        nom_normalise = normalisations[nom]
        identifiant = nom_normalise

        if (
            len(nom_normalise.split()) == 1
            and nom_normalise not in noms_ambigus
        ):
            correspondances = []

            for nom_complet in noms_complets:
                if nom_normalise in nom_complet.split():
                    correspondances.append(nom_complet)

            if len(correspondances) == 1:
                identifiant = correspondances[0]

        if identifiant not in groupes:
            groupes[identifiant] = []

        groupes[identifiant].append(nom)

    return groupes


def construire_occurrences(candidats, groupes):
    correspondances = {}

    for identifiant, alias in groupes.items():
        for nom in alias:
            correspondances[nom.casefold()] = identifiant

    occurrences = []

    for candidat in candidats:
        nom = candidat["alias"].casefold()

        if nom in correspondances:
            occurrences.append({
                "character_id": correspondances[nom],
                "alias": candidat["alias"],
                "start_token": candidat["start_token"],
                "end_token": candidat["end_token"]
            })

    return occurrences

def supprimer_chevauchements(occurrences):
    occurrences_triees = sorted(
        occurrences,
        key=lambda o: (
            o["start_token"],
            -o["end_token"]
        )
    )

    resultat = []
    derniere_fin = -1

    for occurrence in occurrences_triees:
        if occurrence["start_token"] > derniere_fin:
            resultat.append(occurrence)
            derniere_fin = occurrence["end_token"]

    return resultat

def construire_personnages(occurrences):
    personnages = {}

    for occurrence in occurrences:
        identifiant = occurrence["character_id"]
        alias = occurrence["alias"]

        if identifiant not in personnages:
            personnages[identifiant] = set()

        personnages[identifiant].add(alias)

    resultat = []

    for identifiant, alias in sorted(personnages.items()):
        resultat.append({
            "id": identifiant,
            "names": sorted(alias)
        })

    return resultat