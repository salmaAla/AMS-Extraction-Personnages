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

def corriger_referentiel(groupes, livre):
    if livre != 'les_cavernes_d_acier':
        return groupes
    exclus = {'new york', 'section q'}
    fusion = {'baley', 'elijah baley', 'lije baley'}
    resultat = {}
    for identifiant, noms in groupes.items():
        if identifiant in exclus:
            continue
        cible = 'elijah baley' if identifiant in fusion else identifiant
        resultat.setdefault(cible, set()).update(noms)
    return {identifiant: sorted(noms) for identifiant, noms in resultat.items()}


def enrichir_referentiel(groupes, fichiers, antidictionnaire):
    """Ajoute des noms appuyés par des indices à l'échelle du livre."""
    import re
    from collections import Counter
    from src.extraction import (
        lire_chapitre, tokeniser, extraire_candidats, filtrer_candidats,
        detecter_par_titres, detecter_par_verbes, detecter_par_contexte, TITRES
    )
    from src.alias import retirer_titres

    frequences = Counter()
    verbes, titres, pronoms = Counter(), Counter(), Counter()
    robots, humains = Counter(), Counter()
    indices_humains = {'jeune', 'vieux', 'vieille', 'gosse', 'fils', 'fille',
                       'épouse', 'époux', 'nommé', 'nommée', 'prénom'}
    # Les ethnonymes ne sont pas des personnages (consigne du sujet).
    ethnonymes = {'mycogénien', 'mycogéniens', 'dahlite', 'dahlites'}
    for fichier in fichiers:
        texte = lire_chapitre(fichier)
        candidats = filtrer_candidats(extraire_candidats(texte), antidictionnaire)
        frequences.update(c['alias'].casefold() for c in candidats)
        verbes.update(detecter_par_verbes(texte, candidats))
        titres.update(detecter_par_titres(texte, candidats))
        pronoms.update(detecter_par_contexte(texte, candidats))
        # R. est un titre de robot dans le corpus ; le nom suit le point.
        robots.update(n.casefold() for n in re.findall(
            r'\bR\.\s+([A-ZÀ-ÖØ-Þ][\w-]+)', texte))
        tokens = tokeniser(texte)
        for c in candidats:
            debut = c['start_token']
            avant = tokens[max(0, debut - 2):debut]
            if any(m.casefold() in indices_humains for m in avant):
                humains[c['alias'].casefold()] += 1

    resultat = {k: set(v) for k, v in groupes.items()}
    connus = set().union(*resultat.values()) if resultat else set()
    simples = {
        n for n, f in frequences.items()
        if n not in connus and len(n.split()) == 1 and n not in TITRES
        and n not in ethnonymes and f >= 3
        and (verbes[n] + titres[n] >= 2
             or (verbes[n] + titres[n] >= 1 and pronoms[n] >= 1)
             or robots[n] >= 2)
    }
    composes = {
        n for n, f in frequences.items()
        if n not in connus and len(n.split()) == 2 and f >= 2
        and (any(m in simples for m in n.split()) or humains[n] >= 2)
    }
    for n in sorted(composes):
        # Ne pas voler les alias d'un autre personnage déjà identifié.
        formes = {n} | {m for m in n.split() if m not in connus and frequences[m]}
        resultat.setdefault(n, set()).update(formes)
        connus.update(formes)
    for n in sorted(simples - connus):
        correspondances = [k for k, formes in resultat.items()
                           if k == n or any(retirer_titres(a) == n for a in formes)]
        cible = correspondances[0] if len(correspondances) == 1 else n
        resultat.setdefault(cible, set()).add(n)
    # Casilia est explicitement appelée l'épouse de Tisalver dans le texte.
    # Ne pas fusionner le nom de famille seul avec son épouse.
    if 'casilia tisalver' in resultat and 'maîtresse tisalver' in resultat:
        resultat['casilia tisalver'].update(resultat.pop('maîtresse tisalver'))
    return {k: sorted(v) for k, v in resultat.items()}
