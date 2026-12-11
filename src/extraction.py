import re
from collections import Counter


def lire_chapitre(fichier):
    with open(fichier, "r", encoding="utf-8") as f:
        texte = f.read()

    return texte.replace("\u00a0", " ")


def tokeniser(texte):
    return re.findall(
        r"[A-Za-zÀ-ÖØ-öø-ÿŒœ]+"
        r"(?:-[A-Za-zÀ-ÖØ-öø-ÿŒœ]+)*",
        texte
    )

def commence_par_majuscule(mot):
    return len(mot) > 0 and mot[0].isupper()


def extraire_candidats(texte):
    candidats = []
    phrases = re.split(r"[.!?]+", texte)
    position = 0

    motif = (
        r"[A-Za-zÀ-ÖØ-öø-ÿŒœ]+"
        r"(?:-[A-Za-zÀ-ÖØ-öø-ÿŒœ]+)*"
    )

    for phrase in phrases:
        correspondances = list(re.finditer(motif, phrase))
        tokens = [m.group() for m in correspondances]

        for i in range(len(tokens)):
            for n in range(1, 4):
                groupe = tokens[i:i + n]

                if len(groupe) != n:
                    continue

                if not all(
                    commence_par_majuscule(mot)
                    for mot in groupe
                ):
                    continue

                # Verifier les separateurs entre les mots
                valide = True

                for j in range(i, i + n - 1):
                    separateur = phrase[
                        correspondances[j].end():
                        correspondances[j + 1].start()
                    ]

                    if (
                        not separateur.isspace()
                        or separateur.count("\n") >= 2
                    ):
                        valide = False
                        break

                if valide:
                    candidats.append({
                        "alias": " ".join(groupe),
                        "start_token": position + i,
                        "end_token": position + i + n - 1
                    })

        position += len(tokens)

    return candidats

def charger_antidictionnaire(fichier):
    mots = set()

    with open(fichier, "r", encoding="utf-8") as f:
        for ligne in f:
            mot = ligne.strip()

            if mot and not mot.startswith("#"):
                mots.add(mot.casefold())

    return mots

def filtrer_candidats(candidats, antidictionnaire):
    candidats_filtres = []

    for candidat in candidats:
        mots = candidat["alias"].split()

        if not any(mot.casefold() in antidictionnaire for mot in mots):
            candidats_filtres.append(candidat)

    return candidats_filtres

def calculer_frequences(candidats):
    frequences = Counter()

    for candidat in candidats:
        alias = candidat["alias"].casefold()
        frequences[alias] += 1

    return frequences

def detecter_noms_composes(candidats, frequences, noms_contexte):
    noms = set()

    for candidat in candidats:
        alias = candidat["alias"].casefold()
        mots = alias.split()

        if len(mots) < 2:
            continue

        if frequences[alias] >= 2:
            noms.add(alias)

        elif any(
            frequences[mot] >= 5 and mot in noms_contexte
            for mot in mots
        ):
            noms.add(alias)

    return noms

TITRES = {
    "monsieur", "madame", "mademoiselle",
    "docteur", "professeur", "empereur",
    "roi", "reine", "prince", "princesse",
    "capitaine", "général", "colonel",
    "inspecteur", "commissaire", "ministre",
    "maître", "seigneur"
}

TITRES.update({
    "lieutenant",
    "sire",
    "dr",
    "maîtresse",
    "maire",
    "mère",
    "frère",
    "sœur"
})

TITRES.add("barbare")

def detecter_par_titres(texte, candidats):
    noms = set()
    tokens = tokeniser(texte)

    for candidat in candidats:
        debut = candidat["start_token"]
        alias = candidat["alias"].casefold()

        if debut > 0:
            mot_precedent = tokens[debut - 1].casefold()

            if mot_precedent in TITRES:
                noms.add(alias)

    return noms

VERBES_PAROLE = {
    "dit", "disait", "déclara",
    "répondit", "répondait",
    "demanda", "demandait",
    "ajouta", "ajoutait",
    "reprit", "murmura",
    "s'écria", "cria",
    "expliqua", "affirma",
    "répliqua", "poursuivit",
    "prononça", "chuchota",
    "écria"
}

def detecter_par_verbes(texte, candidats):
    noms = set()
    position = 0
    phrases = re.split(r"[.!?]+", texte)

    for phrase in phrases:
        tokens = tokeniser(phrase)
        limite = position + len(tokens)

        for candidat in candidats:
            debut = candidat["start_token"]
            fin = candidat["end_token"]
            alias = candidat["alias"].casefold()

            if not (position <= debut <= fin < limite):
                continue

            debut_local = debut - position
            fin_locale = fin - position

            if debut_local > 0:
                precedent = tokens[debut_local - 1].casefold()

                if precedent in VERBES_PAROLE:
                    noms.add(alias)

            if fin_locale + 1 < len(tokens):
                suivant = tokens[fin_locale + 1].casefold()

                if suivant in VERBES_PAROLE:
                    noms.add(alias)

        position = limite

    return noms

PRONOMS_HUMAINS = {
    "il", "elle", "lui", "eux", "elles", "ils"
}

def detecter_par_contexte(texte, candidats):
    noms = set()
    position = 0
    phrases = re.split(r"[.!?]+", texte)

    for phrase in phrases:
        tokens = tokeniser(phrase)
        limite = position + len(tokens)

        for candidat in candidats:
            debut = candidat["start_token"]
            fin = candidat["end_token"]

            if not (position <= debut <= fin < limite):
                continue

            debut_local = debut - position
            fin_locale = fin - position

            avant = tokens[max(0, debut_local - 2):debut_local]
            apres = tokens[fin_locale + 1:fin_locale + 3]

            contexte = avant + apres

            for mot in contexte:
                if mot.casefold() in PRONOMS_HUMAINS:
                    noms.add(candidat["alias"].casefold())
                    break

        position = limite

    return noms

def propager_noms(candidats, noms_reconnus):
    noms = set(noms_reconnus)
    composants = set()

    for nom in noms_reconnus:
        mots = nom.split()

        if len(mots) >= 2:
            for mot in mots:
                if mot not in TITRES:
                    composants.add(mot)

    for candidat in candidats:
        alias = candidat["alias"].casefold()

        if alias in composants:
            noms.add(alias)

    return noms

def calculer_scores(texte, candidats):
    frequences = calculer_frequences(candidats)
    scores = Counter()

    noms_titres = detecter_par_titres(texte, candidats)
    noms_verbes = detecter_par_verbes(texte, candidats)
    noms_contexte = detecter_par_contexte(texte, candidats)

    noms_composes = detecter_noms_composes(
    candidats, frequences, noms_contexte
    )

    for nom in noms_composes:
        scores[nom] += 2

    for nom in noms_titres:
        scores[nom] += 3

    for nom in noms_verbes:
        scores[nom] += 2

    for nom in noms_contexte:
        scores[nom] += 1

    # Renforcer les candidats frequents ayant un indice humain
    for nom, frequence in frequences.items():
        if frequence >= 5:
            if nom in noms_titres or nom in noms_verbes:
                scores[nom] += 2
            elif nom in noms_contexte:
                scores[nom] += 1

    # Renforcer les noms simples associes a un nom compose
    composants = set()

    for nom in noms_composes:
        for mot in nom.split():
            if mot in noms_contexte and frequences[mot] >= 5:
                composants.add(mot)

    for mot in composants:
        scores[mot] += 1

    return scores

def selectionner_personnages(candidats, scores):
    noms = set()

    for nom, score in scores.items():
        if score >= 3 and nom not in TITRES:
            noms.add(nom)

    noms_fiables = noms.copy()

    for nom, score in scores.items():
        mots = nom.split()

        if score >= 2 and len(mots) >= 2:
            if any(mot in noms_fiables for mot in mots):
                noms.add(nom)

    return propager_noms(candidats, noms)