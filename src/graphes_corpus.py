"""Construit un GraphML par PDF du corpus Fondation fourni."""

import argparse
from collections import defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory
from unicodedata import normalize

import networkx as nx
from pypdf import PdfReader

from src.extraction import charger_antidictionnaire, tokeniser
from src.graphes import construire_graphe
from src.pipeline import traiter_chapitre
from src.referentiel import construire_referentiel
from src.validation import valider_chapitre


def extraire_graphe(pdf, antidictionnaire):
    """Résout les alias à l'échelle du livre et compte les liens par page."""
    pages = [page.extract_text() or "" for page in PdfReader(pdf).pages]
    noms = defaultdict(set)
    occurrences = []
    position = 0

    with TemporaryDirectory() as temporaire:
        fichier = Path(temporaire) / "texte.txt"
        fichier.write_text("\n\n".join(pages), encoding="utf-8")
        referentiel = construire_referentiel([fichier], antidictionnaire)

        for numero, texte in enumerate(pages, start=1):
            fichier.write_text(texte, encoding="utf-8")
            donnees = traiter_chapitre(fichier, str(numero), antidictionnaire, referentiel)
            tokens = tokeniser(texte)
            valider_chapitre(donnees, tokens)
            for personnage in donnees["characters"]:
                noms[personnage["id"]].update(personnage["names"])
            for mention in donnees["occurrences"]:
                occurrences.append({
                    **mention,
                    "start_token": mention["start_token"] + position,
                    "end_token": mention["end_token"] + position,
                })
            # Les pages impaires ne sont pas contiguës dans le livre.
            position += len(tokens) + 25

    return construire_graphe(noms, occurrences), len(pages), len(occurrences)


def main():
    projet = Path(__file__).resolve().parents[1]
    analyseur = argparse.ArgumentParser(description=__doc__)
    analyseur.add_argument("--projet", type=Path, default=projet)
    analyseur.add_argument("--destination", type=Path)
    arguments = analyseur.parse_args()

    corpus = arguments.projet / "corpus"
    destination = arguments.destination or arguments.projet / "results" / "corpus"
    fichiers = sorted(corpus.glob("*_impaires.pdf"))
    if not fichiers:
        analyseur.error(f"Aucun PDF de pages impaires dans {corpus}")

    ressources = arguments.projet / "ressources"
    antidictionnaire = charger_antidictionnaire(ressources / "antidictionnaire.txt")
    destination.mkdir(parents=True, exist_ok=True)
    for pdf in fichiers:
        graphe, pages, occurrences = extraire_graphe(pdf, antidictionnaire)
        graphe.graph["pages_source"] = pages
        graphe.graph["occurrences"] = occurrences
        graphe.graph["source"] = normalize("NFC", pdf.name)
        nom = normalize("NFC", pdf.stem)
        nx.write_graphml(graphe, destination / f"{nom}.graphml")
        print(f"{nom} | {pages} pages | {occurrences} mentions | "
              f"{graphe.number_of_nodes()} nœuds | {graphe.number_of_edges()} liens",
              flush=True)


if __name__ == "__main__":
    main()
