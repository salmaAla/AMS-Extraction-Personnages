"""Construit les graphes de personnages et le CSV à partir des JSON de la version sélectionnée."""

import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path

import networkx as nx

from src.cooccurrences import calculer_cooccurrences
from src.extraction import lire_chapitre, tokeniser


LIVRES = {
    "paf": ("prelude_a_fondation", 19),
    "lca": ("les_cavernes_d_acier", 18),
}


def construire_graphe(personnages, occurrences):
    """Crée un graphe non orienté, avec les alias et les poids."""
    graphe = nx.Graph()
    for identifiant, noms in sorted(personnages.items()):
        graphe.add_node(identifiant, names=";".join(sorted(noms)))

    poids = calculer_cooccurrences(occurrences)
    for (premier, second), poids_lien in sorted(poids.items()):
        graphe.add_edge(premier, second, weight=poids_lien)

    return graphe


def exporter_graphes(projet, destination, intermediaire="intermediate_v6"):
    """Écrit les GraphML des chapitres et livres ainsi que le CSV."""
    corpus = projet / "reseaux-de-personnages-de-fondation-session-4"
    dossier_chapitres = destination / "chapitres"
    dossier_livres = destination / "livres"
    dossier_chapitres.mkdir(parents=True, exist_ok=True)
    dossier_livres.mkdir(parents=True, exist_ok=True)

    lignes = []
    for code, (titre, nombre_chapitres) in LIVRES.items():
        noms_livre = defaultdict(set)
        mentions_livre = []
        decalage = 0

        for numero in range(nombre_chapitres):
            identifiant = f"{code}{numero}"
            fichier_json = projet / intermediaire / f"{identifiant}.json"
            with fichier_json.open(encoding="utf-8") as flux:
                chapitre = json.load(flux)
            if chapitre["chapter_id"] != identifiant:
                raise ValueError(f"Identifiant de chapitre incorrect dans {fichier_json}")

            personnages = {p["id"]: p["names"] for p in chapitre["characters"]}
            occurrences = chapitre["occurrences"]
            graphe = construire_graphe(personnages, occurrences)
            graphml = "\n".join(nx.generate_graphml(graphe))
            (dossier_chapitres / f"{identifiant}.graphml").write_text(
                graphml + "\n", encoding="utf-8"
            )
            lignes.append({"ID": identifiant, "graphml": graphml})

            for personnage, noms in personnages.items():
                noms_livre[personnage].update(noms)
            for mention in occurrences:
                mentions_livre.append({
                    **mention,
                    "start_token": mention["start_token"] + decalage,
                    "end_token": mention["end_token"] + decalage,
                })
            fichier_texte = corpus / titre / f"chapter_{numero + 1}.txt.preprocessed"
            decalage += len(tokeniser(lire_chapitre(fichier_texte)))

        graphe_livre = construire_graphe(noms_livre, mentions_livre)
        nx.write_graphml(graphe_livre, dossier_livres / f"{titre}.graphml")

    with (destination / "soumission.csv").open("w", encoding="utf-8", newline="") as flux:
        csv_soumission = csv.DictWriter(flux, fieldnames=["ID", "graphml"])
        csv_soumission.writeheader()
        csv_soumission.writerows(lignes)

    return len(lignes)


def main():
    projet = Path(__file__).resolve().parents[1]
    analyseur = argparse.ArgumentParser(description=__doc__)
    analyseur.add_argument("--projet", type=Path, default=projet)
    analyseur.add_argument("--destination", type=Path)
    analyseur.add_argument("--intermediaire", default="intermediate_v6")
    arguments = analyseur.parse_args()
    destination = arguments.destination or arguments.projet / "results_v6"
    nombre = exporter_graphes(arguments.projet, destination, arguments.intermediaire)
    print(f"{nombre} graphes de chapitre, {len(LIVRES)} graphes de livre et un CSV dans {destination}")


if __name__ == "__main__":
    main()
