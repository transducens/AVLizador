"""
apertium.py -- Analitzador morfològic d'Apertium (`apertium-cat`) per a
`pos_tagger.py` (30/11/2026). Substituïx spaCy en l'etiquetatge (POS,
morfologia i lema) del motor; spaCy es queda per al parser de dependències
(`concordanca_genere_sn.py`) i per als lemes dels models entrenats amb ell
(`model_llengua/lemes.py`, `sentit.py`).

Per què: spaCy (`ca_core_news_md`) etiqueta malament paraules que el
diccionari d'Apertium coneix ("dacsa", "gasto", "bresquilla" no tenien
gènere; vore `pos_tagger.genere_de`), i les regles de gènere i de
desambiguació en depenen. Resultats en
`documentacio/resultats_apertium_etiquetador.md`.

Cadena (la del mode `cat-tagger` d'`apertium-cat`, amb la forma superficial):

    lt-proc -w cat.automorf.bin | cg-proc -w cat.rlx.bin | apertium-tagger -g -p cat.prob

`lt-proc` i `cg-proc` es queden oberts en mode "null flush" (`-z`): cada
text acaba en "\\0" i l'eixida també. `apertium-tagger` s'arranca per a
cada text (vore `analitza`).

Dades (02/12/2026): `cat.automorf.bin`, `cat.rlx.bin` i `cat.prob` van
dins del paquet (`data/apertium/`, `DIR_PAQUET`), copiats per
`scripts/sync_data.py` des d'`apertium/apertium-cat/`, on hi ha les fonts
d'`apertium-cat` (GPL 2.0; vore `apertium/README.md`).
`AVLIZADOR_APERTIUM_DIR` en dona una altra carpeta. Les eines (`lt-proc`,
`cg-proc`, `apertium-tagger`) s'instal·len a banda i es criden com a
processos externs. Si falten, o no llegixen els fitxers compilats
(`_prova`), `disponible()` torna False i `pos_tagger` usa spaCy.

Cada unitat d'Apertium es torna com una `Paraula` amb la mateixa interfície
que un token d'spaCy (`text`, `idx`, `i`, `pos_`, `lemma_`, `morph.get()`),
amb les etiquetes passades a les universals (UD) que ja consulten les
regles ("NOUN", "Fem", "Sub"...).
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import threading
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

FITXERS = ("cat.automorf.bin", "cat.rlx.bin", "cat.prob")
EINES = ("lt-proc", "cg-proc", "apertium-tagger")

# Caràcters reservats del format de flux d'Apertium: sense escapar, "a/b" o
# "[x]" trenquen l'anàlisi ("Malformed input stream") o es perden.
_RESERVATS_RE = re.compile(r"([\\\[\]^$/@<>{}])")

# Primera etiqueta d'Apertium -> POS universal.
_POS = {
    "n": "NOUN", "np": "PROPN", "adj": "ADJ", "det": "DET", "predet": "DET",
    "num": "NUM", "pr": "ADP", "adv": "ADV", "preadv": "ADV", "cnjcoo": "CCONJ",
    "cnjsub": "SCONJ", "cnjadv": "SCONJ", "prn": "PRON", "rel": "PRON", "ij": "INTJ",
    "vblex": "VERB", "vbser": "AUX", "vbhaver": "AUX", "vbmod": "AUX",
    "sent": "PUNCT", "cm": "PUNCT", "lpar": "PUNCT", "rpar": "PUNCT", "guio": "PUNCT",
    "lquest": "PUNCT", "apos": "PUNCT",
}
_MOOD = {"pri": "Ind", "pii": "Ind", "ifi": "Ind", "fti": "Ind", "cni": "Cnd",
         "prs": "Sub", "pis": "Sub", "imp": "Imp"}
_VERB_FORM = {"inf": "Inf", "ger": "Ger", "pp": "Part"}
_GENDER = {"m": "Masc", "f": "Fem"}
_NUMBER = {"sg": "Sing", "pl": "Plur"}
_PERSONA = {"p1", "p2", "p3"}
_TIPUS_DET = {"def": "Art", "dem": "Dem", "ind": "Ind", "qnt": "Ind", "pos": "Prs", "itg": "Int"}


class Morf(dict):
    """Trets morfològics com `Token.morph` d'spaCy: `get` torna una llista
    (buida si no hi ha el tret)."""

    def get(self, clau, defecte=None):
        return super().get(clau, [] if defecte is None else defecte)


@dataclass
class Paraula:
    """Una paraula analitzada, amb la interfície d'un token d'spaCy."""

    text: str
    idx: int
    i: int = 0
    pos_: str = ""
    lemma_: str = ""
    morph: Morf = field(default_factory=Morf)


def trets(analisi: str) -> tuple[str, str, Morf]:
    """`(pos, lema, morfologia)` d'una lectura d'Apertium. Si la lectura
    porta diverses parts unides amb "+" ("a<pr>+el<det>..." per a "al",
    "fer<vblex><inf>+ho<prn>..."), compta la primera, com feia spaCy amb el
    primer token de la paraula. El lema va en minúscula. El possessiu
    darrere d'article ("la seva": `<adj><pos>`) és determinant, com en UD.

    >>> trets("persona<n><f><pl>")
    ('NOUN', 'persona', {'Gender': ['Fem'], 'Number': ['Plur']})
    >>> trets("oferir<vblex><prs><p3><sg>")
    ('VERB', 'oferir', {'Mood': ['Sub'], 'Number': ['Sing'], 'VerbForm': ['Fin']})
    >>> trets("Rebre<vblex><pp><f><pl>")[:2], trets("Rebre<vblex><pp><f><pl>")[2]["VerbForm"]
    (('VERB', 'rebre'), ['Part'])
    >>> trets("seu<adj><pos><f><sg>")[:2], trets("seu<adj><pos><f><sg>")[2]["PronType"]
    (('DET', 'seu'), ['Prs'])
    >>> trets("a<pr>+el<det><def><m><sg>")
    ('ADP', 'a', {})
    >>> trets("un<det><ind><f><sg>")
    ('DET', 'un', {'Gender': ['Fem'], 'Number': ['Sing'], 'PronType': ['Ind']})
    >>> trets("ell<prn><tn><p3><m><sg>")[2]["PronType"], trets("tot<prn><tn><m><sg>")[2]["PronType"]
    (['Prs'], ['Ind'])
    >>> trets("hi<prn><pro><adv>")[2]["PronType"]
    ['Prs']
    >>> trets("*xorroll")
    ('', 'xorroll', {})
    """
    if analisi.startswith("*"):
        return "", analisi[1:].lower(), Morf()
    primera = analisi.split("+")[0]
    lema = primera.split("<", 1)[0].lower()
    etiquetes = re.findall(r"<([^>]+)>", primera)
    if not etiquetes:
        return "", lema, Morf()
    categoria = etiquetes[0]
    if categoria == "adj" and "pos" in etiquetes:
        categoria = "det"
    pos = _POS.get(categoria, "")
    morf = Morf()
    for e in etiquetes[1:]:
        if e in _MOOD:
            morf["Mood"] = [_MOOD[e]]
        if e in _VERB_FORM:
            morf["VerbForm"] = [_VERB_FORM[e]]
        if e in _GENDER:
            morf["Gender"] = [_GENDER[e]]
        if e in _NUMBER:
            morf["Number"] = [_NUMBER[e]]
    if pos in ("VERB", "AUX") and "VerbForm" not in morf:
        morf["VerbForm"] = ["Fin"]
    if categoria in ("det", "predet"):
        tipus = next((_TIPUS_DET[e] for e in etiquetes[1:] if e in _TIPUS_DET), "")
        if categoria == "predet":
            tipus = "Tot"
        if tipus:
            morf["PronType"] = [tipus]
    elif categoria == "prn":
        if "itg" in etiquetes:
            morf["PronType"] = ["Int"]
        else:
            # personal: amb persona, reflexiu o clític ("hi<prn><pro><adv>")
            personal = _PERSONA & set(etiquetes) or {"ref", "pro", "enc"} & set(etiquetes)
            morf["PronType"] = ["Prs" if personal else "Ind"]
    elif categoria == "rel":
        morf["PronType"] = ["Rel"]
    return pos, lema, morf


def _desescapa(text: str) -> str:
    r"""
    >>> _desescapa(r"a\/b\\c")
    'a/b\\c'
    """
    return re.sub(r"\\(.)", r"\1", text)


_UNITAT_RE = re.compile(r"\^((?:\\.|[^\\/$])*)/((?:\\.|[^\\$])*)\$")


def unitats(eixida: str) -> list[tuple[str, str]]:
    r"""`(forma superficial, lectura)` de cada unitat del flux d'Apertium.

    >>> unitats(r"^Hi/hi<prn><pro><adv>$[] ^a\/b/*a\/b$")
    [('Hi', 'hi<prn><pro><adv>'), ('a/b', '*a/b')]
    """
    return [(_desescapa(m.group(1)), _desescapa(m.group(2))) for m in _UNITAT_RE.finditer(eixida)]


def paraules(text: str, eixida: str) -> list[Paraula]:
    """Les unitats d'`eixida` (l'anàlisi de `text`) com a `Paraula`, amb la
    posició en `text`.

    >>> ps = paraules("Vull que vinguis.", "^Vull/Voler<vbmod><pri><p1><sg>$[] ^que/que<cnjsub>$[] "
    ...                                    "^vinguis/venir<vblex><prs><p2><sg>$^./.<sent>$")
    >>> [(p.text, p.idx, p.pos_) for p in ps]
    [('Vull', 0, 'AUX'), ('que', 5, 'SCONJ'), ('vinguis', 9, 'VERB'), ('.', 16, 'PUNCT')]
    """
    resultat: list[Paraula] = []
    cursor = 0
    for superficie, lectura in unitats(eixida):
        inici = text.find(superficie, cursor)
        if inici < 0:  # no hauria de passar; millor perdre una unitat que desalinear
            continue
        cursor = inici + len(superficie)
        resultat.append(Paraula(superficie, inici, len(resultat), *trets(lectura)))
    return resultat


def participis_adjectius(paraules_: list[Paraula]) -> None:
    """Apertium dona sempre verb als participis (`<vblex><pp>`); les regles
    seguixen la convenció d'spaCy (UD): verb només en temps compost
    ("han establert"), i adjectiu amb `VerbForm=Part` en la resta ("les
    condicions establertes", "estava tancada"). Ací es passa a eixa
    convenció: un participi que no va darrere d'"haver" (saltant adverbis i
    pronoms) és adjectiu.

    >>> ps = paraules("Han establert les condicions establertes.",
    ...     "^Han/haver<vbhaver><pri><p3><pl>$ ^establert/establir<vblex><pp><m><sg>$ "
    ...     "^les/el<det><def><f><pl>$ ^condicions/condició<n><f><pl>$ "
    ...     "^establertes/establir<vblex><pp><f><pl>$")
    >>> participis_adjectius(ps)
    >>> [(p.text, p.pos_, p.morph.get("VerbForm")) for p in ps if p.text.startswith("establ")]
    [('establert', 'VERB', ['Part']), ('establertes', 'ADJ', ['Part'])]
    """
    for k, p in enumerate(paraules_):
        if p.pos_ != "VERB" or p.morph.get("VerbForm") != ["Part"]:
            continue
        anterior = next((q for q in reversed(paraules_[:k]) if q.pos_ not in ("ADV", "PRON")), None)
        if anterior is None or anterior.lemma_ != "haver":
            p.pos_ = "ADJ"


# Còpia de les dades dins del paquet (`scripts/sync_data.py` la fa des
# d'`apertium/apertium-cat/`; 02/12/2026).
DIR_PAQUET = Path(__file__).resolve().parent.parent / "data" / "apertium"


def _troba_dir() -> Path:
    """La carpeta d'`AVLIZADOR_APERTIUM_DIR` o, si no n'hi ha, la del paquet.

    >>> _troba_dir() == DIR_PAQUET or "AVLIZADOR_APERTIUM_DIR" in os.environ
    True
    """
    if os.environ.get("AVLIZADOR_APERTIUM_DIR"):
        return Path(os.environ["AVLIZADOR_APERTIUM_DIR"])
    return DIR_PAQUET


class _Cadena:
    """Processos d'Apertium encadenats i oberts en mode `-z`, un text cada
    vegada (amb `_lock`: la web pot cridar des de diversos fils)."""

    def __init__(self, ordres: list[list[str]]) -> None:
        self._lock = threading.Lock()
        self._processos = []
        entrada = subprocess.PIPE
        for ordre in ordres:
            proces = subprocess.Popen(ordre, stdin=entrada, stdout=subprocess.PIPE)
            if self._processos:
                self._processos[-1].stdout.close()  # ja és l'entrada del següent
            self._processos.append(proces)
            entrada = proces.stdout

    def analitza(self, text: str) -> str:
        """Eixida d'Apertium per a `text` (flux amb `^forma/lectura$`).

        Sense multiparaules: un superblanc ("[]") davant de cada espai
        impedix que `lt-proc` ajunte paraules ("de cop" adverbi, "posar en
        marxa", "la seva"). Les regles treballen paraula a paraula ("cop" ha
        de ser nom per a fer "colp"), i així el desambiguador etiqueta cada
        paraula en context (mesurat 30/11/2026 sobre 4.416 frases dels
        benchmarks: paraules sense etiqueta del 2,0 % al 0,5 %, en lloc de
        partir les multiparaules i buscar cada paraula al diccionari)."""
        # El "\n" abans del "\0" fa falta: sense ell, `lt-proc -z` perd de
        # vegades l'última unitat ("Parla d'aquesta" -> sense "aquesta").
        escapat = _RESERVATS_RE.sub(r"\\\1", text.replace("\0", " "))
        dades = re.sub(r"(\s+)", r"[]\1", escapat).encode("utf-8") + b"\n\0"
        with self._lock:
            # L'escriptura va en un fil: un text llarg ompliria les
            # canonades abans que llegírem l'eixida, i es bloquejaria tot.
            escriptor = threading.Thread(target=self._escriu, args=(dades,))
            escriptor.start()
            eixida = bytearray()
            while not eixida.endswith(b"\0"):
                tros = os.read(self._processos[-1].stdout.fileno(), 65536)
                if not tros:
                    raise RuntimeError("Apertium s'ha tancat")
                eixida += tros
            escriptor.join()
        return eixida[:-1].decode("utf-8")

    def _escriu(self, dades: bytes) -> None:
        try:
            self._processos[0].stdin.write(dades)
            self._processos[0].stdin.flush()
        except BrokenPipeError:  # el procés ja s'ha tancat: `analitza` ho veu en llegir
            pass

    def tanca(self) -> None:
        for proces in self._processos:
            proces.kill()
            proces.wait()


# (analitzador + CG, diccionari): el primer analitza i passa la gramàtica de
# restriccions a les frases; el segon (només l'analitzador) dona totes les
# lectures d'una paraula soltada. `apertium-tagger` no hi és: vore `analitza`.
_CADENES: tuple[_Cadena, _Cadena] | None = None
_PROB = ""
_CARREGAT = False


def _cadenes() -> tuple[_Cadena, _Cadena] | None:
    global _CADENES, _CARREGAT, _PROB
    if _CARREGAT:
        return _CADENES
    _CARREGAT = True
    dir_ = _troba_dir()
    if (not all((dir_ / f).exists() for f in FITXERS)
            or not all(shutil.which(e) for e in EINES)):
        return None
    automorf, rlx, prob = (str(dir_ / f) for f in FITXERS)
    cadenes = []
    try:
        cadenes.append(_Cadena([["lt-proc", "-z", "-w", automorf], ["cg-proc", "-z", "-w", rlx]]))
        cadenes.append(_Cadena([["lt-proc", "-z", "-w", automorf]]))
        _prova(cadenes[0], cadenes[1], prob)
    except (OSError, RuntimeError, subprocess.SubprocessError):
        for cadena in cadenes:
            cadena.tanca()
        return None
    _CADENES, _PROB = (cadenes[0], cadenes[1]), prob
    return _CADENES


def _prova(cadena: _Cadena, diccionari: _Cadena, prob: str) -> None:
    """Analitza una paraula coneguda amb les dos cadenes i el desambiguador
    (02/12/2026). Els fitxers compilats van en el repositori i en el paquet: unes eines
    d'una altra versió poden no llegir-los. `cg-proc` i `apertium-tagger`
    ixen amb error, però `lt-proc` no: dona la paraula com a desconeguda
    ("^casa/*casa$"). Si alguna cosa falla, `RuntimeError` (o l'error del
    procés), i `pos_tagger` usa spaCy."""
    eixida = cadena.analitza("casa")
    if "^casa/casa<n>" not in diccionari.analitza("casa") or "casa<n>" not in eixida:
        raise RuntimeError("Apertium no reconeix els fitxers compilats d'apertium-cat")
    subprocess.run(["apertium-tagger", "-g", "-p", prob], input=eixida, capture_output=True,
                   text=True, encoding="utf-8", check=True, timeout=30)


def disponible() -> bool:
    """Si hi ha les dades d'`apertium-cat` i les eines d'Apertium, i les
    eines llegixen les dades (`_prova`)."""
    return _cadenes() is not None


def analitza(text: str) -> list[Paraula] | None:
    """Les paraules de `text` analitzades i desambiguades per Apertium, o
    `None` si Apertium no hi és.

    >>> [(p.text, p.pos_, p.lemma_) for p in analitza("Hi havia moltes persones.")[2:4]]
    [('moltes', 'DET', 'molt'), ('persones', 'NOUN', 'persona')]
    >>> [(p.text, p.idx) for p in analitza("a/b [c]") if p.text.isalpha()]
    [('a', 0), ('b', 2), ('c', 5)]

    La mateixa frase s'etiqueta igual siga quin siga el text d'abans:

    >>> primera = [p.pos_ for p in analitza("Aquesta deu no s'asseca mai.")]
    >>> _ = analitza("Hola.")
    >>> [p.pos_ for p in analitza("Aquesta deu no s'asseca mai.")] == primera
    True
    >>> [p.text for p in analitza("Parla d’aquesta")]
    ['Parla', 'd’', 'aquesta']
    >>> [(p.text, p.pos_) for p in analitza("La porta es va tancar de cop.")][-3:-1]
    [('de', 'ADP'), ('cop', 'NOUN')]
    """
    cadenes = _cadenes()
    if cadenes is None:
        return None
    # `apertium-tagger` (HMM) es llança per a cada text, no obert en mode
    # `-z`: obert, guarda estat d'un text a l'altre i la mateixa frase
    # s'etiquetava diferent segons què s'havia analitzat abans ("Aquesta deu"
    # -> NUM la primera vegada, NOUN després; 01/12/2026). Arrancar-lo costa
    # ~8 ms; `lt-proc` i `cg-proc` no guarden estat i es queden oberts.
    eixida = subprocess.run(["apertium-tagger", "-g", "-p", _PROB], input=cadenes[0].analitza(text),
                            capture_output=True, text=True, encoding="utf-8", check=True).stdout
    resultat = paraules(text, eixida)
    participis_adjectius(resultat)
    return resultat


@lru_cache(maxsize=4096)
def lectures(paraula: str) -> tuple[str, ...]:
    """Totes les lectures del diccionari per a una paraula soltada (sense
    desambiguar), o `()` si Apertium no hi és o no la coneix.

    >>> lectures("gasto")
    ('gasto<n><m><sg>', 'gastar<vblex><pri><p1><sg>')
    >>> lectures("xorroll"), lectures("dos gats")
    ((), ())
    """
    cadenes = _cadenes()
    if cadenes is None or not paraula.strip():
        return ()
    unitat = _UNITAT_RE.findall(cadenes[1].analitza(paraula))
    if len(unitat) != 1 or unitat[0][1].startswith("*"):
        return ()
    return tuple(_desescapa(l) for l in re.split(r"(?<!\\)/", unitat[0][1]))
