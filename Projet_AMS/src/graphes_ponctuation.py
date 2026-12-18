"""Variante expérimentale : les signes de ponctuation et les nombres sont des tokens.

La reconnaissance et les alias V6 restent inchangés. Le seuil reste 25.
Les indices du JSON V6 sont convertis à partir des caractères du texte source.
"""
import argparse
import bisect
import csv
import json
import re
from collections import defaultdict
from pathlib import Path

import networkx as nx
from src.ameliorations import MOT
from src.extraction import lire_chapitre, tokeniser
from src.graphes import LIVRES, construire_graphe
from src.validation import valider_chapitre

# Même reconnaissance des mots que V6 (tirets internes conservés).
# Les nombres consécutifs et les caractères non blancs restants comptent aussi.
MOTIF = re.compile(r"(?:" + MOT + r")|\d+|\S")


def reindexer(texte, occurrences):
    mots = list(re.finditer(MOT, texte))
    debuts = [m.start() for m in MOTIF.finditer(texte)]
    nouvelles = []
    for occurrence in occurrences:
        debut = mots[occurrence['start_token']].start()
        fin = mots[occurrence['end_token']].end() - 1
        nouvelles.append({**occurrence,
            'start_token': bisect.bisect_right(debuts, debut) - 1,
            'end_token': bisect.bisect_right(debuts, fin) - 1})
    return nouvelles, len(debuts)


def exporter(projet, destination):
    corpus = projet / 'reseaux-de-personnages-de-fondation-session-4'
    chapitres = destination / 'chapitres'
    livres = destination / 'livres'
    chapitres.mkdir(parents=True, exist_ok=True)
    livres.mkdir(parents=True, exist_ok=True)
    lignes = []
    for prefixe, (livre, nombre) in LIVRES.items():
        noms_livre = defaultdict(set)
        occurrences_livre = []
        decalage = 0
        for i in range(nombre):
            id_chapitre = f'{prefixe}{i}'
            fichier = corpus / livre / f'chapter_{i+1}.txt.preprocessed'
            texte = lire_chapitre(fichier)
            with (projet / 'intermediate_v6' / f'{id_chapitre}.json').open(encoding='utf-8') as f:
                donnees = json.load(f)
            assert donnees['chapter_id'] == id_chapitre
            valider_chapitre(donnees, tokeniser(texte))
            occurrences, taille = reindexer(texte, donnees['occurrences'])
            noms = {p['id']: p['names'] for p in donnees['characters']}
            graphe = construire_graphe(noms, occurrences)
            graphml = '\n'.join(nx.generate_graphml(graphe))
            (chapitres / f'{id_chapitre}.graphml').write_text(graphml+'\n', encoding='utf-8')
            lignes.append({'ID': id_chapitre, 'graphml': graphml})
            for k, alias in noms.items():
                noms_livre[k].update(alias)
            for o in occurrences:
                occurrences_livre.append({**o, 'start_token': o['start_token']+decalage,
                                           'end_token': o['end_token']+decalage})
            decalage += taille
        nx.write_graphml(construire_graphe(noms_livre, occurrences_livre), livres / f'{livre}.graphml')
    with (destination / 'soumission.csv').open('w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=['ID','graphml'])
        writer.writeheader()
        writer.writerows(lignes)
    print(f'{len(lignes)} graphes de chapitre dans {destination}')


def main():
    projet = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--destination', type=Path, default=projet / 'results_v10')
    args = parser.parse_args()
    exporter(projet, args.destination)


if __name__ == '__main__':
    main()
