"""
model_llengua/punts.py -- Quines paraules del text català són ambigües i
quines frases valencianes candidates en surten. No necessita cap model:
només el lèxic i el motor.

Tres tipus de punt, tots trets de `traductor/data/lexic_general.json` (cap
paraula escrita ací), sempre amb la forma ambigua al costat CATALÀ:

- `colisio`: entrades `problema: "colision_homonima"` amb la mateixa
  `forma_problematica` i valencians distints ("cop" -> "colp" / "vegada").
  El motor no la tradueix (dos candidats sense canònica).
- `irresoluble`: `homonimia_lexica` on les lectures comparteixen categoria
  i spaCy no pot decidir ("calces", "gandula"; des del 29/10/2026 també
  "nou", "manca", "recuita"..., perquè els `lemas` diuen que l'adjectiu
  també fa de nom). El motor tradueix sempre; els candidats són la
  traducció i deixar la paraula catalana.
- `resoluble`: `homonimia_lexica` que spaCy ja resol dins del motor
  ("deu", "reeixida"). Des del 29/10/2026 també passen pel model (que
  només canvia el motor si guanya per més de `marge`).

Cada candidat es construïx sobre una "base neutra" (la frase traduïda pel
motor amb la paraula ambigua sense tocar): es posa el candidat i es fa
concordar el determinant d'abans ("un cop" -> "una vegada") i, des del
11/11/2026, la resta de paraules que concorden amb el nom segons spaCy
("molts cops" -> "moltes vegades", "un altre cop" -> "una altra vegada").
L'opció `concordanca="variants"` (la de per defecte fins al 19/11/2026)
proposa a més les formes de l'altre gènere de les dos paraules d'abans i
deixa triar al model, però sense mirar si depenen del nom: "és absolut un
cop" -> "és absoluta una vegada".
"""

from __future__ import annotations

import copy
import itertools
import json
from dataclasses import dataclass, field
from pathlib import Path

from ..rules import (
    te_problema,
    _CATEGORIES_LEMA_RE,
    _CONTRACCIO_A_FEMENI,
    _POS_PER_CATEGORIA,
    LEXIC_GENERAL_PATH,
    Token,
    carrega_homografs,
    corregeix_article_abans,
    corregeix_contraccio_al_abans,
    corregeix_determinant_abans,
    corregeix_elisio_de_abans,
    detokenize,
    preserva_majuscula,
    separa_prefix_elidit,
)
from ..rules.cat_val.conjugacions_dict import _inici_de_frase
from ..rules.pos_tagger import _GENERE_CURT, dependencia, es_pronom_personal, genere_de

TIPUS = ("colisio", "irresoluble", "resoluble")
# Des del 29/10/2026 (decisió de l'usuari) també els resolubles passen pel
# model: spaCy ja ha decidit dins del motor, i el model només ho canvia si
# guanya per més de `marge`.
TIPUS_PER_DEFECTE = TIPUS


def carrega_punts(path: Path = LEXIC_GENERAL_PATH) -> dict[str, dict]:
    """`{forma catalana: {"tipus", "candidats", "categoria", "lectures"}}`.
    `categoria` és la de l'entrada (la lectura dialectal) i `lectures`, les
    categories de cada lectura dels `lemas` (només als homògrafs).

    >>> p = carrega_punts()
    >>> p["cop"]["tipus"], p["cop"]["candidats"], p["cops"]["candidats"]
    ('colisio', ['colp', 'vegada'], ['colps', 'vegades'])
    >>> p["calces"]["tipus"], p["calces"]["candidats"], p["nou"]["tipus"], p["deu"]["tipus"]
    ('irresoluble', ['bragues', 'calces'], 'irresoluble', 'resoluble')
    >>> p["calces"]["categoria"], [sorted(l) for l in p["calces"]["lectures"]]
    ('n', [['n'], ['n']])
    """
    resolubles, _ = carrega_homografs(path)
    punts: dict[str, dict] = {}
    for e in json.loads(Path(path).read_text(encoding="utf-8")):
        forma = (e.get("forma_problematica") or "").strip().lower()
        catalan = (e.get("catalan") or "").strip().lower()
        valencia = (e.get("valenciano") or "").strip()
        if not forma or forma != catalan or not valencia or " " in valencia:
            continue
        if te_problema(e, "colision_homonima"):
            p = punts.setdefault(forma, {"tipus": "colisio", "candidats": [], "categoria": e.get("categoria"),
                                         "lectures": []})
            if valencia not in p["candidats"]:
                p["candidats"].append(valencia)
        elif te_problema(e, "homonimia_lexica"):
            tipus = "resoluble" if forma in resolubles else "irresoluble"
            lectures = [{c.strip() for c in m.group(1).split(",")}
                        for lema in e.get("lemas") or [] for m in [_CATEGORIES_LEMA_RE.search(lema)] if m]
            punts[forma] = {"tipus": tipus, "candidats": [valencia, forma], "categoria": e.get("categoria"),
                            "lectures": lectures}
    punts = {f: p for f, p in punts.items() if len(p["candidats"]) > 1}
    # Gèneres de les lectures de nom de la forma catalana (fitxer
    # morfològic; 19/11/2026): "nou" només és nom en femení (el fruit).
    from ..rules.cat_val.concordanca_genere_sn import generes_de_nom

    for forma, generes in generes_de_nom(punts).items():
        punts[forma]["generes_nom"] = frozenset(generes)
    return punts


@dataclass
class Punt:
    index: int
    paraula: str           # la forma catalana, sense prefix elidit
    prefix: str            # "l'", "d'"... o ""
    tipus: str
    candidats: list[str]
    motor: str | None      # el candidat que ha triat el motor (None: cap)
    puntuacions: dict = field(default_factory=dict)  # candidat -> dades del model
    frases: dict = field(default_factory=dict)  # candidat -> frase valenciana completa (sense model)
    tria: str | None = None
    pos: str = ""          # etiqueta POS de l'etiquetador (Apertium) de la paraula dins de la frase
    categoria: str | None = None   # categoria de la lectura dialectal (la de l'entrada)
    lectures: list = field(default_factory=list)  # categories de cada lectura (`lemas`)
    decidit: str = ""      # "etiqueta", "model" o "motor": qui ha fet la tria
    genere: str = ""       # Gender de l'etiquetador de la paraula ("Masc", "Fem" o "")
    genere_det: str = ""   # Gender de l'etiquetador del determinant just d'abans (si n'hi ha)
    sentit: str | None = None  # candidat que tria un classificador de sentit (col·lisions; 11/11/2026)
    pronom_abans: bool = False  # la paraula d'abans és un pronom personal (13/11/2026)
    det_indefinit_fem_sg: bool = False  # just abans, "una" (DET indefinit, femení, singular; 13/11/2026)
    det_fem_sg: bool = False  # just abans, qualsevol DET femení singular ("la", "una"; 19/11/2026)
    verb_form: str = ""    # VerbForm de l'etiquetador ("Part": el participi fa d'adjectiu; 19/11/2026)
    generes_nom: frozenset = frozenset()  # gèneres de les lectures de nom de la forma catalana (19/11/2026)
    majuscula_mig: bool = False  # en majúscula i no a l'inici de frase: possible nom propi (24/11/2026)
    # dependència del parser d'spaCy, només si l'etiqueta és ADJ i la lectura dialectal és nom (26/11/2026)
    dep: str = ""


_CATEGORIA_PER_POS = {pos: cat for cat, poss in _POS_PER_CATEGORIA.items() for pos in poss}
# Relacions de dependència en què un "adjectiu" (etiqueta ADJ) fa de nom (26/11/2026,
# vore `decisio_etiqueta`): complement d'un nom ("un sac de nous") i aposició o
# enumeració ("gandules i para-sols"). NO subjecte ni objecte: en text real el
# parser posa `obj` a adjectius de veritat ("construir aquest edifici nou",
# "en crea de nous") i el model els canviava per "anou(s)" (4 greus en 2.643
# frases de MaCoCu, document viu 4.30).
_DEP_NOMINALS = frozenset({"nmod", "appos"})


def decisio_etiqueta(punt: Punt) -> str | None:
    """Primera capa per als homògrafs irresolubles. Si l'etiquetador
    (Apertium; fins al 30/11/2026, spaCy) dona a la paraula una categoria
    distinta de la de la lectura dialectal (la de l'entrada), eixa lectura
    és impossible i es deixa la paraula catalana:
    "molt gandula" (ADJ; "hamaca" és nom), "un nou procés" (ADJ), "a les nou"
    (NUM), "la regió manca de..." (VERB, encara que el verb no estiga als
    `lemas`). Si dona la categoria dialectal (NOUN), pot ser qualsevol
    de les dos lectures (un adjectiu també fa de nom: "el nou", "una
    gandula"): no decidix (`None`) i passa al model de llengua. Sense
    etiqueta coneguda, tampoc.

    Abans (fins al 29/10/2026) només es decidia si la categoria era d'una
    altra lectura dels `lemas`: "manca" VERB passava al model i, sense
    guanyar per `marge`, quedava "carència".

    Concordança amb el determinant (03/11/2026): si spaCy diu ADJ però el
    gènere de l'adjectiu no és el del determinant d'abans ("una nou", "les
    nous": "nou" adjectiu és masculí), la lectura d'adjectiu és impossible
    i spaCy s'ha equivocat: no decidix i passa al model. Només amb ADJ i
    només el gènere: un numeral pot fer de nom amb qualsevol article ("la
    nou" = la jugadora del dorsal nou), i "les nou" (hores) no s'ha de
    tocar.

    >>> p = Punt(0, "gandula", "", "irresoluble", ["hamaca", "gandula"], "hamaca",
    ...          categoria="n", lectures=[{"adj", "n"}, {"n"}])
    >>> p.pos = "ADJ"; decisio_etiqueta(p)
    'gandula'
    >>> p.pos = "NOUN"; decisio_etiqueta(p) is None
    True
    >>> p.pos = "VERB"; decisio_etiqueta(p)
    'gandula'
    >>> p.pos = "PUNCT"; decisio_etiqueta(p) is None
    True

    Determinant: adjectiu masculí darrere de determinant femení -> al model;
    amb el mateix gènere, o amb NUM, spaCy decidix igual que abans:

    >>> p.pos, p.genere, p.genere_det = "ADJ", "Masc", "Fem"; decisio_etiqueta(p) is None
    True
    >>> p.genere_det = "Masc"; decisio_etiqueta(p)
    'gandula'
    >>> p.pos, p.genere_det = "NUM", "Fem"; decisio_etiqueta(p)
    'gandula'

    Pronom personal just abans (13/11/2026): darrere de "tu", "jo", "ens",
    "hi"... no pot vindre un nom, només un verb ("Tu manques de paciència",
    "Si tu manques a la reunió"). Si la lectura dialectal és un nom, és
    impossible i es deixa la paraula catalana, diga el que diga spaCy de la
    paraula mateixa (a "manques" li dona NOUN o ADJ, mai VERB):

    >>> q = Punt(0, "manques", "", "irresoluble", ["faltes", "manques"], "faltes",
    ...          pos="NOUN", categoria="n", pronom_abans=True)
    >>> decisio_etiqueta(q)
    'manques'
    >>> q.pronom_abans = False; decisio_etiqueta(q) is None
    True

    Numeral darrere de "una" (13/11/2026): spaCy dona "nou" com a NUM quasi
    sempre ("Ha caigut una nou de l'arbre"), però darrere d'un determinant
    indefinit femení singular no pot ser "nou" (nueve): passa al model. "la
    nou" (el dorsal) i "unes nou hores" (aproximat) seguixen sent numeral:

    >>> n = Punt(0, "nou", "", "irresoluble", ["anou", "nou"], "anou", pos="NUM", categoria="n",
    ...          det_indefinit_fem_sg=True)
    >>> decisio_etiqueta(n) is None
    True
    >>> n.det_indefinit_fem_sg = False; decisio_etiqueta(n)
    'nou'

    Gènere del nom (19/11/2026, errors d'AINA): si el determinant d'abans
    té un gènere que no té cap lectura de nom de la forma catalana (fitxer
    morfològic: "nou" només és nom en femení), la lectura de nom és
    impossible, diga el que diga spaCy: "el nou de Bowie", "arriba el nou"
    (spaCy: NOUN) es queden "nou". Només amb el determinant: el gènere que
    spaCy dona a la paraula mateixa falla massa ("panotxes torrades",
    masculí). "deu" és nom en els dos gèneres: no s'aplica. Una contracció
    d'article masculí ("dels", "al", "pel"...) compta com a determinant
    masculí (24/11/2026, vore `detecta`): "dels deus" es queda "deus".

    >>> n = Punt(0, "nou", "", "irresoluble", ["anou", "nou"], "anou", pos="NOUN", categoria="n",
    ...          genere_det="Masc", generes_nom=frozenset({"f"}))
    >>> decisio_etiqueta(n)
    'nou'
    >>> n.genere_det = "Fem"; decisio_etiqueta(n) is None
    True
    >>> n.genere_det, n.genere = "", "Masc"; decisio_etiqueta(n) is None
    True

    Els resolubles ("deu", "reeixida") també passen per ací des del
    19/11/2026 (abans el model podia canviar "per deu estats" ->
    "per brollador estats" encara que spaCy diguera NUM). Dos matisos, per
    a no perdre frases bones dels benchmarks: un numeral darrere de
    QUALSEVOL determinant femení singular passa al model ("la deu del
    bosc", que spaCy dona NUM), i un participi compta com a adjectiu ("van
    ser reeixides"):

    >>> d = Punt(0, "deu", "", "resoluble", ["brollador", "deu"], "deu", pos="NUM", categoria="n")
    >>> decisio_etiqueta(d)
    'deu'
    >>> d.det_fem_sg = True; decisio_etiqueta(d) is None
    True
    >>> r = Punt(0, "reeixides", "", "resoluble", ["exitoses", "reeixides"], "reeixides",
    ...          pos="VERB", verb_form="Part", categoria="adj")
    >>> decisio_etiqueta(r) is None
    True

    Majúscula a mitja frase (24/11/2026): és quasi sempre un nom propi ("La
    Gandula", la secció d'un diari; el restaurant "La Deu"; "Deu" per
    "Déu"; "Mossenaires Nous") i es deixa la paraula catalana, diga el que
    diga spaCy. A l'inici de frase o tota en majúscules ("RENTADORA") no
    s'aplica:

    >>> g = Punt(0, "Gandula", "", "irresoluble", ["hamaca", "gandula"], "hamaca",
    ...          pos="PROPN", categoria="n", majuscula_mig=True)
    >>> decisio_etiqueta(g)
    'gandula'

    Adjectiu en lloc de nom (26/11/2026): spaCy dona ADJ a "nous" o "manques"
    també quan fan de nom ("un sac de nous", "un quilo de nous"). Si la
    lectura dialectal és un nom i el parser diu que la paraula és complement
    d'un nom o aposició (`dep`: `nmod`, `appos`), la lectura d'adjectiu no és
    segura i passa al model. Com a objecte (`obj`) no: el parser s'hi
    equivoca massa amb adjectius de veritat. Amb `amod` (modifica
    un nom: "un cotxe nou") o com a predicat ("és molt gandula": ROOT),
    spaCy decidix com abans:

    >>> n = Punt(0, "nous", "", "irresoluble", ["anous", "nous"], "anous", pos="ADJ", categoria="n",
    ...          dep="nmod")
    >>> decisio_etiqueta(n) is None
    True
    >>> n.dep = "amod"; decisio_etiqueta(n)
    'nous'
    """
    catala = next(c for c in punt.candidats if c.lower() == punt.paraula.lower())
    if punt.majuscula_mig:
        return catala
    if punt.pronom_abans and punt.categoria == "n":
        return catala
    genere_det = _GENERE_CURT.get(punt.genere_det)
    if (punt.categoria == "n" and genere_det and punt.generes_nom and "mf" not in punt.generes_nom
            and genere_det not in punt.generes_nom):
        return catala  # "el nou": la forma catalana no és nom masculí
    cat = _CATEGORIA_PER_POS.get(punt.pos)
    if punt.pos == "VERB" and punt.verb_form == "Part":
        cat = "adj"
    if not cat or cat == punt.categoria:
        return None
    if punt.pos == "ADJ" and punt.genere and punt.genere_det and punt.genere != punt.genere_det:
        return None
    if punt.pos == "NUM" and (punt.det_indefinit_fem_sg or (punt.tipus == "resoluble" and punt.det_fem_sg)):
        return None  # "una nou", "la deu": no pot ser el numeral (vore més amunt)
    if punt.pos == "ADJ" and punt.categoria == "n" and punt.dep in _DEP_NOMINALS:
        return None  # "un sac de nous": fa de nom (vore més amunt)
    return catala


def detecta(tokens: list[Token], punts: dict[str, dict], tipus=TIPUS_PER_DEFECTE) -> list[Punt]:
    """Punts ambigus dels tokens que ha deixat el motor. Una paraula que ja
    ha consumit una altra regla ("cop de puny" -> "punyada") no compta.

    >>> from ..rules.cat_val.engine import RuleEngineInvers
    >>> motor, punts = RuleEngineInvers(), carrega_punts()
    >>> [(p.paraula, p.motor) for p in detecta(motor.tradueix_tokens("Un cop més, les calces."), punts)]
    [('cop', None), ('calces', 'bragues')]
    >>> detecta(motor.tradueix_tokens("Va rebre un cop de puny."), punts)
    []

    Una contracció d'article masculí just abans ("dels", "als", "pel"...)
    és, per al gènere, un determinant masculí (24/11/2026): spaCy la dona
    ADP sense gènere i "dels deus" (els déus) passava al model, que triava
    "brolladors" ("deus" només és nom en femení):

    >>> [(p.paraula, p.genere_det) for p in detecta(motor.tradueix_tokens("La voluntat dels deus."), punts)]
    [('deus', 'Masc')]
    """
    trobats = []
    for i, tok in enumerate(tokens):
        if tok.surface.isspace():
            continue
        prefix_resta = separa_prefix_elidit(tok.surface)
        prefix, paraula = prefix_resta if prefix_resta else ("", tok.surface)
        info = punts.get(paraula.lower())
        if info is None or info["tipus"] not in tipus:
            continue
        # el motor pot haver apostrofat dins del token ("la gandula" -> "" + "l'hamaca")
        traduida = separa_prefix_elidit(tok.translated)
        actual = (traduida[1] if traduida else tok.translated).lower()
        if info["tipus"] == "colisio":
            if tok.is_translated and actual not in info["candidats"]:
                continue
            motor = actual if tok.is_translated else None
        else:
            if actual not in {c.lower() for c in info["candidats"]}:
                continue
            motor = actual
        j_abans = next((j for j in range(i - 1, -1, -1) if not tokens[j].surface.isspace()), None)
        abans = tokens[j_abans] if j_abans is not None else None
        genere_det = abans.gender if abans is not None and abans.pos == "DET" else ""
        if not genere_det and abans is not None and abans.surface.lower() in _CONTRACCIO_A_FEMENI:
            genere_det = "Masc"  # "dels deus": contracció d'article masculí (24/11/2026)
        pronom_abans = j_abans is not None and es_pronom_personal(tokens, j_abans)
        det_fem_sg = (abans is not None and abans.pos == "DET" and abans.gender == "Fem"
                      and abans.number == "Sing")
        det_una = det_fem_sg and abans.pron_type == "Ind"
        majuscula_mig = (paraula[:1].isupper() and not paraula.isupper()
                         and not _inici_de_frase(tokens, i))  # "La Gandula", "Deu dirà" (24/11/2026)
        # el parser, només quan pot canviar la decisió (26/11/2026, vore `decisio_etiqueta`)
        dep = dependencia(tokens, i) if tok.pos == "ADJ" and info["categoria"] == "n" else ""
        trobats.append(Punt(i, paraula, prefix, info["tipus"], list(info["candidats"]), motor,
                            pos=tok.pos, categoria=info["categoria"], lectures=info["lectures"],
                            genere=tok.gender, genere_det=genere_det, pronom_abans=pronom_abans,
                            det_indefinit_fem_sg=det_una, det_fem_sg=det_fem_sg, verb_form=tok.verb_form,
                            generes_nom=info.get("generes_nom", frozenset()), majuscula_mig=majuscula_mig,
                            dep=dep))
    return trobats


def base_neutra(motor, text: str, punts: list[Punt]) -> list[Token]:
    """La frase traduïda pel motor amb les paraules dels punts SENSE tocar
    (ni elles ni el seu article): la base sobre la qual es posa cada
    candidat. Cal perquè el motor, quan apostrofa, posa l'"l'" dins de la
    paraula ("la gandula" -> "" + "l'hamaca")."""
    return motor.tradueix_tokens(text, protegits=frozenset(p.index for p in punts))


def _genere_original(tok: Token, paraula: str) -> str:
    return _GENERE_CURT.get(tok.gender, "") or genere_de(paraula.lower())


_CONCORDANCA = None


def _concordanca():
    """La regla de concordança de gènere (una sola instància; el fitxer
    morfològic el compartix amb la del motor)."""
    global _CONCORDANCA
    if _CONCORDANCA is None:
        from ..rules.cat_val.concordanca_genere_sn import ConcordancaGenereSnRule

        _CONCORDANCA = ConcordancaGenereSnRule()
    return _CONCORDANCA


def aplica_candidat(base: list[Token], punt: Punt, candidat: str) -> list[Token]:
    """Còpia de `base` (vore `base_neutra`) amb `candidat` al lloc del punt.
    Si és la paraula catalana mateixa, no es toca res més. Si no, i el
    gènere canvia (o no se sap el de l'original), el determinant d'abans
    concorda amb el del candidat, i després apòstrof i contraccions.

    >>> from ..rules.cat_val.engine import RuleEngineInvers
    >>> motor = RuleEngineInvers()
    >>> def prova(text, candidat):
    ...     p = detecta(motor.tradueix_tokens(text), carrega_punts(), TIPUS)[0]
    ...     return detokenize(aplica_candidat(base_neutra(motor, text, [p]), p, candidat))
    >>> prova("Un cop acabada la reunió, marxem.", "vegada"), prova("Un cop acabada la reunió.", "colp")
    ('Una vegada acabada la reunió, marxem.', 'Un colp acabada la reunió.')
    >>> prova("Ha trencat la nou amb el martell.", "anou"), prova("Ha trencat la nou amb el martell.", "nou")
    ("Ha trencat l'anou amb el martell.", 'Ha trencat la nou amb el martell.')
    >>> prova("Arribarem a les nou del matí.", "nou")
    'Arribarem a les nou del matí.'

    Les paraules de darrere també concorden (11/11/2026), però no un
    participi amb subjecte propi:

    >>> prova("La deu de muntanya és freda i cristal·lina.", "brollador")
    'El brollador de muntanya és fred i cristal·lí.'
    >>> prova("Un cop acabat el partit, marxem.", "vegada")
    'Una vegada acabat el partit, marxem.'
    """
    tt = copy.deepcopy(base)
    tok = tt[punt.index]
    tok.translated = punt.prefix + preserva_majuscula(punt.paraula, candidat)
    tok.is_translated = True
    if punt.prefix or candidat.lower() == punt.paraula.lower():
        return tt
    # Gènere del candidat: el del diccionari si és una forma amb
    # `cambio_genero` ("brollador"); si no, el que endevina spaCy.
    regla = _concordanca()
    nou = regla.genere_nou(candidat) or genere_de(candidat.lower())
    original = _genere_original(tok, punt.paraula)
    if nou and nou != original:
        corregeix_determinant_abans(tt, punt.index, nou)
        # I la resta de paraules que concorden amb el nucli, també les de
        # DARRERE (11/11/2026): abans "La deu de muntanya és freda" ->
        # "El brollador de muntanya és freda" (benchmark_genero #67).
        regla.concorda_dependents(tt, punt.index, nou)
    corregeix_contraccio_al_abans(tt, punt.index)
    corregeix_article_abans(tt, punt.index)
    corregeix_elisio_de_abans(tt, punt.index)
    return tt


# --- Variants de concordança (opció experimental `concordanca="variants"`) ---
# El motor només corregix el determinant immediatament anterior i només el
# que coneix ("un"/"una", "el"/"la"...). "Molts cops" -> "molts vegades",
# "un altre cop" -> "un altre vegada". Ací es proposen formes de l'altre
# gènere per a les (fins a) dos paraules d'abans que spaCy etiqueta com a
# determinant, adjectiu, numeral o pronom, amb les terminacions regulars
# del femení/masculí; el model de llengua tria quina frase és bona (si una
# forma no existix, la veurà improbable). Cap paraula escrita a mà.
_CAT_CONCORDA = {"DET", "ADJ", "NUM", "PRON"}


def _formes_genere(paraula: str, genere: str) -> set[str]:
    """Formes regulars de `paraula` en el gènere `genere` ("m"/"f").

    >>> sorted(_formes_genere("molts", "f")), sorted(_formes_genere("altre", "f"))
    (['moltes'], ['altra'])
    >>> sorted(_formes_genere("pocs", "f")), sorted(_formes_genere("primer", "f"))
    (['poques'], ['primera'])
    >>> sorted(_formes_genere("diverses", "m")), sorted(_formes_genere("poques", "m"))
    (['diversos'], ['pocos', 'pocs'])
    >>> sorted(_formes_genere("una", "m")), sorted(_formes_genere("tres", "f"))
    (['un', 'une'], [])
    """
    p = paraula.lower()
    formes = set()
    if genere == "f":
        if p.endswith("es"):  # ja té forma de femení plural ("tres", "altres")
            pass
        elif p.endswith("s"):  # plural: -s / -os -> -es (poc -> poques)
            arrel = p[:-2] if p.endswith("os") else p[:-1]
            if arrel.endswith("c"):
                arrel = arrel[:-1] + "qu"
            elif arrel.endswith("g"):
                arrel = arrel + "u"
            formes.add(arrel + "es")
        elif p.endswith("e"):  # altre -> altra
            formes.add(p[:-1] + "a")
        elif not p.endswith("a"):  # un -> una, primer -> primera
            formes.add(p + "a")
    elif p.endswith("es"):  # moltes -> molts / moltos (el model tria)
        arrel = p[:-2]
        if arrel.endswith("qu"):
            arrel = arrel[:-2] + "c"
        elif arrel.endswith("gu"):
            arrel = arrel[:-1]
        formes |= {arrel + "os"} if arrel.endswith("s") else {arrel + "s", arrel + "os"}
    elif p.endswith("a"):  # una -> un / une, altra -> altr / altre
        formes |= {p[:-1], p[:-1] + "e"}
    formes.discard(p)
    return {f for f in formes if len(f) > 1}


def variants_concordanca(base: list[Token], punt: Punt, candidat: str) -> list[list[Token]]:
    """`aplica_candidat` i, si el candidat té un gènere conegut distint de
    l'original, les combinacions amb les paraules d'abans canviades de
    gènere.

    >>> from ..rules.cat_val.engine import RuleEngineInvers
    >>> motor = RuleEngineInvers()
    >>> text = "Molts cops no sabem què fer."
    >>> p = detecta(motor.tradueix_tokens(text), carrega_punts())[0]
    >>> sorted(detokenize(v) for v in variants_concordanca(base_neutra(motor, text, [p]), p, "vegades"))
    ['Moltes vegades no sabem què fer.']

    No es proposen variants d'un adjectiu que va davant del determinant: no
    és del sintagma (18/11/2026):

    >>> text = "L'aïllament és absolut un cop arribes dins de la cova."
    >>> p = detecta(motor.tradueix_tokens(text), carrega_punts())[0]
    >>> [detokenize(v) for v in variants_concordanca(base_neutra(motor, text, [p]), p, "vegada")]
    ["L'aïllament és absolut una vegada arribes dins de la cova."]

    (Des del 11/11/2026 `aplica_candidat` ja posa "Moltes" amb la regla de
    concordança, i la variant "Molts vegades" no es genera.)
    """
    primera = aplica_candidat(base, punt, candidat)
    variants = [primera]
    nou = genere_de(candidat.lower())
    if not nou or punt.prefix or candidat.lower() == punt.paraula.lower():
        return variants
    if nou == _GENERE_CURT.get(base[punt.index].gender, ""):
        return variants
    anteriors = []
    j = punt.index - 1
    vist_det = False
    while j >= 0 and len(anteriors) < 2:
        if primera[j].surface.isspace():
            j -= 1
            continue
        if primera[j].pos not in _CAT_CONCORDA or not primera[j].translated.isalpha():
            break
        # El determinant obri el sintagma nominal: abans d'ell només hi pot
        # haver un altre determinant ("tots els cops"), no un adjectiu del
        # predicat ("és absolut un cop" -> "absoluta una vegada", que KenLM
        # preferia per 0,25 punts; 18/11/2026).
        if vist_det and primera[j].pos != "DET":
            break
        vist_det = vist_det or primera[j].pos == "DET"
        anteriors.append(j)
        j -= 1
    opcions = [[primera[j].translated] + [preserva_majuscula(primera[j].translated, f)
                                           for f in sorted(_formes_genere(primera[j].translated, nou))]
               for j in anteriors]
    for combinacio in itertools.product(*opcions):
        if all(c == primera[j].translated for c, j in zip(combinacio, anteriors)):
            continue
        v = copy.deepcopy(primera)
        for c, j in zip(combinacio, anteriors):
            v[j].translated = c
        variants.append(v)
    return variants


def frases_candidates(base: list[Token], punt: Punt, concordanca: str = "motor") -> dict[str, list[list[Token]]]:
    """`{candidat: [variants de tokens]}` (una sola variant amb
    `concordanca="motor"`)."""
    if concordanca == "variants":
        return {c: variants_concordanca(base, punt, c) for c in punt.candidats}
    return {c: [aplica_candidat(base, punt, c)] for c in punt.candidats}


__all__ = ["TIPUS", "TIPUS_PER_DEFECTE", "Punt", "carrega_punts", "decisio_etiqueta", "detecta", "base_neutra",
           "aplica_candidat", "variants_concordanca", "frases_candidates", "detokenize"]
