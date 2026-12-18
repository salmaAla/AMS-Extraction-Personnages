"""Compléments de reconnaissance fondés sur des indices lexicaux du livre.

Pas de graphe de référence ni de correction des sorties chapitre par chapitre.
Les règles s'appliquent à tous les textes, en conservant les positions V5.
"""
import re
from collections import Counter, defaultdict

from src.alias import supprimer_chevauchements
from src.ameliorations import MOT, TITRES_ETENDUS, normaliser
from src.extraction import tokeniser

NOM = r"[A-ZÀ-ÖØ-ÞŒ][A-Za-zÀ-ÖØ-öø-ÿŒœ]*(?:-[A-Za-zÀ-ÖØ-öø-ÿŒœ]+)*"
# Le numéro peut constituer le deuxième terme d'un nom propre : il ne
# doit pas être rejeté par l'antidictionnaire dans ce cas particulier.
NOMBRE = r"(?:Un|Deux|Trois|Quatre|Cinq|Six|Sept|Huit|Neuf|Dix|Onze|Douze|Treize|Quatorze|Quinze|Seize|Vingt|Trente|Quarante|Cinquante|Soixante|Cent)(?:-[A-Za-zÀ-ÖØ-öø-ÿŒœ]+)*"
HUMAIN = (r"(?:fils|fille|épouse|époux|frère|sœur|ami|amie|héros|héroïne|prophète|"
          r"roi|reine|général|lieutenant|auteur|docteur|professeur|collègue|camarade|"
          r"nommé|nommée|appelé|appelée|nommait|prénom|surnom|présente|successeur)")
# Verbes impliquant typiquement un interlocuteur ou une action humaine.
ACTION = (r"(?:dit|disait|répondit|répondait|répliqua|demanda|demandait|ajouta|"
          r"poursuivit|murmura|soupira|sourit|souriait|parlait|parla|sanglota|"
          r"riait|éclata|s[’']écria|s[’']exclama|hésita|gazouilla|pépia|"
          r"bredouilla|intervint|protesta|expliqua|déclara|ordonna|"
          r"s[’']arrangea|est un idiot|est une idiote|se mordit|secoua la tête|haussa les épaules|"
          r"l[’']imitait|se mit à|fit la moue|avait raison|s[’']inclina)")
LIEU = r"(?:planète|ville|secteur|district|région|quartier|monde|université|rue|monts?|station|société|institution|édifice|domaine)"


def _mots(texte):
    return list(re.finditer(MOT, texte))


def _normal(texte):
    return ' '.join(tokeniser(texte.casefold()))


def _imperatif(mot):
    return bool(re.search(r"-(?:moi|toi|vous|nous|le|la|les|lui|y|en)$", mot.casefold()))


def _alias(texte):
    return re.sub(r'\s+', ' ', texte).strip()


def construire_lexique(textes, groupes, anti):
    """Repère les nouveaux noms à partir d'indices humains explicites."""
    connus = defaultdict(set)
    for identifiant, formes in groupes.items():
        for f in formes:
            connus[_normal(f)].add(identifiant)
            n = normaliser(f)
            if n:
                connus[n].add(identifiant)
    caps, low, geo, preuves = Counter(), Counter(), Counter(), defaultdict(set)
    titres_oeuvres=set()
    formes = defaultdict(Counter)
    for texte in textes:
        for m in _mots(texte):
            mot = m.group(); n = mot.casefold()
            if mot.islower(): low[n] += 1
            elif mot[0].isupper(): caps[n] += 1
        for m in re.finditer(r'(?<!\w)('+NOM+r')(?=\s*(?:,[^,\n]{0,50},\s*)?est un livre\b)', texte):
            titres_oeuvres.add(m[1].casefold())
        for m in re.finditer(r'(?i:\b'+LIEU+r'\s+(?:d[’\']|de\s+)?)('+NOM+r'(?:\s+'+NOM+r')?)', texte):
            for w in tokeniser(m[1]): geo[w.casefold()] += 1
        patrons = [
            ('humain', r'(?i:\b'+HUMAIN+r'\s*[,]?\s+)('+NOM+r'(?:[ \t\n]+'+NOM+r'){0,2})'),
            ('action', r'(?<!\w)('+NOM+r'(?:[ \t\n]+'+NOM+r'){0,2})\s*,?\s+(?i:'+ACTION+r')\b'),
            ('action', r'(?i:\b'+ACTION+r'\s+)('+NOM+r'(?:[ \t\n]+'+NOM+r'){0,2})(?=\s*[,.;:!?»])'),
            ('nom', r'(?i:\b(?:s[’\']appelait|s[’\']appelle|m[’\']appelle|se nommait|du nom de|de son nom)\s*(?:,\s*selon la tradition,\s*)?\s*)('+NOM+r'(?:[ \t\n]+'+NOM+r'){0,2})'),
            ('numero', r'(?<!\w)('+NOM+r'-[A-Za-zÀ-ÖØ-öø-ÿŒœ-]+\s+'+NOMBRE+r')(?!\w)'),
            ('auteur', r'(?i:\b(?:ouvrage|œuvre|roman|livre)\s+d[’\'])('+NOM+r'(?:[ \t\n]+'+NOM+r'){0,2})'),
            ('apposition', r'(?<!\w)('+NOM+r'(?:[ \t\n]+'+NOM+r'){0,2})\s*,\s*(?i:(?:son|sa|leur|l[’\'])\s*(?:fils|fille|ami|amie|épouse|époux|frère|sœur)|qui\s+(?:parlait|répondit|dit|sourit))\b'),
            ('objet', r'(?i:\b(?:accuser|interroger|rencontrer|retrouver|épouser|assassiner|tuer|convaincre)\s+)('+NOM+r')(?=\s|[,.!?])'),
            ('numero_ordinal', r'(?<!\w)('+NOM+r'\s+(?:Ier|Ire|II|III|IV|VI|VII|VIII|IX|X))(?!\w)'),
            ('adresse', r',\s*('+NOM+r')\s*[!?]'),
            ('liste_auteurs', r'(?i:œuvres littéraires[^:.!?]{0,60}:\s*)('+NOM+r'(?:\s*,\s*'+NOM+r'){1,5})'),
        ]
        for typ, motif in patrons:
            for m in re.finditer(motif, texte):
                parties = re.split(r'\s*,\s*',m[1]) if typ=='liste_auteurs' else [m[1]]
                for partie in parties:
                    mots = tokeniser(partie)
                    # Enlever les mots fonctionnels ou impératifs en tête d'un groupe.
                    if typ not in {'numero','numero_ordinal'}:
                        while mots and (mots[0].casefold() in anti or _imperatif(mots[0])):
                            mots.pop(0)
                    # Enlever un éventuel mot fonctionnel après le nom ; pour
                    # les noms numérotés, conserver le numéro même s'il est fréquent.
                    acceptes=[]
                    for mot in mots:
                        if typ not in {'numero','numero_ordinal'} and (mot.casefold() in anti or mot.casefold() in TITRES_ETENDUS or _imperatif(mot)):
                            break
                        acceptes.append(mot)
                    if not acceptes: continue
                    n=' '.join(acceptes).casefold()
                    preuves[n].add(typ); formes[n][_alias(partie)] += 1
    # Un patronyme déjà identifié peut être précédé de deux prénoms.
    # On ne propage pas une forme inventée : le nom complet doit apparaître.
    for texte in textes:
        for m in re.finditer(r'(?<![\w-])('+NOM+r'[ \t]+'+NOM+r'(?:[ \t]+'+NOM+r')?)(?![\w-])', texte):
            if any(w.isupper() for w in tokeniser(m[1])): continue
            mots=tokeniser(m[1].casefold())
            if any(w in anti or low[w] or geo[w] or _imperatif(w) for w in mots): continue
            if len(connus.get(mots[-1],set()))==1 and all(not connus.get(w) or connus[w]==connus[mots[-1]] for w in mots[:-1]):
                preuves[' '.join(mots)].add('patronyme')
    nouveaux = {}
    for n, types in sorted(preuves.items(),key=lambda x:(-len(x[0].split()),x[0])):
        if n in connus: continue
        mots=n.split()
        if not types & {'numero','numero_ordinal'} and any(low[w] or geo[w] or w in anti or _imperatif(w) for w in mots): continue
        if len(n)<2 or n in titres_oeuvres or any(_imperatif(w) for w in mots): continue
        # Une adresse seule est trop peu fiable, mais sert à identifier un
        # diminutif compatible avec un prénom déjà reconnu (plus bas).
        cibles={k for w in mots for k in connus.get(w,set())}
        if len(mots)>1 and len(cibles)==1 and 'numero' not in types:
            cible=next(iter(cibles))
            if mots[-1] in connus or 'numero_ordinal' in types:
                nouveaux[n]=cible
                connus[n].add(cible)
                continue
        if len(mots)==1:
            # Diminutif initial : forme d'au moins trois lettres, jamais en
            # minuscules, appuyée par une adresse ou un indice de parenté.
            if len(n)>=3 and caps[n]>=2 and types & {'adresse','humain','apposition','action'}:
                candidats={k for a,ks in connus.items() if len(a.split())==1 and a.startswith(n) and len(a)>=len(n)+2 for k in ks}
                if len(candidats)==1:
                    nouveaux[n]=next(iter(candidats)); connus[n].add(nouveaux[n]); continue
            if not (types & {'humain','nom','apposition','auteur','liste_auteurs','action','objet'}): continue
            if types == {'objet'} and caps[n]<2: continue
            if types == {'action'} and caps[n]<2: continue
        if len(mots)>1 and 'numero' not in types and not types & {'humain','nom','auteur','apposition','action','patronyme'}: continue
        # Ne pas créer un doublon pour un constituant déjà associé à un nom.
        if cibles and 'numero' not in types: continue
        nouveaux[n]=n; connus[n].add(n)
    # Propager les formes courtes non ambiguës des nouveaux noms complets.
    proprietaires=defaultdict(set)
    for n,k in nouveaux.items():
        if len(n.split())>1:
            for w in n.split():
                if w not in anti and not low[w] and not geo[w] and w not in connus:
                    proprietaires[w].add(k)
    # Si un nom numéroté complet existe, ne pas créer un second nœud
    # à partir de sa forme tronquée (sauf ambiguïté).
    for n,k in list(nouveaux.items()):
        complets={c for f,c in nouveaux.items() if f.startswith(n+' ') and re.search(NOMBRE, f.split()[-1], re.I)}
        if len(complets)==1 and k==n: nouveaux[n]=next(iter(complets))
    for n, ks in proprietaires.items():
        if len(ks)==1 and caps[n]: nouveaux[n]=next(iter(ks))
    return nouveaux



def qualifier_fonctions(chapitres, roles_livre):
    """Distingue les titulaires de la même fonction selon le lieu cité.

    Une attribution à une personne nommée exige une forme « nom de Lieu »
    observée ou une reformulation explicite du titre dans le texte.
    """
    correspondances=defaultdict(set)
    lieux_par_role=defaultdict(set)
    motif=r"(?<!\w)(Maire|Gouverneur|Roi|Reine)\s+(?:de\s+|d[’'])("+NOM+r")"
    for donnees,texte,tokens,chapter_id in chapitres:
        for m in re.finditer(motif,texte):
            lieux_par_role[m[1].casefold()].add(m[2].casefold())
    for donnees,texte,tokens,chapter_id in chapitres:
        positions=_mots(texte)
        for o in donnees['occurrences']:
            if o['alias'].casefold().startswith(('le ', 'la ', 'l’')): continue
            apres=texte[positions[o['end_token']].end():]
            m=re.match(r"\s+(?:de\s+|d[’'])("+NOM+r")",apres)
            if not m: continue
            lieu=m[1].casefold()
            for role, lieux in lieux_par_role.items():
                if lieu in lieux and o['character_id'] in roles_livre[role]:
                    correspondances[(role,lieu)].add(o['character_id'])
        for m in re.finditer(motif+r"[.!…\s—-]{1,25}On l[’']appelle le (Grand Ancien)",texte):
            correspondances[(m[1].casefold(),m[2].casefold())].add(m[3].casefold())
    return {k:next(iter(v)) for k,v in correspondances.items() if len(v)==1}

def ajouter_mentions(texte, occurrences, lexique, groupes, roles_livre=None, qualifications=None):
    """Repère les noms nouveaux et restaure les formes exactes coupées."""
    positions=_mots(texte)
    debut_index={m.start():i for i,m in enumerate(positions)}
    fin_index={m.end():i for i,m in enumerate(positions)}
    resultat=[dict(o) for o in occurrences]
    dictionnaire=dict(lexique)
    prop=defaultdict(set)
    for k, fs in groupes.items():
        for f in fs:
            prop[_normal(f)].add(k)
    for n, ks in prop.items():
        if len(ks)==1 and n not in dictionnaire: dictionnaire[n]=next(iter(ks))
    for nom, cible in sorted(dictionnaire.items(),key=lambda x:(-len(x[0]),x[0])):
        # Un mot composé peut contenir un saut de ligne OCR après le tiret.
        motif=r'(?<![\w-])'+r'\s+'.join(re.escape(w).replace(r'\-',r'-[ \t]*\n?[ \t]*') for w in nom.split())+r'(?![\w-])'
        for m in re.finditer(motif,texte,re.I):
            if not m[0][0].isupper() or re.search(r'\n[ \t]*\n',m[0]): continue
            debut,fin=debut_index.get(m.start()),fin_index.get(m.end())
            if debut is None or fin is None: continue
            if nom not in lexique and not re.search(r'-\s+',m[0]): continue
            # Étendre le titre antérieur, comme en V5.
            if debut>0 and positions[debut-1].group().casefold() in TITRES_ETENDUS:
                sep=texte[positions[debut-1].end():positions[debut].start()]
                if re.fullmatch(r'\.?\s+',sep) and '\n\n' not in sep:
                    debut-=1
            resultat.append({'character_id':cible,'alias':_alias(texte[positions[debut].start():positions[fin].end()]),'start_token':debut,'end_token':fin})
    # Un titre qualifié est plus précis que le titre seul. Il peut désigner
    # une personne différente du titulaire déjà connu.
    for m in re.finditer(r"(?<!\w)(?:(?:[Ll]e|[Ll]a)\s+)?(Maire|Gouverneur|Roi|Reine)\s+(?:de\s+|d[’'])("+NOM+r")",texte):
        debut,fin=debut_index.get(m.start()),fin_index.get(m.end())
        if debut is None or fin is None: continue
        cle=(m[1].casefold(),m[2].casefold())
        cible=(qualifications or {}).get(cle,' '.join(cle))
        resultat=[o for o in resultat if o['end_token']<debut or o['start_token']>fin]
        resultat.append({'character_id':cible,'alias':_alias(m[0]),'start_token':debut,'end_token':fin})
    # Une appellation composée déjà reconnue peut aussi être utilisée sans article.
    for m in re.finditer(r"(?<!\w)(?:(?:[Ll]e|[Ll]a)\s+)?Grand Ancien(?![\w-])",texte):
        debut,fin=debut_index.get(m.start()),fin_index.get(m.end())
        if debut is None or fin is None: continue
        if any(o['start_token']<=fin<=o['end_token'] for o in resultat): continue
        if not any(o['character_id']=='grand ancien' for o in occurrences): continue
        resultat.append({'character_id':'grand ancien','alias':_alias(m[0]),'start_token':debut,'end_token':fin})
    # Titres autonomes capitalisés : uniquement lorsque la fonction est
    # attribuable à un seul personnage dans le référentiel du livre.
    roles=defaultdict(set)
    for k,fs in groupes.items():
        for f in fs:
            mots=tokeniser(f.casefold())
            if len(mots)>1 and mots[0] in {'empereur','roi','reine','commissaire','inspecteur','maire','lieutenant','général','colonel'}:
                roles[mots[0]].add(k)
    for titre, ids in (roles_livre or {}).items(): roles[titre].update(ids)
    # Sire est la forme d'adresse d'un souverain, si non ambigu.
    souverains=roles['empereur']|roles['roi']
    if len(souverains)==1: roles['sire']=souverains
    titres=r'(?:Empereur|Roi|Reine|Commissaire|Inspecteur|Maire|Lieutenant|Général|Colonel|Sire)'
    for m in re.finditer(r'(?<!\w)(?:(?:[Ll]e|[Ll]a)\s+|[Ll][’\'])?('+titres+r')(?![\w-])',texte):
        ks=roles[m[1].casefold()]
        if len(ks)!=1: continue
        if m[1]!='Sire' and m[0]==m[1]: continue
        if m[1]=='Sire' and m[0]==m[1] and not re.match(r'\s*[,!?»]',texte[m.end():]): continue
        debut,fin=debut_index.get(m.start()),fin_index.get(m.end())
        if debut is None or fin is None: continue
        if any(o['start_token']<=fin<=o['end_token'] for o in resultat): continue
        resultat.append({'character_id':next(iter(ks)),'alias':_alias(m[0]),'start_token':debut,'end_token':fin})
    return supprimer_chevauchements(resultat)
