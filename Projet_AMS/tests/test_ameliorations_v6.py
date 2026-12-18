import unittest
from src.ameliorations_v6 import construire_lexique, ajouter_mentions, qualifier_fonctions
from src.alias import construire_personnages
from src.extraction import tokeniser
from src.validation import valider_chapitre


def verifier(texte, occurrences):
    return valider_chapitre({'characters':construire_personnages(occurrences), 'occurrences':occurrences}, tokeniser(texte))


class TestV6(unittest.TestCase):
    def test_numero_dans_antidictionnaire(self):
        texte='Je suis Fleur-des-Bois Deux, dit-elle. Fleur-des-Bois Deux sourit.'
        lex=construire_lexique([texte],{}, {'je','deux'})
        self.assertIn('fleur-des-bois deux',lex)
        occ=ajouter_mentions(texte,[],lex,{})
        self.assertEqual(len([o for o in occ if o['character_id']==lex['fleur-des-bois deux']]),2)
        self.assertTrue(verifier(texte,occ))

    def test_noms_numerotes_distincts(self):
        texte='Fleur-des-Bois Deux sourit. Fleur-des-Bois Trois répondit.'
        lex=construire_lexique([texte],{}, {'deux','trois'})
        self.assertNotEqual(lex['fleur-des-bois deux'],lex['fleur-des-bois trois'])

    def test_diminutif(self):
        texte='Venez, Max ! Son fils Max sourit. Maxime Durand est assis.'
        groupes={'maxime durand':['maxime','durand','maxime durand']}
        lex=construire_lexique([texte],groupes,{'venez'})
        self.assertEqual(lex['max'],'maxime durand')
        self.assertTrue(verifier(texte,ajouter_mentions(texte,[],lex,groupes)))

    def test_nom_complet(self):
        texte='Nous attendons Paul André Martin.'
        g={'martin':['martin']}
        lex=construire_lexique([texte],g,{'nous'})
        self.assertEqual(lex['paul andré martin'],'martin')
        occ=ajouter_mentions(texte,[{'character_id':'martin','alias':'Martin','start_token':4,'end_token':4}],lex,g)
        self.assertEqual(occ[0]['alias'],'Paul André Martin')
        self.assertTrue(verifier(texte,occ))

    def test_ne_pas_fusionner_titres_ambigus(self):
        texte='Le Roi sourit. Sire !'
        self.assertEqual(ajouter_mentions(texte,[],{}, {'a':['roi a'],'b':['roi b']}),[])

    def test_titre_unique(self):
        texte='Oui, Sire ! Le Roi sourit.'
        occ=ajouter_mentions(texte,[],{}, {'a':['roi alex']})
        self.assertEqual([o['character_id'] for o in occ],['a','a'])
        self.assertTrue(verifier(texte,occ))

    def test_filtrer_imperatifs(self):
        texte='Excusez-moi ! Excusez-moi ! Excusez-moi, dit-il.'
        self.assertNotIn('excusez-moi',construire_lexique([texte],{},set()))

    def test_exclure_ouvrage(self):
        texte='L’Atlas, répondit-il, est un livre. Atlas ! Atlas parla.'
        self.assertNotIn('atlas',construire_lexique([texte],{},set()))

    def test_nom_rare_introduit(self):
        texte='Le robot s’appelait, selon la tradition, Zorlan et servait le roi.'
        lex=construire_lexique([texte],{},set())
        self.assertIn('zorlan',lex)
        self.assertTrue(verifier(texte,ajouter_mentions(texte,[],lex,{})))

    def test_coupure(self):
        texte='Fleur-\ndes-Bois Deux sourit.'
        occ=ajouter_mentions(texte,[],{'fleur-des-bois deux':'fleur'}, {})
        self.assertEqual(occ[0]['alias'],'Fleur- des-Bois Deux')
        self.assertTrue(verifier(texte,occ))

    def test_titres_qualifies_distincts(self):
        texte='Le Maire de Valonne parla au Maire de Rive.'
        occ=ajouter_mentions(texte,[],{}, {}, qualifications={('maire','valonne'):'alex'})
        self.assertEqual([o['character_id'] for o in occ],['alex','maire rive'])
        self.assertTrue(verifier(texte,occ))

    def test_qualification_appuyee_par_nom(self):
        texte='Martin de Valonne écoute le Maire de Valonne.'
        occ=[{'character_id':'martin','alias':'Martin','start_token':0,'end_token':0}]
        ch=[({'occurrences':occ},texte,tokeniser(texte),'exemple')]
        self.assertEqual(qualifier_fonctions(ch,{'maire':{'martin'}}),{('maire','valonne'):'martin'})

if __name__=='__main__': unittest.main()
