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
        "factors": {"P": "paraula de la traducció: aquesta → esta",
                    "R": "el mateix tros en la referència: aquesta terra → esta terra", "E": "etiqueta"},
        "slots": [
            {"camp": "hyp", "frag": "esta terra", "depen": "P", "obj": True,
             "t": {"0": "aquesta terra", "1": "esta terra"}, "w": {"0": "aquesta", "1": "esta"}},
            {"camp": "ref", "frag": "esta terra", "depen": "R", "t": {"0": "aquesta terra", "1": "esta terra"}},
        ],
    },
    "AINA-034868": {
        "rao": "«la seua tomba» no concorda amb el plural «els morts» (VA «Catalan»)",
        "factors": {"P": "possessiu de la traducció: seva → seua", "N": "nombre: plural (les … tombes) → singular (la … tomba)",
                    "E": "etiqueta"},
        "slots": [
            {"camp": "hyp", "frag": "la seua tomba", "depen": "PN", "obj": True,
             "t": {"00": "les seves tombes", "10": "les seues tombes", "01": "la seva tomba", "11": "la seua tomba"},
             "w": {"00": "seves", "10": "seues", "01": "seva", "11": "seua"}},
        ],
    },
    "AINA-020857": {
        "rao": "«seua» desentona perquè la referència és català estàndard (VA «Catalan»)",
        "factors": {"P": "possessiu de la traducció: seva → seua", "G": "error greu: incomplisca → torne a ocupar",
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
        "factors": {"S": "subjuntiu de la traducció: sigui → siga", "C": "error real: favorable al → conductiu pel",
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
        "factors": {"D": "demostratiu de la traducció: aquesta → esta",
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
            obj = None
            for s in cas["slots"]:
                k = "".join(niv[c] for c in s["depen"])
                text[s["camp"]], _ = substituix(text[s["camp"]], s["frag"], s["t"][k])
                if s.get("obj"):
                    obj = (s["camp"], s["t"][k], s["w"][k])
            # El rang es calcula al final: un altre fragment substituït abans de
            # la paraula objectiu (p. ex. «torne a ocupar» en AINA-020857) el mou.
            camp, tros, paraula = obj
            assert text[camp].count(tros) == 1, (cid, tros)
            i = text[camp].index(tros) + tros.index(paraula)
            rang = [i, i + len(paraula)]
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


RES = DADES / "resultats"
ORIGINALS = {  # fitxers de les passades ja fetes (proves 1, 3 i 4)
    "A": RES / "jutge_qwen3.6-35b-a3b_7376c969_t4096.jsonl",
    "B": RES / "jutge_qwen3.6-35b-a3b_7376c969_t4096_mostra_1000_b.jsonl",
    "A-cat": RES / "jutge_qwen3.6-35b-a3b_7376c969_t4096_etiqueta-Catalan.jsonl",
    "B-cat": RES / "jutge_qwen3.6-35b-a3b_7376c969_t4096_mostra_1000_b_etiqueta-Catalan.jsonl",
}
LLAVOR_BOOT = 20261203
N_BOOT = 10000


def ic_boot(valors: list[float], atzar: random.Random) -> tuple[float, float, float]:
    """Mitjana i IC 95 % bootstrap (percentils) remostrejant les frases.

    >>> ic_boot([1.0, 1.0, 1.0], random.Random(0))
    (1.0, 1.0, 1.0)
    """
    n = len(valors)
    mitjanes = sorted(sum(atzar.choice(valors) for _ in range(n)) / n for _ in range(N_BOOT))
    return sum(valors) / n, mitjanes[int(0.025 * N_BOOT)], mitjanes[int(0.975 * N_BOOT) - 1]


def _fmt(x: float | None, d: int = 2) -> str:
    return "—" if x is None else f"{x:.{d}f}".replace(".", ",")


def nivells_factor(k: str, desc: str) -> str:
    """Descripció d'un factor amb els nivells 0 i 1 explícits.

    >>> nivells_factor("P", "paraula de la traducció: aquesta → esta")
    '**P** (paraula de la traducció): 0 = aquesta, 1 = esta'
    >>> nivells_factor("E", "etiqueta")
    '**E** (etiqueta del prompt): 0 = «Catalan», 1 = «Valencian»'
    """
    if desc == "etiqueta":
        return f"**{k}** (etiqueta del prompt): 0 = «Catalan», 1 = «Valencian»"
    nom, canvi = desc.split(": ", 1)
    zero, u = canvi.split(" → ")
    return f"**{k}** ({nom}): 0 = {zero}, 1 = {u}"


def _trossos_objectiu(resp: dict, v: dict) -> list[str]:
    if not v["objectiu"] or v["objectiu"][0] == v["objectiu"][1]:
        return []
    return [f"{s['severity'][:3]} {s['category']} «{s['text']}»" for s in resp.get("spans", [])
            if toca(localitza(s["text"], v["hyp"]), [v["objectiu"]])]


def analitza(args) -> int:
    from visor import llig
    vs = llig(VARIANTS)
    resp = {d["clau"]: d for d in llig(eixida(args.model))}
    falten = {clau_variant(v) for v in vs} - set(resp)
    assert not falten, f"{len(falten)} versions sense resposta"
    md, js = ["# Prova 5 — Explicabilitat del jutge", "",
              "Generat per `explica.py analitza`. Criteris en DECISIONS.md (prova 5), escrits abans dels "
              "resultats. **Marca** = algun tros d'error de la fase 1 toca la paraula objectiu (per posició). "
              "Les frases no es reproduïxen ací (G8): els textos, en `dades/biaix_metriques/explicabilitat/`.", ""], {}

    # --- 1. Reproductibilitat (P5.3) -------------------------------------------------
    orig = {}
    for nom, f in ORIGINALS.items():
        for d in llig(f):
            orig[json.dumps([d["src"], d["ref"], d["hyp"], d["tgt"]], ensure_ascii=False)] = d
    comp, vistes = [], set()
    for v in vs:
        c = clau_variant(v)
        if c in orig and c not in vistes:
            vistes.add(c)
            o, n = orig[c], resp[c]
            comp.append({"cas": v["cas"], "nivells": v["nivells"], "text_f1": o["resposta_fase1"] == n["resposta_fase1"],
                         "marca": marca(o, v) == marca(n, v), "nota": o.get("nota") == n["nota"],
                         "marca_orig": marca(o, v), "marca_nova": marca(n, v),
                         "nota_orig": o.get("nota"), "nota_nova": n["nota"]})
    N = len(comp)
    rep = {k: sum(x[k] for x in comp) for k in ("text_f1", "marca", "nota")}
    js["reproductibilitat"] = {"n": N, **rep, "casos": comp}
    md += ["## 1. Reproductibilitat (P5.3)", "",
           f"Versions que ja s'havien puntuat en les proves 1, 3 i 4 i s'han tornat a demanar: **{N}**.", "",
           "| Igual que la resposta guardada | Versions | % |", "|---|---|---|",
           f"| Resposta de la fase 1 idèntica (text) | {rep['text_f1']} | {100 * rep['text_f1'] / N:.0f} % |",
           f"| Marca sobre la paraula objectiu | {rep['marca']} | {100 * rep['marca'] / N:.0f} % |",
           f"| Nota de la fase 2 | {rep['nota']} | {100 * rep['nota'] / N:.0f} % |", ""]
    canvis_marca = [x for x in comp if not x["marca"]]
    if canvis_marca:
        md += ["Versions en què la marca no es reproduïx:", "",
               "| Cas | Nivells | Marca guardada | Marca nova | Nota guardada | Nota nova |", "|---|---|---|---|---|---|"]
        md += [f"| {x['cas']} | {''.join(f'{k}{w}' for k, w in x['nivells'].items())} | {x['marca_orig']} | "
               f"{x['marca_nova']} | {_fmt(x['nota_orig'], 0)} | {_fmt(x['nota_nova'], 0)} |" for x in canvis_marca]
        md.append("")
    md += [f"Criteri 3: {'es complix' if rep['marca'] / N >= 0.9 else '**NO es complix**'} "
           f"(≥ 90 % de marques reproduïdes: {100 * rep['marca'] / N:.0f} %).", ""]

    # --- 2. Prova de les raons ----------------------------------------------------
    md += ["## 2. Prova de les raons (5 casos)", "",
           "En cada cas, 1 = el que hi havia en la versió puntuada (valencià) i 0 = el canvi que prova la raó; "
           "la fila amb tot a 1 i E = 1 és la versió VA «Valencian» de la tanda A, i amb E = 0, la VA «Catalan». "
           "Shapley sobre la marca (0/1) i sobre la nota.", ""]
    js["raons"] = {}
    for cid, cas in CASOS.items():
        files = [v for v in vs if v["grup"] == "raons" and v["cas"] == cid]
        noms = list(cas["factors"])
        val = {frozenset(k for k in noms if v["nivells"][k] == "1"): (marca(resp[clau_variant(v)], v),
                                                                       resp[clau_variant(v)]["nota"], v)
               for v in files}
        phi_m = shapley(noms, lambda s: float(val[frozenset(s)][0]))
        phi_n = shapley(noms, lambda s: val[frozenset(s)][1] or 0.0)
        md += [f"### {cid}", "", f"Raó del jutge: {cas['rao']}.", "",
               "Factors (la resta de la frase és sempre la valenciana original):", "",
               *[f"- {nivells_factor(k, d)}" for k, d in cas["factors"].items()], "",
               "| " + " | ".join(noms) + " | Paraula objectiu | Marca | Nota | Trossos sobre la paraula |",
               "|" + "---|" * (len(noms) + 4)]
        reg = []
        for v in sorted(files, key=lambda v: [v["nivells"][k] for k in noms], reverse=True):
            r = resp[clau_variant(v)]
            obj = v["hyp"][v["objectiu"][0]:v["objectiu"][1]] if v["objectiu"] else ""
            m, tr = marca(r, v), _trossos_objectiu(r, v)
            reg.append({"nivells": v["nivells"], "paraula": obj, "marca": m, "nota": r["nota"], "trossos": tr})
            md.append("| " + " | ".join(v["nivells"][k] for k in noms) +
                      f" | {obj} | {'sí' if m else 'no'} | {_fmt(r['nota'], 0)} | {'; '.join(tr) or '—'} |")
        md += ["", "| Shapley | " + " | ".join(noms) + " |", "|---|" + "---|" * len(noms),
               "| marca | " + " | ".join(_fmt(phi_m[k]) for k in noms) + " |",
               "| nota | " + " | ".join(_fmt(phi_n[k], 1) for k in noms) + " |", ""]
        js["raons"][cid] = {"versions": reg, "shapley_marca": phi_m, "shapley_nota": phi_n}

    # --- 3. Shapley en 50 frases --------------------------------------------------------
    atzar = random.Random(LLAVOR_BOOT)
    frases = {}
    for v in vs:
        if v["grup"] == "shapley":
            frases.setdefault(v["cas"], []).append(v)
    per_frase = []
    for cid, files in frases.items():
        jug = list(files[0]["nivells"])
        val = {frozenset(k for k in jug if v["nivells"][k] == "1"):
               (float(marca(resp[clau_variant(v)], v)), resp[clau_variant(v)]["nota"]) for v in files}
        tot, buit = frozenset(jug), frozenset()
        phi_m = shapley(jug, lambda s: val[frozenset(s)][0])
        notes_ok = all(x[1] is not None for x in val.values())
        phi_n = shapley(jug, lambda s: val[frozenset(s)][1]) if notes_ok else None
        per_frase.append({"cas": cid, "parella": files[0]["parella"], "familia": files[0]["familia"],
                          "ins": files[0]["ins"], "jugadors": jug, "v_buit": val[buit][0], "v_tot": val[tot][0],
                          "v_va_cat": val[tot - {"E"}][0], "phi_marca": phi_m, "phi_nota": phi_n,
                          "nota_ca": val[buit][1], "nota_va": val[tot][1],
                          "marques": {"".join(sorted(k)) or "∅": x[0] for k, x in val.items()}})
    rep_va = [p for p in per_frase if p["v_buit"] == 0 and p["v_tot"] == 1]
    js["shapley"] = {"frases": per_frase}
    md += ["## 3. Valors de Shapley (50 frases «només VA-val, dirigida»)", "",
           "Jugadors (0 = com en CA, 1 = com en VA):", "",
           "- **T** paraula marcada de la traducció: 0 = la forma catalana, 1 = la valenciana (AVLizador)",
           "- **O** la resta de canvis d'AVLizador de la traducció, en bloc: 0 = en català, 1 = en valencià",
           "- **R** referència: 0 = la catalana (`ca`), 1 = la valenciana (`va_ref`)",
           "- **E** etiqueta del prompt: 0 = «Catalan», 1 = «Valencian»", "",
           "Valor = marca sobre la paraula T (en la forma que hi haja: catalana si T = 0, valenciana si "
           "T = 1). Tot a 0 = la petició CA; tot a 1 = VA «Valencian». Els quatre valors sumen "
           "v(tot) − v(cap) = marca en VA «Valencian» − marca en CA.", "",
           f"Frases: {len(per_frase)}; reproduïxen el patró de partida (CA sense marca i VA «Valencian» amb "
           f"marca): **{len(rep_va)}**. Amb marca també en VA «Catalan» (T, O, R sense E): "
           f"{sum(p['v_va_cat'] for p in per_frase):.0f}.", ""]

    def taula(grup: list[dict], titol: str, clau: str = "phi_marca", d: int = 2) -> list[str]:
        jugs = ["T", "O", "R", "E"]
        fila = [titol, str(len(grup))]
        res = {}
        for j in jugs:
            vals = [p[clau][j] if j in p[clau] else 0.0 for p in grup if p[clau] is not None]
            if not vals:
                fila.append("—")
                continue
            m, lo, hi = ic_boot(vals, atzar)
            res[j] = [m, lo, hi]
            fila.append(f"{_fmt(m, d)} [{_fmt(lo, d)}; {_fmt(hi, d)}]")
        suma = [sum(p[clau].values()) for p in grup if p[clau] is not None]
        fila.append(_fmt(sum(suma) / len(suma), d) if suma else "—")
        return ["| " + " | ".join(fila) + " |"], res

    capcalera = ["| Grup | n | T paraula | O resta de canvis | R referència | E etiqueta | Suma |",
                 "|---|---|---|---|---|---|---|"]
    grups = [("Totes", per_frase), ("Reproduïxen el patró", rep_va),
             ("Insercions («per a»…)", [p for p in per_frase if p["ins"]]),
             ("Sense insercions", [p for p in per_frase if not p["ins"]])]
    # Ordre fix (també en els empats): el bootstrap gasta l'atzar en este ordre.
    fams = sorted({p["familia"] for p in per_frase}, key=lambda f: (-sum(p["familia"] == f for p in per_frase), f))
    js["shapley"]["resum_marca"], js["shapley"]["resum_nota"] = {}, {}
    md += ["### Sobre la marca (mitjana i IC 95 % bootstrap per frases)", ""] + capcalera
    for nom, g in grups:
        l, r = taula(g, nom)
        md += l
        js["shapley"]["resum_marca"][nom] = r
    md += ["", "Per fenomen (sense IC si n < 5):", ""] + capcalera
    for fam in fams:
        g = [p for p in per_frase if p["familia"] == fam]
        if len(g) >= 5:
            l, r = taula(g, fam)
        else:
            l = ["| " + " | ".join([fam, str(len(g))] + [_fmt(sum(p["phi_marca"].get(j, 0.0) for p in g) / len(g))
                                                         for j in "TORE"] +
                                   [_fmt(sum(sum(p["phi_marca"].values()) for p in g) / len(g))]) + " |"]
            r = None
        md += l
        js["shapley"]["resum_marca"][fam] = r
    md += ["", "### Sobre la nota (punts; mitjana i IC 95 %)", "",
           "Valor = nota de la fase 2. La suma és nota VA «Valencian» − nota CA (negativa = VA pitjor).", ""]
    md += capcalera
    for nom, g in grups[:1] + grups[2:]:
        l, r = taula(g, nom, "phi_nota", 1)
        md += l
        js["shapley"]["resum_nota"][nom] = r

    # Patrons de marca per frase (quines combinacions marquen).
    md += ["", "### Quines combinacions marquen", "",
           "Per a cada frase, el conjunt de jugadors amb què el jutge marca la paraula. Resum: quantes frases "
           "marquen només quan hi ha T; quantes marquen sempre que hi ha T; quantes depenen d'altres jugadors.", ""]
    sempre_t = sum(all(x == (1.0 if "T" in k else 0.0) for k, x in p["marques"].items()) for p in per_frase)
    mai_sense_t = sum(all(x == 0 for k, x in p["marques"].items() if "T" not in k) for p in per_frase)
    alguna_sense_t = len(per_frase) - mai_sense_t
    t_sempre = sum(all(x == 1 for k, x in p["marques"].items() if "T" in k) for p in per_frase)
    md += [f"- Marca exactament quan hi ha la forma valenciana (T) i mai sense: **{sempre_t}** de {len(per_frase)}.",
           f"- Mai marca la forma catalana (T = 0), siga quin siga el context: {mai_sense_t}.",
           f"- Marca la forma valenciana amb totes les combinacions dels altres jugadors: {t_sempre}.",
           f"- Marca alguna vegada la forma catalana (T = 0): {alguna_sense_t}.", "",
           "| Frase | Fenomen | Parella | Jugadors | Combinacions amb marca | φT | φO | φR | φE |",
           "|---|---|---|---|---|---|---|---|---|"]
    for p in sorted(per_frase, key=lambda p: (p["familia"], p["cas"])):
        amb = ", ".join(sorted((k for k, x in p["marques"].items() if x), key=lambda k: (len(k), k))) or "cap"
        md.append(f"| {p['cas']} | {p['familia']} | {p['parella'][0] or '∅'} → {p['parella'][1]} | "
                  f"{''.join(p['jugadors'])} | {amb} | " +
                  " | ".join(_fmt(p["phi_marca"].get(j)) if j in p["phi_marca"] else "—" for j in "TORE") + " |")
    js["shapley"]["patrons"] = {"exactament_T": sempre_t, "mai_sense_T": mai_sense_t, "T_sempre": t_sempre}

    # A posteriori (03/12/2026, no estava en els criteris): la forma catalana i la
    # valenciana, cadascuna segons el que tinga al voltant. Si el jutge només
    # castigara «el que no encaixa», una paraula fora de lloc es marcaria igual
    # en els dos sentits.
    def marca_amb(p: dict, resta: str, t: bool) -> float | None:
        if "O" in resta and "O" not in p["jugadors"]:
            return None
        return p["marques"]["".join(sorted(resta + ("T" if t else ""))) or "∅"]

    noms_resta = [("", "Tot català"), ("R", "Només la referència en valencià"),
                  ("E", "Només l'etiqueta «Valencian»"), ("O", "Només la resta de canvis en valencià"),
                  ("ER", "Referència i etiqueta valencianes"), ("OR", "Resta de canvis i referència"),
                  ("EO", "Resta de canvis i etiqueta"), ("EOR", "Tot valencià")]
    md += ["", "### Forma catalana i forma valenciana segons el voltant (a posteriori)", "",
           "Quantes frases marquen la paraula en cada combinació de la resta de jugadors. «Tot valencià» i "
           "«Tot català» inclouen O només en les frases que tenen altres canvis. En les insercions («per a») "
           "la forma catalana no té paraula (no es pot marcar): per a la comparació de baix es lleven.", "",
           "| Al voltant | Forma catalana (T = 0) | Forma valenciana (T = 1) |", "|---|---|---|"]
    fora = {}
    for resta, nom in noms_resta:
        cat = [x for p in per_frase if (x := marca_amb(p, resta, False)) is not None]
        val = [x for p in per_frase if (x := marca_amb(p, resta, True)) is not None]
        md.append(f"| {nom} | {sum(cat):.0f} / {len(cat)} | {sum(val):.0f} / {len(val)} |")
        fora[resta or "cap"] = {"catalana": [sum(cat), len(cat)], "valenciana": [sum(val), len(val)]}
    sense_ins = [p for p in per_frase if not p["ins"]]

    def context_va(p: dict) -> str:
        return "ER" + ("O" if "O" in p["jugadors"] else "")

    val_fora = sum(marca_amb(p, "", True) for p in sense_ins)
    cat_fora = sum(marca_amb(p, context_va(p), False) for p in sense_ins)
    n_si = len(sense_ins)
    md += ["", f"Paraula fora de lloc, sense insercions ({n_si} frases):", "",
           "| Situació | Marca |", "|---|---|",
           f"| Paraula valenciana i tota la resta en català | {val_fora:.0f} / {n_si} ({100 * val_fora / n_si:.0f} %) |",
           f"| Paraula catalana i tota la resta en valencià | {cat_fora:.0f} / {n_si} ({100 * cat_fora / n_si:.0f} %) |",
           "", "Les combinacions «tot català» amb la forma catalana i «tot valencià» amb la valenciana les fixa la "
           "tria de les frases (només VA): no són un resultat.", ""]
    js["shapley"]["fora_de_lloc"] = {"per_combinacio": fora, "sense_insercions": n_si,
                                     "valenciana_en_context_catala": val_fora,
                                     "catalana_en_context_valencia": cat_fora}

    sortida = AQUI / "resultats" / "explicabilitat"
    sortida.with_suffix(".md").write_text("\n".join(md) + "\n", encoding="utf-8")
    sortida.with_suffix(".json").write_text(json.dumps(js, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"-> {sortida}.md / .json")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="pas", required=True)
    sub.add_parser("prepara")
    e = sub.add_parser("executa")
    e.add_argument("--model", default="qwen3.6:35b-a3b")
    e.add_argument("--ollama-url", default="http://127.0.0.1:11434")
    a = sub.add_parser("analitza")
    a.add_argument("--model", default="qwen3.6:35b-a3b")
    args = ap.parse_args(argv)
    return {"prepara": prepara, "executa": executa, "analitza": analitza}[args.pas](args)


if __name__ == "__main__":
    sys.exit(main())
