"""
pos_tagger.py -- Etiquetatge POS OPCIONAL, cridat per `engine.py`
just despres de `marca_noms_propis()` i abans de les 9 capes de regles.

Des del 30/11/2026 l'etiquetatge (POS, morfologia, lema i `genere_de`) el
fa Apertium (`apertium.py`) si està instal·lat; si no, o amb
`AVLIZADOR_ETIQUETADOR=spacy`, spaCy com fins ara. spaCy continua fent el
parser de dependències (`analitza(..., amb_parser=True)`, per a
`concordanca_genere_sn.py` i `dependencia`) i els lemes dels models
entrenats amb ell (`model_llengua/lemes.py`, `sentit.py`). Les mesures i els
casos d'avall són d'spaCy.

Per que fa falta (07/10/2026): `ConjugacionsDictRule` fa un lookup exacte
forma_valenciana -> forma_catalana sobre `conjugacions_dialectals.json`.
Eixe fitxer ve de conjugar milers de verbs (`conjugaciones_nuevo.json` en
sol aporta 5.465), i amb tants verbs es inevitable que una forma conjugada
RARA coincidisca per casualitat amb una paraula MOLT mes freqüent d'una
atra categoria gramatical. Casos reals trobats al benchmark de 150 frases:

    "persones" (substantiu, "people")   -> lookup diu "personis" (verb "personar")
    "pares"    (substantiu, "parents")  -> lookup diu "paris"    (verb "parar")
    "projectes"(substantiu, "projects") -> lookup diu "projectis"(verb "projectar")
    "pobles"   (substantiu, "peoples")  -> lookup diu "poblis"   (verb "poblar")
    "plomes"   (substantiu, "feathers substantiu")  -> lookup diu "plomis" (verb "plomar")

`_marca_ambigues_dins_del_mateix_fitxer` (sync_data.py) NOMES detecta
col·lisions INTERNES: la mateixa paraula valenciana amb >=2 traduccions
catalanes DINS del mateix fitxer font del proveïdor (aixo es el que marca
`problematica: true`, p.ex. "base"/"entre"/"centre"). Els 5 casos de dalt
NOMES tenen UNA entrada cadascun al seu fitxer font (el verb rar nomes es
conjuga una vegada per a eixa persona), aixi que mai es marquen
`problematica` -- la col·lisio es amb una paraula d'un fitxer QUE NI TAN
SOLS EXISTIX, perque els lexicons del proveïdor son DIFERENCIALS (nomes
llisten parelles que canvien d'un dialecte a l'atre; "persones", "pobles",
"projectes"... son identiques als dos dialectes, per aixo cap fitxer les
llista). No hi ha cap llista "de l'atra categoria gramatical" contra la
que comparar -- l'unica senyal possible es el CONTEXT de la frase, i aixo
es justament el que fa un POS tagger.

Verificat amb el benchmark real (07/10/2026, ca_core_news_sm): spaCy
etiqueta correctament les 5 paraules de dalt com a NOUN en les seues
frases reals del benchmark, i NO trenca cap cas ja conegut de
`ConjugacionsDictRule` (oferisca/tinguen -> VERB, germanes -> NOUN ja
protegida per `EXCLUSIONS_HOMOGRAF`).

DEPENDENCIA OPCIONAL de veres (vore el camp `Token.pos` a `rules/__init__.py`,
que ja existia per a aixo mateix): si `spacy` o el model `ca_core_news_sm`
no estan instal·lats, `etiqueta()` no fa res -- cap token rep `pos`, i
`ConjugacionsDictRule` cau exactament al comportament d'abans (aplica el
lookup sense cap filtre). El pipeline de `traductor/` mai falla ni
requerix spaCy per a funcionar; nomes guanya esta protecció extra quan
spaCy esta disponible.

Segon problema, mateixa arrel, trobat el 08/10/2026 -- col·lisió
d'INDICATIU/SUBJUNTIU en 3a persona del plural: en valencià, el present
d'indicatiu i el present de subjuntiu de la 3a plural es poden escriure
IGUAL ("ells creuen" indicatiu / "que ells creuen" subjuntiu), mentre que
en català sempre es distinguixen ("creuen" / "creuin"). Com l'indicatiu
no canvia, els lexicons diferencials nomes llisten la fila de subjuntiu
-- exactament el mateix mecanisme que el problema de dalt, pero afecta a
**9.220 formes (el 20% de tota la taula)**, no 5 paraules soltes.

`etiqueta()` TAMBE omple `Token.mood` (el tret `Mood` d'spaCy: "Ind",
"Sub"...) per si podia servir ací. **Provat i DESCARTAT el mateix
08/10/2026**: la idea era "si spaCy diu Ind, no apliques la fila de
subjuntiu". Pero spaCy diu "Ind" quasi SEMPRE per a estes formes, siga
quina siga la veritat -- no nomes en els 20 casos on de veres tocava
indicatiu, sino TAMBE en casos on hui la traducció a subjuntiu ja es
CORRECTA i ja funciona ("puguen"→"puguin", "siguen"→"siguin",
"tinguen"→"tinguin", verificat amb el benchmark real i amb doctests ja
existents). És a dir, `Mood` no distingix res ací -- es un valor per
defecte quan la forma no es reconeguda de l'entrenament (`ca_core_news_sm`
es català central), no una classificació real. Fer-ho servir per a
bloquejar hauria introduit regressions noves (trencar "puguen"/"siguen"
que hui van bé) a canvi d'arreglar els 24 casos coneguts -- NO es fa
servir per a res de moment. `Token.mood` es queda calculat (es informació
diagnostica útil, vore `traça_verbs_fallats.py` a pipeline/03_seleccio_de_model/)
pero cap regla el consulta hui. Si en el futur es decidix atacar este
problema, la solució haurà de ser una atra (possiblement estendre
`postprocessat_llm/` a esta persona tambe, amb LLM, no amb spaCy sol).

Tercer us, mateixa capa -- `Token.gender` (afegit 08/10/2026, vore
`concordanca_dos_dues.py`): el tret `Gender` d'spaCy sobre NOUN/ADJ per a
la concordanca "dos"/"dues" sense marcador explicit davant ("dos entitats"
-> "dues entitats"). Provat sobre 5 frases reals del benchmark amb
col·lisio coneguda: 6 de 7 paraules rellevants
(entitats/xifres/llengües/terceres/parts/geminada) be etiquetades Fem; UNA
(`consonants`) mal etiquetada Masc (hauria de ser Fem, "la consonant"). A
diferencia de `Mood`, este tret SI s'usa -- pero nomes com a senyal
POSITIVA (si diu Fem, corregix; si diu Masc/buit/no disponible, no toca
res), mateixa filosofia de "preferix fals negatiu" que la resta del
projecte.
"""

from __future__ import annotations

import os
import warnings
from difflib import SequenceMatcher
from functools import lru_cache

from . import Token, apertium, separa_prefix_elidit, separa_sufix_elidit

_NLP = None
_CARREGAT = False


# Models en orde de preferència (22/10/2026): `md` encerta més el gènere i
# la morfologia ("gastos" masculí, subjuntius), a la mateixa velocitat que
# `sm` (264 frente a 257 frases/s, cat->val, 1 nucli) pero amb ~190 MB més
# de RAM (696 frente a 503 MB el procés sencer). Si `md` no està
# instal·lat, es fa servir `sm`.
MODELS_SPACY = ("ca_core_news_md", "ca_core_news_sm")


def _carrega_spacy():
    """Carrega el primer model de `MODELS_SPACY` que estiga instal·lat,
    una sola vegada per procés. Si `spacy` no esta instal·lat o no hi ha
    cap model, torna `None` en silenci (vore docstring del modul --
    dependencia opcional)."""
    global _NLP, _CARREGAT
    if _CARREGAT:
        return _NLP
    _CARREGAT = True
    _NLP = None
    try:
        import spacy
    except Exception:
        return None
    for model in MODELS_SPACY:
        try:
            # Sense "ner": cap regla usa entitats. El "parser" es carrega
            # (10/11/2026) perquè `concordanca_genere_sn.py` necessita
            # dependències, pero NO s'executa per defecte: `analitza()` el
            # desactiva en cada crida si no es demana (mesurat 21/10/2026:
            # sense parser 79->147 frases/s). Un sol model en memòria: un
            # segon model amb parser costava ~550 MB més, i amb FLOR el procés
            # ja passa de 2,7 GB.
            _NLP = spacy.load(model, exclude=["ner"])
            break
        except Exception:
            continue
    return _NLP


def analitza(text: str, amb_parser: bool = False):
    """Doc d'spaCy de `text`, o `None` si spaCy no hi és. Sense
    `amb_parser`, el parser no s'executa (POS, morfologia i lema, igual que
    abans del 10/11/2026); amb `amb_parser`, el doc porta `.dep_`/`.head`.
    `disable` va per crida, no canvia el model compartit (segur entre fils).

    >>> [t.dep_ for t in analitza("El poal estava ple.")]
    ['', '', '', '', '']
    >>> all(t.dep_ for t in analitza("El poal estava ple.", amb_parser=True))
    True
    """
    nlp = _carrega_spacy()
    if nlp is None:
        return None
    if amb_parser:
        return nlp(text)
    return nlp(text, disable=[p for p in ("parser",) if p in nlp.pipe_names])


_AVIS_SENSE_APERTIUM = False


def _usa_apertium() -> bool:
    """Si l'etiquetatge el fa Apertium (30/11/2026, vore `apertium.py`).
    `AVLIZADOR_ETIQUETADOR=spacy` torna a spaCy (el de fins ara, per a
    comparar). Si Apertium no hi és, spaCy, amb un avís la primera vegada."""
    global _AVIS_SENSE_APERTIUM
    if os.environ.get("AVLIZADOR_ETIQUETADOR", "apertium").lower() == "spacy":
        return False
    if apertium.disponible():
        return True
    if not _AVIS_SENSE_APERTIUM:
        _AVIS_SENSE_APERTIUM = True
        warnings.warn("Apertium (apertium-cat) no està disponible: l'etiquetatge el fa spaCy. "
                      "Vore AVLIZADOR_APERTIUM_DIR.", stacklevel=2)
    return False


def _analitza_sense_espais(text: str):
    """`(doc, desplaçament)`: l'anàlisi del text SENSE els espais del
    principi i del final (13/11/2026). Un espai al final canviava
    l'etiqueta d'spaCy ("Ha estat una reeixida " -> ADJ; sense l'espai,
    NOUN), i en la web és fàcil deixar-ne un. `desplaçament` = caràcters
    llevats del principi, per a tornar a les posicions del text sencer.
    L'anàlisi és d'Apertium si n'hi ha (30/11/2026), o d'spaCy.

    >>> doc, n = _analitza_sense_espais("  Hola. ")
    >>> n, [t.text for t in doc][0]
    (2, 'Hola')
    """
    net = text.strip()
    desp = len(text) - len(text.lstrip()) if net else 0
    if _usa_apertium():
        return apertium.analitza(net), desp
    return analitza(net), desp


def etiqueta(tokens: list[Token]) -> None:
    """Omple `tok.pos` (etiqueta POS universal d'spaCy: "VERB", "NOUN",
    "ADP"...) per a cada token-paraula de `tokens`, mutant-los en lloc.

    Es crida ABANS de qualsevol regla (per aixo fa falta `tok.surface`, no
    `tok.translated` -- en eixe moment son identics). Cerca cada paraula
    pel seu TEXT entre els tokens d'spaCy que cauen DINS del token (per
    posició: `tok.start` i `d.idx`; des del 03/11/2026 -- abans es prenia
    la primera aparició de la paraula a tota la frase, i un "el" pronom
    rebia l'etiqueta d'un "el" article anterior). La tokenitzacio d'spaCy
    no coincidix sempre amb la nostra (p.ex. "s'oferisca" es UN token
    nostre pero DOS per a spaCy), aixi que s'intenta primer amb la paraula
    sencera i, si no es troba, amb la part DESPRES d'un prefix elidit
    ("s'oferisca" -> "oferisca"); si tampoc, el token d'spaCy on comença
    la paraula.

    Si spaCy no esta disponible, no fa res -- tots els tokens es queden
    amb `pos == ""` (el valor per defecte de `Token`).

    >>> from . import tokenize, marca_noms_propis
    >>> toks = tokenize("Hi havia moltes persones al carrer.")
    >>> marca_noms_propis(toks)
    >>> etiqueta(toks)
    >>> [(t.surface, t.pos) for t in toks if t.surface == "persones"]
    [('persones', 'NOUN')]

    >>> toks = tokenize("Vull que els oferisca ajuda encara que tinguen pressa.")
    >>> marca_noms_propis(toks)
    >>> etiqueta(toks)
    >>> [(t.surface, t.pos) for t in toks if t.surface in ("oferisca", "tinguen")]
    [('oferisca', 'VERB'), ('tinguen', 'VERB')]

    Prefix elidit -- s'etiqueta la PARAULA, no el token sencer amb l'apostrof:

    >>> toks = tokenize("Vull que s'oferisca ajuda.")
    >>> marca_noms_propis(toks)
    >>> etiqueta(toks)
    >>> [(t.surface, t.pos) for t in toks if t.surface == "s'oferisca"]
    [("s'oferisca", 'VERB')]

    `mood` (afegit 08/10/2026, vore docstring del mòdul -- col·lisió
    d'indicatiu/subjuntiu en 3a plural): "creuen" ací es present
    d'indicatiu de "creure" ("creure" -- Mood=Ind), encara que
    `conjugacions_dialectals.json` nomes té la conjugació de subjuntiu
    d'un verb DISTINT ("creuar"):

    >>> toks = tokenize("Les dues terceres parts creuen que cal fer-ho.")
    >>> marca_noms_propis(toks)
    >>> etiqueta(toks)
    >>> [(t.surface, t.mood) for t in toks if t.surface == "creuen"]
    [('creuen', 'Ind')]

    `gender` (afegit 08/10/2026, vore docstring del mòdul i
    `concordanca_dos_dues.py`): el tret `Gender` d'spaCy per a NOUN/ADJ:

    >>> toks = tokenize("Hem creat dos entitats noves.")
    >>> marca_noms_propis(toks)
    >>> etiqueta(toks)
    >>> [(t.surface, t.gender) for t in toks if t.surface == "entitats"]
    [('entitats', 'Fem')]

    `lemma` (afegit 20/10/2026, vore `cat_val/incoatius.py`):

    >>> toks = tokenize("Aquest servei serveix per a tot.")
    >>> marca_noms_propis(toks)
    >>> etiqueta(toks)
    >>> [(t.surface, t.lemma) for t in toks if t.surface == "serveix"]
    [('serveix', 'servir')]

    `verb_form` (afegit 21/10/2026, vore `cat_val/per_a_infinitiu.py`), i
    verb amb pronom enclític enganxat: spaCy el partix en dos ("fer", "-ho")
    i abans no es trobava; ara es busca la part sense el pronom:

    >>> toks = tokenize("Cal temps per fer-ho bé.")
    >>> marca_noms_propis(toks)
    >>> etiqueta(toks)
    >>> [(t.surface, t.pos, t.verb_form) for t in toks if t.surface == "fer-ho"]
    [('fer-ho', 'VERB', 'Inf')]

    Els espais del principi i del final no canvien les etiquetes (13/11/2026):

    >>> def pos(text, paraula):
    ...     toks = tokenize(text); marca_noms_propis(toks); etiqueta(toks)
    ...     return next(t.pos for t in toks if t.surface == paraula)
    >>> pos("Ha estat una reeixida", "reeixida") == pos("  Ha estat una reeixida ", "reeixida")
    True
    """
    # "ʼ" (U+02BC) -> "’": spaCy només partix "l’Estat" amb l'apòstrof
    # habitual; el canvi no mou cap posició (un caràcter per un altre).
    text = "".join(t.surface for t in tokens).replace("ʼ", "’")
    doc, desp = _analitza_sense_espais(text)
    if doc is None:
        return
    idx = {d.i: d.idx + desp for d in doc}  # posició en el text sencer
    for tok in tokens:
        if not tok.surface[:1].isalpha():
            continue
        prefix_resta = separa_prefix_elidit(tok.surface)
        buscada = (prefix_resta[1] if prefix_resta else tok.surface).replace("ʼ", "’")
        candidates = [buscada.lower()]
        sufix_resta = separa_sufix_elidit(buscada)
        if sufix_resta is not None:
            candidates.append(sufix_resta[0].lower())
        # Per POSICIÓ (03/11/2026): només els tokens d'spaCy que cauen dins
        # d'este token. Abans es buscava la paraula a tot el document i es
        # prenia la PRIMERA aparició: "el" pronom rebia l'etiqueta d'un
        # "el" article anterior, "capacitat" la de "Capacitat" PROPN...
        fi = tok.start + len(tok.surface)
        dins = [d for d in doc if tok.start <= idx[d.i] < fi]
        dt = next((d for buscada_min in candidates for d in dins if d.text.lower() == buscada_min), None)
        if dt is None:
            # tokenització distinta: el token d'spaCy on comença la paraula
            inici = tok.start + len(tok.surface) - len(buscada)
            dt = next((d for d in doc if idx[d.i] <= inici < idx[d.i] + len(d.text)), None)
        if dt is None:
            continue
        tok.pos = dt.pos_
        mood = dt.morph.get("Mood")
        tok.mood = mood[0] if mood else ""
        gender = dt.morph.get("Gender")
        tok.gender = gender[0] if gender else ""
        verb_form = dt.morph.get("VerbForm")
        tok.verb_form = verb_form[0] if verb_form else ""
        pron_type = dt.morph.get("PronType")
        tok.pron_type = pron_type[0] if pron_type else ""
        number = dt.morph.get("Number")
        tok.number = number[0] if number else ""
        tok.lemma = dt.lemma_.lower()


def dependencia(tokens: list[Token], i: int) -> str:
    """Relació de dependència d'spaCy (`dep_`) de la paraula del token `i`
    (26/11/2026, vore `model_llengua.punts.decisio_etiqueta`). Executa el
    parser, que `etiqueta` no executa per a no perdre velocitat: només es
    crida per a les poques paraules ambigües que ho necessiten. "" si spaCy
    no hi és o no es troba la paraula.

    >>> from . import tokenize
    >>> toks = tokenize("Ha collit un sac de nous.")
    >>> dependencia(toks, next(i for i, t in enumerate(toks) if t.surface == "nous"))
    'nmod'
    >>> toks = tokenize("Hem comprat un cotxe nou.")
    >>> dependencia(toks, next(i for i, t in enumerate(toks) if t.surface == "nou"))
    'amod'
    """
    text = "".join(t.surface for t in tokens).replace("ʼ", "’")
    net = text.strip()
    if not net:
        return ""
    doc = analitza(net, amb_parser=True)
    if doc is None:
        return ""
    desp = len(text) - len(text.lstrip())
    tok = tokens[i]
    prefix_resta = separa_prefix_elidit(tok.surface)
    buscada = prefix_resta[1] if prefix_resta else tok.surface
    inici = tok.start + len(tok.surface) - len(buscada)
    dt = next((d for d in doc if d.idx + desp <= inici < d.idx + desp + len(d.text)), None)
    return dt.dep_ if dt is not None else ""


def es_participi(tokens: list[Token], i: int) -> bool:
    """`tokens[i]` és un participi segons spaCy? Si la paraula comença en
    majúscula, es torna a preguntar amb la paraula en minúscula: spaCy dona
    "Durada" de títol com a participi ("Durada de la mesura...") i en
    minúscula com a nom; el participi absolut ("Rebudes les
    conformitats...") seguix sent participi (05/11/2026).

    >>> from . import tokenize, marca_noms_propis
    >>> def prova(text, paraula):
    ...     toks = tokenize(text)
    ...     marca_noms_propis(toks)
    ...     etiqueta(toks)
    ...     return es_participi(toks, next(i for i, t in enumerate(toks) if t.surface == paraula))
    >>> prova("Durada de la mesura.", "Durada"), prova("Rebudes les conformitats, el jutge resol.", "Rebudes")
    (False, True)
    >>> prova("La carta rebuda ahir.", "rebuda"), prova("La rebuda de la carta.", "rebuda")
    (True, False)
    """
    tok = tokens[i]
    if tok.verb_form != "Part":
        return False
    if not tok.surface[:1].isupper():
        return True
    text = "".join(
        t.surface[:1].lower() + t.surface[1:] if j == i else t.surface
        for j, t in enumerate(tokens)
    ).replace("ʼ", "’")
    doc, desp = _analitza_sense_espais(text)
    if doc is None:
        return True
    dt = next((d for d in doc if d.idx + desp == tok.start), None)
    return dt is None or "Part" in dt.morph.get("VerbForm")


def es_pronom_personal(tokens: list[Token], i: int) -> bool:
    """`tokens[i]` és un pronom personal segons spaCy (PRON amb
    `PronType=Prs`: "tu", "jo", "ens", "hi", "et", "li"...)? Si la paraula
    comença en majúscula i spaCy no hi veu un pronom, es torna a preguntar
    en minúscula: a l'inici de frase "Tu" ix PROPN (13/11/2026).

    >>> from . import tokenize, marca_noms_propis
    >>> def prova(text, paraula):
    ...     toks = tokenize(text)
    ...     marca_noms_propis(toks)
    ...     etiqueta(toks)
    ...     return es_pronom_personal(toks, next(i for i, t in enumerate(toks) if t.surface == paraula))
    >>> prova("Tu manques de paciència.", "Tu"), prova("Si tu manques a la reunió.", "tu")
    (True, True)
    >>> prova("Ara ja només hi manques tu.", "hi"), prova("Les manques són greus.", "Les")
    (True, False)

    Un verb amb pronom elidit davant no compta (spaCy partix "S'" i
    "afegeixen", i el "s'" sí que és pronom):

    >>> prova("S'afegeixen nous apartats.", "S'afegeixen")
    False
    """
    tok = tokens[i]
    if tok.pos == "PRON" and tok.pron_type == "Prs":
        return True
    if not tok.surface[:1].isupper():
        return False
    text = "".join(
        t.surface[:1].lower() + t.surface[1:] if j == i else t.surface
        for j, t in enumerate(tokens)
    ).replace("ʼ", "’")
    doc, desp = _analitza_sense_espais(text)
    if doc is None:
        return False
    dt = next((d for d in doc if d.idx + desp == tok.start), None)
    return (dt is not None and dt.text.lower() == tok.surface.lower() and dt.pos_ == "PRON"
            and "Prs" in dt.morph.get("PronType"))


_GENERE_CURT = {"Masc": "m", "Fem": "f"}


@lru_cache(maxsize=4096)
def genere_de(paraula: str) -> str:
    """Gènere ("m"/"f") d'un nom segons Apertium o spaCy, o "" si no és segur.
    Substituïx `canvi_genere_lexic_avl.json` (22/10/2026, llista feta a mà
    amb una sola paraula): ni el lèxic del proveïdor ni cap altra font
    porta gènere.

    La paraula soltada sola no val (mesurat sobre els noms del lèxic:
    "xiquet" eixia femení), així que s'etiqueta dins de dos frases, una
    amb article masculí i una amb femení ("Veig el X ara." / "Veig la X
    ara.", o "els"/"les" si acaba en -s), i només es dona per bo si spaCy
    diu el mateix gènere a les dos: si es deixa portar per l'article, no
    en sap prou.

    >>> genere_de("vivenda"), genere_de("gastos"), genere_de("granera")
    ('f', 'm', 'f')

    Límits mesurats (22/10/2026, `ca_core_news_md`): de 27 noms de control,
    15 encerts, 2 errors (variants gràfiques, que no es consulten mai: vore
    `_es_variant_grafica`) i 10 sense resposta. Sense resposta, el
    determinant no es toca ("dacsa", "gasto", "bresquilla"). Amb `sm`
    eren 12 encerts i 7 errors ("dacsa" eixia masculí).

    Amb Apertium (30/11/2026), el gènere és el de les lectures de nom del
    diccionari d'`apertium-cat`, si totes coincidixen. Els tres de dalt hi
    són, amb gènere (era la falta principal d'spaCy). Si la paraula no hi
    és, no té lectura de nom o és "mf", no hi ha resposta:

    >>> genere_de("dacsa"), genere_de("gasto"), genere_de("bresquilla")
    ('f', 'm', 'f')
    >>> genere_de("consonants"), genere_de("artista"), genere_de("xorroll")
    ('f', '', '')
    """
    if not paraula:
        return ""
    if _usa_apertium():
        generes = {
            next((e for e in ("m", "f", "mf") if f"<{e}>" in lectura), "")
            for lectura in apertium.lectures(paraula)
            if lectura.split("+")[0].split("<", 1)[-1].startswith("n>")
        }
        return generes.pop() if len(generes) == 1 and generes <= {"m", "f"} else ""
    if _carrega_spacy() is None:
        return ""
    articles = ("els", "les") if paraula.lower().endswith("s") else ("el", "la")
    generes = set()
    for article in articles:
        doc = analitza(f"Veig {article} {paraula} ara.")
        trobat = next((t for t in doc if t.text.lower() == paraula.lower()), None)
        if trobat is None:
            return ""
        gender = trobat.morph.get("Gender")
        generes.add(gender[0] if gender else "")
    if len(generes) != 1:
        return ""
    return _GENERE_CURT.get(generes.pop(), "")


def _es_variant_grafica(a: str, b: str) -> bool:
    """Dos formes quasi iguals ("ametlla"/"ametla", "dipòsit"/"depòsit")
    són la mateixa paraula escrita diferent: mai canvien de gènere.
    Mesurat 22/10/2026 sobre els noms del lèxic: entre estos parells
    (ràtio >= 0,8) spaCy veia 11 canvis de gènere i només un era real
    ("joguines"/"joguets", que es perd)."""
    return SequenceMatcher(None, a.lower(), b.lower()).ratio() >= 0.8


def genere_tras_substitucio(tok: Token, forma: str, original: str = "") -> tuple[str, bool]:
    """Per a un nom `tok` que es tradueix per `forma`: torna `(gènere de
    la forma nova, si ha canviat respecte de l'original)`. El gènere
    original és el que spaCy dona a `tok` dins de la frase (etiquetat
    abans de les regles); el nou, `genere_de(forma)`. Sense dades segures
    de les dos bandes, no hi ha canvi. `original` és la paraula sense
    prefix elidit, si en portava ("l'escombra" -> "escombra").

    >>> t = Token("despeses", "despeses", pos="NOUN", gender="Fem")
    >>> genere_tras_substitucio(t, "gastos")
    ('m', True)
    >>> t = Token("dipòsit", "dipòsit", pos="NOUN", gender="Masc")
    >>> genere_tras_substitucio(t, "depòsit")
    ('m', False)
    """
    if tok.pos not in ("NOUN", "PROPN"):
        return "", False
    genere_original = _GENERE_CURT.get(tok.gender, "")
    if _es_variant_grafica(original or tok.surface, forma):
        return genere_original, False
    nou = genere_de(forma.lower().split()[0])  # "blat de moro" -> "blat"
    if not nou:
        return genere_original, False
    return nou, bool(genere_original) and nou != genere_original


if __name__ == "__main__":
    import doctest

    doctest.testmod(verbose=True)
