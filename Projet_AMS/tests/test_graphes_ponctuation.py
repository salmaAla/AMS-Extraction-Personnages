import unittest
from src.graphes_ponctuation import reindexer, MOTIF
from src.cooccurrences import calculer_cooccurrences
from src.extraction import tokeniser


def mentions(texte, noms):
    mots = tokeniser(texte)
    return [{'character_id': n, 'alias': n, 'start_token': mots.index(n),
             'end_token': mots.index(n)} for n in noms]


class TestPonctuation(unittest.TestCase):
    def test_distance_sans_ponctuation(self):
        texte = 'Alice ' + 'mot '*24 + 'Bob'
        occ = mentions(texte, ['Alice','Bob'])
        reindexees, _ = reindexer(texte, occ)
        self.assertEqual(calculer_cooccurrences(occ), calculer_cooccurrences(reindexees))
        self.assertEqual(calculer_cooccurrences(reindexees), {('Alice','Bob'):1})

    def test_frontiere_avec_ponctuation(self):
        texte = 'Alice, ' + 'mot '*24 + 'Bob'
        occ = mentions(texte, ['Alice','Bob'])
        self.assertEqual(calculer_cooccurrences(occ), {('Alice','Bob'):1})
        self.assertEqual(calculer_cooccurrences(reindexer(texte, occ)[0]), {})

    def test_noms_composes_et_nombres(self):
        texte = 'Jean-Pierre voit 123 personnes; il parle à Alice.'
        self.assertEqual(MOTIF.findall(texte), ['Jean-Pierre','voit','123','personnes',';','il','parle','à','Alice','.'])
        occ, n = reindexer(texte, mentions(texte, ['Jean-Pierre','Alice']))
        self.assertEqual(n, 10)
        self.assertEqual([o['start_token'] for o in occ], [0,8])

    def test_mention_multimot(self):
        texte = '« R. Daneel », dit Alice.'
        occ = [{'character_id':'daneel','alias':'R. Daneel','start_token':0,'end_token':1}]
        nouvelles, _ = reindexer(texte, occ)
        self.assertEqual((nouvelles[0]['start_token'],nouvelles[0]['end_token']), (1,3))
        self.assertEqual(nouvelles[0]['alias'],occ[0]['alias'])
