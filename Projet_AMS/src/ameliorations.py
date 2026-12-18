"""Reconnaissance complémentaire : indices explicites et titres observés."""
import re
from collections import Counter, defaultdict

from src.extraction import TITRES, VERBES_PAROLE, tokeniser, lire_chapitre
from src.alias import supprimer_chevauchements

MOT = r"[A-Za-zÀ-ÖØ-öø-ÿŒœ]+(?:-[A-Za-zÀ-ÖØ-öø-ÿŒœ]+)*"
NOM = r"[A-ZÀ-ÖØ-ÞŒ][A-Za-zÀ-ÖØ-öø-ÿŒœ-]+"
TITRES_ETENDUS = TITRES | {"r", "sieur", "dame", "oncle", "tante", "saint", "sainte", "mme", "mlle", "mr"}
INDICES_NOM = r"(?:nomm[ée]e?|se nommait|du nom de|de son nom|mon nom est|un certain|une certaine|s[’']appelle|prénom|voici mon collègue|voici ma collègue|je me nomme|sous le nom de|se présenta)"


def forme_nom(mot, anti):
    return mot[0].isupper() and mot.casefold() not in anti and mot.casefold() not in TITRES_ETENDUS


def normaliser(alias):
    mots = tokeniser(alias.casefold())
    while mots and mots[0] in TITRES_ETENDUS:
        mots.pop(0)
    return ' '.join(mots)


def indices_explicites(textes, anti):
    """Retourne les noms explicitement introduits dans le texte, sans liste de personnages."""
    noms = set()
    verbes = '|'.join(sorted(VERBES_PAROLE | {'pépia', 'gazouilla', 'ordonna', 'fit', 'soupira'}, key=len, reverse=True))
    titres = '|'.join(re.escape(t) for t in sorted(TITRES_ETENDUS - {'r', 'maire', 'empereur', 'saint', 'sainte'}, key=len, reverse=True))
    motif = re.compile(r'(?<!\w)(?i:' + INDICES_NOM + r'|' + titres + r'\.?|R\.)\s*[:,]?\s*[«“]?\s*(' + NOM + r'(?:[ \t\n]+' + NOM + r'){0,2})')
    parole = re.compile(r'(?<!\w)(?:' + verbes + r')\s+(' + NOM + r'(?:[ \t\n]+' + NOM + r'){0,1})(?=\s*[,.:;!?»])', re.I)
    for texte in textes:
        for regex in (motif, parole):
            for m in regex.finditer(texte):
                mots = tokeniser(m[1]); resultat = []
                for mot in mots:
                    if not forme_nom(mot, anti):
                        break
                    resultat.append(mot.casefold())
                if resultat and not any(w in {"sœurs", "frères", "policiers", "clandestins", "mathématicien"} for w in resultat):
                    noms.add(' '.join(resultat))
    return noms


def enrichir_groupes(groupes, fichiers, anti):
    textes = [lire_chapitre(f) for f in fichiers]
    groupes = {k:set(v) for k,v in groupes.items()}
    indices = indices_explicites(textes, anti)
    # Compléter un nom simple connu par un nom composé attesté dans le livre.
    frequences = Counter()
    minuscules = Counter()
    for texte in textes:
        minuscules.update(w for w in tokeniser(texte) if w.islower())
        for m in re.finditer(r'(?<!\w)'+NOM+r'(?:[ \t]+|[ \t]*\n[ \t]*)'+NOM+r'(?!\w)', texte):
            mots = tokeniser(m[0]);
            if len(mots)==2 and all(forme_nom(x, anti) for x in mots):
                frequences[' '.join(x.casefold() for x in mots)] += 1
    def proprietaires():
        d=defaultdict(set)
        for k,formes in groupes.items():
            for f in formes:
                d[normaliser(f)].add(k)
        return d
    # Les noms complets introduits par un indice explicite ont la priorité.
    for nom in sorted(indices, key=lambda n:(-len(n.split()),n)):
        prop=proprietaires()
        if nom in prop: continue
        composants = set().union(*(prop.get(m,set()) for m in nom.split()))
        if len(nom.split())>1 and len(composants)==1:
            cible=next(iter(composants)); groupes[cible].add(nom)
        elif not composants:
            groupes.setdefault(nom,set()).add(nom)
    # Associer le nom complet et ses variantes seulement si le propriétaire est unique.
    prop=proprietaires()
    for nom,f in frequences.items():
        if nom in prop: continue
        mots=nom.split()
        cibles=set().union(*(prop.get(m,set()) for m in mots))
        if len(cibles)==1 and (f>=2 or nom in indices or (mots[-1] in prop and not minuscules[mots[0]] and "-" not in mots[0])):
            cible=next(iter(cibles))
            # Ne pas créer de faux nom composé si le groupe possède déjà un autre nom complet.
            complets={normaliser(a) for a in groupes[cible] if len(normaliser(a).split())>1}
            if not complets or nom in complets:
                groupes[cible].add(nom)
    # Les composants d'un nom complet servent d'alias s'ils ne désignent qu'un groupe.
    prop=proprietaires(); composants=defaultdict(set)
    for k,formes in groupes.items():
        for f in formes:
            n=normaliser(f)
            if len(n.split())>=2:
                for m in n.split():
                    if m not in anti and m not in TITRES_ETENDUS and not minuscules[m] and not any(x.startswith(m+"-") for x in prop):
                        composants[m].add(k)
    for mot,cibles in composants.items():
        if len(cibles)==1 and not prop.get(mot):
            groupes[next(iter(cibles))].add(mot)
    # Un même individu peut porter des identités différentes, explicitement
    # reliées par le récit. Ne fusionner que des formes déjà reconnues.
    for texte in textes:
        for m in re.finditer(r"("+NOM+r"),\s+sous la forme de\s+("+NOM+r")\s+et sous celle de\s+("+NOM+r")", texte):
            prop=proprietaires()
            cibles=[prop.get(n.casefold(),set()) for n in m.groups()]
            if all(len(c)==1 for c in cibles):
                ids=[next(iter(c)) for c in cibles]
                for autre in dict.fromkeys(ids[1:]):
                    if autre!=ids[0]:
                        groupes[ids[0]].update(groupes.pop(autre))
    return {k:sorted(v) for k,v in groupes.items()}


def mentions_avec_titres(texte, occurrences, groupes):
    """Conserve la forme exacte d'un titre, même en minuscules ou suivi d'un point."""
    positions=list(re.finditer(MOT,texte))
    prop=defaultdict(set)
    for k,formes in groupes.items():
        for f in formes:
            prop[normaliser(f)].add(k)
    resultat=[]
    # Repérer les mots composés coupés à la ligne, sans modifier la tokenisation.
    # L'alias conserve la coupure normalisée en espace, et les bornes restent exactes.
    index_debut={m.start():i for i,m in enumerate(positions)}
    index_fin={m.end():i for i,m in enumerate(positions)}
    for m in re.finditer(r"(?<!\w)"+NOM+r"(?:[ \t]+"+NOM+r")?-\s*\n\s*[A-Za-zÀ-ÖØ-öø-ÿŒœ]+",texte):
        forme=re.sub(r"-\s*\n\s*","-",m[0]).casefold()
        cibles=prop.get(forme,set())
        if len(cibles)==1 and m.start() in index_debut and m.end() in index_fin:
            debut,fin=index_debut[m.start()],index_fin[m.end()]
            resultat.append({"character_id":next(iter(cibles)),"alias":re.sub(r"\s+"," ",m[0]),"start_token":debut,"end_token":fin})
    for occ in occurrences:
        debut,fin=occ['start_token'],occ['end_token']
        # Un titre existant fait partie de la mention. Sinon, étendre au titre précédent.
        premier=positions[debut].group()
        if premier.casefold() not in TITRES_ETENDUS and debut>0:
            precedent=positions[debut-1].group()
            sep=texte[positions[debut-1].end():positions[debut].start()]
            if (precedent.casefold() in TITRES_ETENDUS - {"saint", "sainte"} and re.fullmatch(r'\.?\s+',sep)
                and '\n\n' not in sep and (precedent.casefold()!='r' or '.' in sep)):
                debut-=1
        # Reconstituer uniquement les espaces ; conserver le point d'un titre.
        alias=re.sub(r'\s+',' ',texte[positions[debut].start():positions[fin].end()])
        resultat.append({**occ,'alias':alias,'start_token':debut})
    # Les titres capitalisés précédés d'un article défini peuvent désigner une
    # personne précise. Exclure les titres génériques, pluriels ou ambigus.
    titres_cibles=defaultdict(set)
    for o in resultat:
        mots=tokeniser(o['alias'])
        if len(mots)>1 and mots[0].casefold() in {'maire','empereur'}:
            titres_cibles[mots[0].casefold()].add(o['character_id'])
    for k,formes in groupes.items():
        for f in formes:
            mots=tokeniser(f)
            if len(mots)>1 and mots[0].casefold() in {'maire','empereur'}:
                titres_cibles[mots[0].casefold()].add(k)
    for m in re.finditer(r"(?<!\w)(?:[Ll]e\s+|[Ll][’'])(Maire|Empereur|Grand Ancien)(?![\w-])",texte):
        debut=index_debut.get(m.start()); fin=index_fin.get(m.end())
        if debut is None or fin is None: continue
        titre=m[1].casefold()
        cibles=titres_cibles.get(titre,set())
        if titre=='grand ancien':
            cible=titre
        elif len(cibles)==1:
            cible=next(iter(cibles))
        else:
            continue
        # Ne pas raccourcir un titre accompagné d'un nom propre dans le texte.
        if any(o['start_token']<=fin<=o['end_token'] for o in resultat): continue
        resultat.append({"character_id":cible,"alias":re.sub(r"\s+"," ",m[0]),"start_token":debut,"end_token":fin})
    resultat = supprimer_chevauchements(resultat)
    # Résoudre les noms de famille ambigus lorsque des indices existent.
    # Une mention collective reste distincte des personnes individuelles.
    frequences = Counter(o['character_id'] for o in resultat)
    for o in resultat:
        nom = o['alias'].casefold()
        if ' ' in nom or o['character_id'] != nom:
            continue
        autres = {k for k,formes in groupes.items() if k != nom and any(
            len(normaliser(f).split()) >= 2 and normaliser(f).split()[-1] == nom
            for f in formes)}
        hommes = {k for k,formes in groupes.items() if k != nom and any(
            f.casefold() in {'maître '+nom, 'monsieur '+nom} for f in formes)}
        femmes = {k for k,formes in groupes.items() if k != nom and any(
            f.casefold() in {'maîtresse '+nom, 'madame '+nom} for f in formes)}
        debut=o['start_token']
        if debut>0 and positions[debut-1].group().casefold() in {'les','des','aux'}:
            continue
        if len(hommes)==1 and femmes:
            o['character_id']=next(iter(hommes))
        elif autres:
            classes=sorted(autres,key=lambda k:(-frequences[k],k))
            if frequences[classes[0]]>=2 and (len(classes)==1 or frequences[classes[0]]>=2*max(1,frequences[classes[1]])):
                o['character_id']=classes[0]
    return resultat
