from src.extraction import tokeniser

def valider_chapitre(donnees, tokens):
    personnages = {}

    for personnage in donnees["characters"]:
        identifiant = personnage["id"]

        assert identifiant not in personnages, "Identifiant en double"

        personnages[identifiant] = set(personnage["names"])

    alias_observes = {
        identifiant: set()
        for identifiant in personnages
    }

    derniere_fin = -1

    for occurrence in donnees["occurrences"]:
        identifiant = occurrence["character_id"]
        alias = occurrence["alias"]
        debut = occurrence["start_token"]
        fin = occurrence["end_token"]

        assert identifiant in personnages, "Personnage inconnu"

        assert alias in personnages[identifiant], "Alias inconnu"

        assert 0 <= debut <= fin < len(tokens), "Positions invalides"

        assert debut > derniere_fin, "Chevauchement détecté"

        assert tokens[debut:fin + 1] == tokeniser(alias), "Alias incorrect"

        alias_observes[identifiant].add(alias)

        derniere_fin = fin

    assert personnages == alias_observes, "Alias non observés"

    return True