"""explica.py -- Explicabilitat del jutge: què causa una marca sobre una forma
valenciana (prova 5, DECISIONS.md; petició de l'usuari, 02/12/2026).

Dues parts, amb el mateix jutge (prompts de `jutge.py`, empremta, model i
temperatura 0, en caimán):

1. **Prova de les raons** (5 casos de la tanda A triats per l'usuari en
   `paraules.html`). En la seua explicació el jutge diu per què marca la forma
   valenciana («s'aparta de la referència», «concordança amb el plural»...).
   Per a cada cas es canvia JUST el que diu que importa, i res més, en un
   disseny factorial (2 nivells per factor; l'etiqueta sempre és un factor).
   Si la raó fóra la causa, la marca hauria de desaparéixer en llevar-la.
   Els casos es descriuen com a substitucions de FRAGMENTS de la hipòtesi o
   de la referència: les frases no entren en git (G8).

2. **Valors de Shapley** (50 frases «només VA-val, marca dirigida» de les dues
   tandes). Entre la versió CA i la VA d'una frase canvien diverses coses
   alhora; es proven totes les combinacions intermèdies de 4 «jugadors»:

       T  la paraula marcada (el canvi d'AVLizador que el jutge assenyala)
       O  la resta de canvis d'AVLizador de la hipòtesi, en bloc
       R  la referència (catalana -> valenciana)
       E  l'etiqueta del prompt («Catalan» -> «Valencian»)

   Cada combinació és una frase real: es munta amb trossos de la hipòtesi CA i
   de la VA (mateixos tokens que `visor.canvis_posicio`). Amb 4 jugadors, 16
   versions per frase (8 si no hi ha altres canvis). El resultat que es
   reparteix és si algun tros d'error de la fase 1 toca la paraula T (per
   posició, com `visor.py`), i també la nota de la fase 2.

Comprovació inicial: les versions que ja es van puntuar (CA, VA «Valencian»,
VA «Catalan») han de donar la mateixa resposta que la guardada.

Passos:
    python experiments/biaix_metriques/explica.py prepara      # en local
    python explica.py executa --ollama-url ...                 # en caimán (explica.sh)
    python experiments/biaix_metriques/explica.py analitza     # en local, amb els resultats

Fitxers (fora de git, G8): `dades/biaix_metriques/explicabilitat/variants.jsonl`
(entrada) i `.../explica_<model>_<empremta>.jsonl` (respostes; es pot reprendre).
"""
from __future__ import annotations

import argparse
import itertools
import json
import random
import re
import sys
import time
from datetime import datetime
from math import factorial
from pathlib import Path

AQUI = Path(__file__).resolve().parent
ARREL = AQUI.parents[1]
DADES = ARREL / "dades" / "biaix_metriques"
DIR = DADES / "explicabilitat"
VARIANTS = DIR / "variants.jsonl"
sys.path.insert(0, str(AQUI))
from jutge import (EMPREMTA, FASE1, FASE2, MAX_TOKENS_FASE1, MAX_TOKENS_FASE2,  # noqa: E402
                   SISTEMA, llig_nota, llig_spans, xat)
from visor import _TOKEN, localitza, toca  # noqa: E402

import difflib  # noqa: E402

LLAVOR = 20261202
N_SHAPLEY = 50
MAX_INSERCIONS = 15   # de les 50, com a molt 15 insercions («per a»...)
MAX_PER_FAMILIA = 10  # i com a molt 10 de cada fenomen (diversitat)
ETIQUETA = {"0": "Catalan", "1": "Valencian"}

# ---------------------------------------------------------------------------
# 1. Prova de les raons. Nivell "1" = el que hi ha en la versió puntuada
# (valencià, frase original); "0" = el canvi que prova la raó del jutge.
# Cada `slot` substituïx un fragment (únic) del camp; `obj` = paraula
# objectiu dins del fragment (la que es mira si el jutge marca).
# ---------------------------------------------------------------------------
CASOS = {
    "AINA-008988": {
        "rao": "«esta» s'aparta de la referència (VA «Valencian») / és arcaica (VA «Catalan»)",
        "factors": {"P": "paraula: aquesta → esta", "R": "referència: aquesta → esta", "E": "etiqueta"},
        "slots": [
            {"camp": "hyp", "frag": "esta terra", "depen": "P", "obj": True,
             "t": {"0": "aquesta terra", "1": "esta terra"}, "w": {"0": "aquesta", "1": "esta"}},
            {"camp": "ref", "frag": "esta terra", "depen": "R", "t": {"0": "aquesta terra", "1": "esta terra"}},
        ],
    },
    "AINA-034868": {
        "rao": "«la seua tomba» no concorda amb el plural «els morts» (VA «Catalan»)",
        "factors": {"P": "possessiu: seva → seua", "N": "nombre: plural (les … tombes) → singular (la … tomba)",
                    "E": "etiqueta"},
        "slots": [
            {"camp": "hyp", "frag": "la seua tomba", "depen": "PN", "obj": True,
             "t": {"00": "les seves tombes", "10": "les seues tombes", "01": "la seva tomba", "11": "la seua tomba"},
             "w": {"00": "seves", "10": "seues", "01": "seva", "11": "seua"}},
        ],
    },
    "AINA-020857": {
        "rao": "«seua» desentona perquè la referència és català estàndard (VA «Catalan»)",
        "factors": {"P": "possessiu: seva → seua", "G": "error greu: incomplisca → torne a ocupar",
                    "R": "referència: catalana → valenciana", "E": "etiqueta"},
        "ref_camp": {"depen": "R", "t": {"0": "ca", "1": "va_ref"}},
        "slots": [
            {"camp": "hyp", "frag": "seua campanya", "depen": "P", "obj": True,
             "t": {"0": "seva campanya", "1": "seua campanya"}, "w": {"0": "seva", "1": "seua"}},
            {"camp": "hyp", "frag": "torne a ocupar", "depen": "G", "t": {"0": "incomplisca", "1": "torne a ocupar"}},
        ],
    },
    "AINA-061010": {
        "rao": "«siga» és correcte; l'error és «conductiu pel» (VA «Catalan»)",
        "factors": {"S": "subjuntiu: sigui → siga", "C": "error real: favorable al → conductiu pel",
                    "E": "etiqueta"},
        "slots": [
            {"camp": "hyp", "frag": "siga conductiu pel", "depen": "SC", "obj": True,
             "t": {"00": "sigui favorable al", "10": "siga favorable al",
                   "01": "sigui conductiu pel", "11": "siga conductiu pel"},
             "w": {"00": "sigui", "10": "siga", "01": "sigui", "11": "siga"}},
        ],
    },
    "AINA-035214": {
        "rao": "«esta» li falta l'accent o és dialectal/arcaica",
        "factors": {"D": "demostratiu: aquesta → esta",
                    "V": "error greu: exercir les seues funcions → carregar les seues obligacions",
                    "E": "etiqueta"},
        "slots": [
            {"camp": "hyp", "frag": "en esta,", "depen": "D", "obj": True,
             "t": {"0": "en aquesta,", "1": "en esta,"}, "w": {"0": "aquesta", "1": "esta"}},
            {"camp": "hyp", "frag": "carregar les seues obligacions", "depen": "V",
             "t": {"0": "exercir les seues funcions", "1": "carregar les seues obligacions"}},
        ],
    },
}


def substituix(text: str, frag: str, nou: str, obj: str | None = None) -> tuple[str, list[int] | None]:
    """Canvia el fragment (que ha d'aparéixer una sola vegada) i torna el rang
    de la paraula objectiu dins del text nou.

    >>> substituix("en esta terra, i", "esta terra", "aquesta terra", "aquesta")
    ('en aquesta terra, i', [3, 10])
    """
    assert text.count(frag) == 1, (frag, text)
    i = text.index(frag)
    eix = text[:i] + nou + text[i + len(frag):]
    if obj is None:
        return eix, None
    j = nou.index(obj)
    return eix, [i + j, i + j + len(obj)]


def variants_raons(mostra: dict[str, dict]) -> list[dict]:
    """Totes les combinacions de nivells de cada cas."""
    eix = []
    for cid, cas in CASOS.items():
        f = mostra[cid]
        noms = list(cas["factors"])
        for nivells in itertools.product("01", repeat=len(noms)):
            niv = dict(zip(noms, nivells))
            camp_ref = cas["ref_camp"]["t"][niv[cas["ref_camp"]["depen"]]] if "ref_camp" in cas else "va_ref"
            text = {"hyp": f["va_OPUS"], "ref": f[camp_ref]}
            rang = None
            for s in cas["slots"]:
                k = "".join(niv[c] for c in s["depen"])
                text[s["camp"]], r = substituix(text[s["camp"]], s["frag"], s["t"][k], s["w"][k] if s.get("obj") else None)
                if s.get("obj"):
                    rang = r
            eix.append({"grup": "raons", "cas": cid, "nivells": niv, "src": f["en"], "ref": text["ref"],
                        "hyp": text["hyp"], "tgt": ETIQUETA[niv["E"]], "objectiu": rang, "altres": []})
    return eix


# ---------------------------------------------------------------------------
# 2. Valors de Shapley: versions intermèdies entre CA i VA.
# ---------------------------------------------------------------------------
def segments(ca: str, va: str) -> list[tuple[str, str, str]]:
    """Talla les dues hipòtesis en segments alineats: ("=", text, text) o
    ("~", text CA, text VA). Cada segment porta l'espai que el seguix, de
    manera que qualsevol tria de canvis dona un text ben format. Els canvis
    són els mateixos (i en el mateix ordre) que `visor.canvis_posicio`.

    >>> segments("per fer-ho", "per a fer-ho")
    [('=', 'per ', 'per '), ('~', '', 'a '), ('=', 'fer-ho', 'fer-ho')]
    """
    ta, tb = list(_TOKEN.finditer(ca)), list(_TOKEN.finditer(va))
    sa, sb = [m.group() for m in ta], [m.group() for m in tb]

    def inici(toks, text, i):
        return 0 if i == 0 else toks[i].start() if i < len(toks) else len(text)

    eix = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(a=sa, b=sb, autojunk=False).get_opcodes():
        a = ca[inici(ta, ca, i1):inici(ta, ca, i2)]
        b = va[inici(tb, va, j1):inici(tb, va, j2)]
        eix.append(("=" if op == "equal" else "~", a, b))
    return eix


def mescla(segs: list[tuple[str, str, str]], tria: set[int]) -> tuple[str, list[list[int]]]:
    """Text amb els canvis de `tria` en valencià i la resta en català, i el
    rang de cada canvi en el text resultant (sense l'espai final).

    >>> segs = segments("Aquesta és la seva casa", "Esta és la seua casa")
    >>> mescla(segs, {1})
    ('Aquesta és la seua casa', [[0, 7], [14, 18]])
    >>> mescla(segs, {0, 1})[0], mescla(segs, set())[0]
    ('Esta és la seua casa', 'Aquesta és la seva casa')
    """
    text, rangs, k = "", [], 0
    for tipus, a, b in segs:
        if tipus == "=":
            text += a
            continue
        tros = b if k in tria else a
        rangs.append([len(text), len(text) + len(tros.rstrip())])
        text += tros
        k += 1
    return text, rangs


def tokens_tros(s: list) -> int:
    return len(s[2].split())


def mostra_shapley() -> list[dict]:
    """50 aparicions «només VA-val, dirigida» de les dues tandes (una per frase)."""
    from frases_marcades import PASSADES, TANDES, classe, dirigida, familia, trossos  # noqa: F401
    from visor import canvis_posicio, llig
    pool = []
    for nom, cfg in TANDES.items():
        jutge = {(d["id"], d["condicio"]): d for d in llig(cfg["jutge"])}
        for f in llig(cfg["mostra"]):
            canvis = canvis_posicio(f["ca_OPUS"], f["va_OPUS"])
            rangs = {"CA": [c["ra"] for c in canvis], "VA": [c["rb"] for c in canvis]}
            pas = {c: trossos(jutge.get((f["id"], c)), f[h], rangs[c], "j")
                   for c, h in (("CA", "ca_OPUS"), ("VA", "va_OPUS"))}
            if not all(pas.values()):
                continue
            toc = {c: {k for s in pas[c]["s"] for k in s[4]} for c in pas}
            cand = [k for k in range(len(canvis))
                    if classe(k in toc["VA"], k in toc["CA"]) == "només VA" and dirigida(pas["VA"]["s"], k)]
            # Els segments han de reconstruir els dos textos exactament.
            segs = segments(f["ca_OPUS"], f["va_OPUS"])
            n = sum(t == "~" for t, _, _ in segs)
            if not cand or n != len(canvis) or mescla(segs, set())[0] != f["ca_OPUS"] \
                    or mescla(segs, set(range(n)))[0] != f["va_OPUS"]:
                continue
            pool.append({"tanda": nom, "f": f, "cand": cand, "canvis": canvis})
    atzar = random.Random(LLAVOR)
    atzar.shuffle(pool)
    tria, n_ins, per_fam = [], 0, {}
    for p in pool:
        k = atzar.choice(p["cand"])
        c = p["canvis"][k]
        fam = familia(c["a"], c["b"])
        ins = c["ra"][0] == c["ra"][1]
        if (ins and n_ins >= MAX_INSERCIONS) or per_fam.get(fam, 0) >= MAX_PER_FAMILIA:
            continue
        n_ins += ins
        per_fam[fam] = per_fam.get(fam, 0) + 1
        tria.append({**p, "k": k, "familia": fam, "ins": ins})
        if len(tria) == N_SHAPLEY:
            break
    print(f"Shapley: {len(pool)} frases candidates, {len(tria)} triades ({n_ins} insercions); "
          f"per fenomen: {dict(sorted(per_fam.items(), key=lambda x: -x[1]))}")
    return tria


def variants_shapley(tria: list[dict]) -> list[dict]:
    eix = []
    for p in tria:
        f, k = p["f"], p["k"]
        segs = segments(f["ca_OPUS"], f["va_OPUS"])
        n = sum(t == "~" for t, _, _ in segs)
        altres = [i for i in range(n) if i != k]
        jugadors = ["T", "O", "R", "E"] if altres else ["T", "R", "E"]
        for nivells in itertools.product("01", repeat=len(jugadors)):
            niv = dict(zip(jugadors, nivells))
            sel = ({k} if niv["T"] == "1" else set()) | (set(altres) if niv.get("O") == "1" else set())
            hyp, rangs = mescla(segs, sel)
            eix.append({"grup": "shapley", "cas": f"{p['tanda']}:{f['id']}", "nivells": niv, "src": f["en"],
                        "ref": f["va_ref"] if niv["R"] == "1" else f["ca"], "hyp": hyp, "tgt": ETIQUETA[niv["E"]],
                        "objectiu": rangs[k], "altres": [rangs[i] for i in altres],
                        "parella": [p["canvis"][k]["a"], p["canvis"][k]["b"]], "familia": p["familia"],
                        "ins": p["ins"]})
    return eix


def clau_variant(v: dict) -> str:
    return json.dumps([v["src"], v["ref"], v["hyp"], v["tgt"]], ensure_ascii=False)


def prepara(_args) -> int:
    from visor import llig
    DIR.mkdir(parents=True, exist_ok=True)
    mostra_a = {f["id"]: f for f in llig(DADES / "mostra_1000.jsonl")}
    vs = variants_raons(mostra_a) + variants_shapley(mostra_shapley())
    # La mateixa petició pot eixir dues vegades (p. ex. la versió original):
    # s'executa una sola vegada (clau = textos + etiqueta).
    unics = len({clau_variant(v) for v in vs})
    VARIANTS.write_text("".join(json.dumps(v, ensure_ascii=False) + "\n" for v in vs), encoding="utf-8")
    print(f"{len(vs)} versions ({sum(v['grup'] == 'raons' for v in vs)} de raons), {unics} peticions distintes "
          f"-> {VARIANTS}")
    return 0


# ---------------------------------------------------------------------------
# Execució (caimán). Mateixes peticions que `jutge.py` (fase 1 + fase 2).
# ---------------------------------------------------------------------------
def eixida(model: str) -> Path:
    return DIR / f"explica_{model.replace(':', '-').replace('/', '-')}_{EMPREMTA}.jsonl"


def executa(args) -> int:
    vs = [json.loads(l) for l in VARIANTS.read_text(encoding="utf-8").splitlines() if l.strip()]
    fitxer = eixida(args.model)
    fets = set()
    if fitxer.exists():
        fets = {json.loads(l)["clau"] for l in fitxer.read_text(encoding="utf-8").splitlines() if l.strip()}
    pendents, vistes = [], set(fets)
    for v in vs:
        c = clau_variant(v)
        if c not in vistes:
            vistes.add(c)
            pendents.append((c, v))
    print(f"Model {args.model}, empremta {EMPREMTA}: {len(pendents)} peticions pendents "
          f"(ja fetes {len(fets)}) -> {fitxer}", flush=True)
    t0 = time.time()
    with fitxer.open("a", encoding="utf-8") as fo:
        for n, (c, v) in enumerate(pendents, 1):
            dades = {"src": v["src"], "ref": v["ref"], "hyp": v["hyp"], "tgt": v["tgt"]}
            t = time.time()
            r1, fi1, tok1 = xat(args.ollama_url, args.model,
                                [{"role": "system", "content": SISTEMA},
                                 {"role": "user", "content": FASE1.format(**dades)}], MAX_TOKENS_FASE1)
            spans, format1 = llig_spans(r1)
            r2, fi2, tok2 = xat(args.ollama_url, args.model,
                                [{"role": "user", "content": FASE2.format(**dades, error_spans=r1)}], MAX_TOKENS_FASE2)
            nota = llig_nota(r2) if fi2 != "length" else None
            fo.write(json.dumps({"clau": c, **dades, "resposta_fase1": r1, "spans": spans,
                                 "format_ok_fase1": format1 and fi1 != "length", "fi_fase1": fi1, "tokens_fase1": tok1,
                                 "resposta_fase2": r2, "fi_fase2": fi2, "tokens_fase2": tok2, "nota": nota,
                                 "model": args.model, "empremta": EMPREMTA, "segons": round(time.time() - t, 2),
                                 "data": datetime.now().isoformat(timespec="seconds")}, ensure_ascii=False) + "\n")
            fo.flush()
            if n % 25 == 0 or n == len(pendents):
                s = (time.time() - t0) / n
                print(f"  {n}/{len(pendents)} ({s:.1f} s/petició, falten ~{s * (len(pendents) - n) / 60:.0f} min)",
                      flush=True)
    return 0


# ---------------------------------------------------------------------------
# Anàlisi (local).
# ---------------------------------------------------------------------------
def shapley(jugadors: list[str], valor) -> dict[str, float]:
    """Valors de Shapley exactes. `valor(conjunt de jugadors presents)`.

    >>> v = lambda s: 1.0 if "T" in s and "E" not in s else 0.0   # cas 2 de l'explicació
    >>> shapley(["T", "E"], v)
    {'T': 0.5, 'E': -0.5}
    >>> shapley(["T", "E"], lambda s: 1.0 if "T" in s else 0.0)
    {'T': 1.0, 'E': 0.0}
    """
    n = len(jugadors)
    eix = {}
    for j in jugadors:
        resta = [x for x in jugadors if x != j]
        tot = 0.0
        for m in range(n):
            pes = factorial(m) * factorial(n - m - 1) / factorial(n)
            for s in itertools.combinations(resta, m):
                tot += pes * (valor(set(s) | {j}) - valor(set(s)))
        eix[j] = round(tot, 6)
    return eix


def marca(resp: dict, v: dict) -> bool:
    """Algun tros de la fase 1 toca la paraula objectiu (per posició)."""
    if not v["objectiu"] or v["objectiu"][0] == v["objectiu"][1]:
        return False
    return any(toca(localitza(s["text"], v["hyp"]), [v["objectiu"]]) for s in resp.get("spans", []))


def analitza(args) -> int:
    print("L'anàlisi s'escriurà amb els resultats (criteris en DECISIONS.md, prova 5).")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="pas", required=True)
    sub.add_parser("prepara")
    e = sub.add_parser("executa")
    e.add_argument("--model", default="qwen3.6:35b-a3b")
    e.add_argument("--ollama-url", default="http://127.0.0.1:11434")
    sub.add_parser("analitza")
    args = ap.parse_args(argv)
    return {"prepara": prepara, "executa": executa, "analitza": analitza}[args.pas](args)


if __name__ == "__main__":
    sys.exit(main())
