import unittest
from pathlib import Path

from src.cooccurrences import calculer_cooccurrences, calculer_cooccurrences_json


def mention(identifiant, alias, debut, fin=None):
    return {
        "character_id": identifiant,
        "alias": alias,
        "start_token": debut,
        "end_token": debut if fin is None else fin,
    }


class TestCooccurrences(unittest.TestCase):
    def test_distance_25_incluse_et_26_exclue(self):
        for distance, attendu in [(25, {("a", "b"): 1}), (26, {})]:
            with self.subTest(distance=distance):
                occurrences = [mention("a", "A", 0), mention("b", "B", distance)]
                self.assertEqual(calculer_cooccurrences(occurrences), attendu)

    def test_nom_compose_distance_depuis_la_fin(self):
        occurrences = [
            mention("hari seldon", "Hari Seldon", 10, 11),
            mention("cléon", "Cléon", 36),
        ]
        self.assertEqual(
            calculer_cooccurrences(occurrences), {("cléon", "hari seldon"): 1}
        )

    def test_alias_et_exclusion_des_interactions_avec_soi_meme(self):
        occurrences = [
            mention("hari seldon", "Hari Seldon", 0, 1),
            mention("hari seldon", "Seldon", 5),
            mention("cléon", "Cléon", 10),
        ]
        self.assertEqual(
            calculer_cooccurrences(occurrences), {("cléon", "hari seldon"): 2}
        )

    def test_poids_et_ordre_des_occurrences(self):
        occurrences = [
            mention("b", "B", 0),
            mention("a", "A", 5),
            mention("b", "B", 10),
            mention("a", "A", 15),
        ]
        attendu = {("a", "b"): 4}
        self.assertEqual(calculer_cooccurrences(occurrences), attendu)
        melangees = [occurrences[i] for i in (2, 0, 3, 1)]
        self.assertEqual(calculer_cooccurrences(melangees), attendu)

    def test_zero_ou_une_occurrence(self):
        for occurrences in ([], [mention("a", "A", 0)]):
            with self.subTest(occurrences=occurrences):
                self.assertEqual(calculer_cooccurrences(occurrences), {})

    def test_paf0(self):
        fichier = Path(__file__).resolve().parents[1] / "intermediate_v2" / "paf0.json"
        attendu = {
            ("alban wellis", "eto demerzel"): 1,
            ("alban wellis", "hari seldon"): 1,
            ("chetter hummin", "eto demerzel"): 2,
            ("chetter hummin", "hari seldon"): 2,
            ("cléon", "eto demerzel"): 6,
            ("cléon", "hari seldon"): 13,
            ("eto demerzel", "hari seldon"): 4,
        }
        self.assertEqual(calculer_cooccurrences_json(fichier), attendu)
