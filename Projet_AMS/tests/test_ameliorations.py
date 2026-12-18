import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from src.ameliorations import indices_explicites, enrichir_groupes, mentions_avec_titres
from src.extraction import tokeniser
from src.validation import valider_chapitre
from src.alias import construire_personnages


def mention(identifiant, alias, debut, fin=None):
    return {'character_id': identifiant, 'alias': alias, 'start_token': debut, 'end_token': debut if fin is None else fin}

class TestAmeliorations(unittest.TestCase):
    def test_titre_robot_et_titre_minuscule(self):
        texte='R. Alex parla à docteur Bert.'
        occurrences=[mention('alex','Alex',1),mention('bert','Bert',5)]
        obtenues=mentions_avec_titres(texte,occurrences,{'alex':['alex'],'bert':['bert']})
        self.assertEqual([o['alias'] for o in obtenues],['R. Alex','docteur Bert'])
        self.assertEqual([o['start_token'] for o in obtenues],[0,4])
        self.assertTrue(valider_chapitre({'characters':construire_personnages(obtenues),'occurrences':obtenues}, tokeniser(texte)))

    def test_ne_pas_traverser_paragraphe(self):
        texte='Docteur.\n\nAlex arrive.'
        self.assertEqual(mentions_avec_titres(texte,[mention('alex','Alex',1)],{'alex':['alex']})[0]['alias'],'Alex')

    def test_indice_nom(self):
        self.assertIn('anna durand',indices_explicites(['Voici mon collègue, Anna Durand.'],set()))

    def test_coupure_hyphen(self):
        texte='Rose Quarante-\ncinq arrive.'
        obtenu=mentions_avec_titres(texte,[],{'rose quarante-cinq':['rose quarante-cinq']})
        self.assertEqual(obtenu[0]['character_id'],'rose quarante-cinq')
        self.assertEqual(obtenu[0]['end_token'],2)
        self.assertTrue(valider_chapitre({'characters':construire_personnages(obtenu),'occurrences':obtenu},tokeniser(texte)))

    def test_identites_explicites(self):
        with TemporaryDirectory() as tmp:
            f=Path(tmp)/'texte.txt'; f.write_text('Alex, sous la forme de Bert et sous celle de Colin.',encoding='utf-8')
            groupes=enrichir_groupes({'alex':['alex'],'bert':['bert'],'colin':['colin']},[f],set())
            self.assertEqual(set(groupes['alex']),{'alex','bert','colin'})
            self.assertEqual(len(groupes),1)

    def test_noms_composes_distincts(self):
        texte='Anna Martin voit Paul Martin.'
        mentions=[mention('anna martin','Anna Martin',0,1),mention('paul martin','Paul Martin',3,4)]
        groupes={'anna martin':['anna martin'],'paul martin':['paul martin']}
        self.assertEqual(mentions_avec_titres(texte,mentions,groupes),mentions)

    def test_titre_autonome(self):
        texte='Le Grand Ancien parla.'
        obtenu=mentions_avec_titres(texte,[],{})
        self.assertEqual(obtenu[0]['alias'],'Le Grand Ancien')
