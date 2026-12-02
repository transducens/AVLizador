"""frases_marcades.py -- Quines formes valencianes marca el jutge com a error
i per què, frase a frase, en les dues tandes (petició de l'usuari, 02/12/2026).

Per a cada aparició d'un canvi d'AVLizador (català `ca_OPUS` -> valencià
`va_OPUS`) mira, en cada passada, si algun tros d'error del jutge se li solapa
(per POSICIÓ, com `visor.py` i `paraules.py`):

    CA       hipòtesi catalana, etiqueta «Catalan»
    VA-val   hipòtesi valenciana, etiqueta «Valencian»
    VA-cat   hipòtesi valenciana, etiqueta «Catalan» (prova 4)
    X-CA / X-VA  XCOMET-XL (només com a referència)

i classifica l'aparició, per a cada passada valenciana P:

    només VA   P marca la forma valenciana i CA NO marca la catalana: el jutge
               s'hi queixa només quan el text és valencià. És el candidat a
               «error mal posat» (la forma d'AVLizador és normativa), però cal
               mirar-ho: AVLizador també s'equivoca (homògrafs, concordança).
    tots dos   P i CA marquen la mateixa paraula: el problema sol estar en la
               frase (traducció dolenta d'OPUS-MT), no en el dialecte.
    només CA   CA marca la catalana i P no marca la valenciana. És el cas
               simètric: mesura quant marca el jutge una versió i no l'altra per
               atzar. L'**excés** = «només VA» − «només CA» és el que es deu al
               valencià (en les insercions «només CA» és 0 per construcció).

Una marca «només VA» és **dirigida** si algun dels trossos que toquen el canvi
té 3 paraules o menys: el jutge assenyala la paraula. Si tots són més llargs,
el tros cobrix mitja frase i toca la paraula de passada (sovint l'error és
d'una altra cosa); passa en ~40 % de les marques «només VA».

Les insercions («per» -> «per a») no tenen amplada en el català: CA no les pot
marcar, i compten com a «només VA» (columna `ins`).

Eixides:
- `resultats/paraules_sistematiques.{md,json}` (en git; només parelles i
  recomptes, sense frases): rànquing de les parelles per «només VA-val» en
  A + B, amb el percentatge en cada tanda per a veure si es repetix, i les
  categories i gravetats dels trossos.
- `dades/biaix_metriques/visor/paraules_frases.json` (fora de git: porta
  les frases, G8): totes les aparicions amb la frase, la nota i els trossos
  de cada passada amb l'explicació que el jutge escriu en la fase 1.
- `paraules_respostes_<tanda>.json` (també fora de git): les respostes
  completes del jutge (fase 1 i raonament de la nota, fase 2) de les frases
  on alguna passada VA marca un canvi. La pàgina les carrega quan cal.
  Ho llig `paraules.html`.

Ús (des de l'arrel del repositori):
    python experiments/biaix_metriques/frases_marcades.py [--minim 5]
"""
from __future__ import annotations

import argparse
import json
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from jutge import _LINIA, _tros, llig_nota  # noqa: E402
from paraules import PASSADES, TANDES, clau  # noqa: E402
from visor import EIXIDA, canvis_posicio, llig, localitza, toca  # noqa: E402

VA = ("VA-val", "VA-cat")
_DEM = {"aquest", "aquesta", "aquests", "aquestes", "aqueix", "aqueixa", "aqueixos", "aqueixes"}
_POS = {"meva", "teva", "seva", "meves", "teves", "seves"}


def _sense_accents(s: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")


def familia(a: str, b: str) -> str:
    """Fenomen aproximat d'un canvi, només per la forma de les dues paraules
    (per a agrupar parelles soltes; no és l'etiqueta de la regla d'AVLizador).

    >>> [familia(*x) for x in [("", "a"), ("aquesta", "esta"), ("seva", "seua"), ("us", "vos"),
    ...     ("estat", "sigut"), ("establert", "establit"), ("redueix", "reduïx"), ("deixis", "deixes"),
    ...     ("interès", "interés"), ("fos", "fóra"), ("anés", "anara"), ("sigui", "siga"),
    ...     ("publiqueu", "publicau"), ("admeto", "admet"), ("tenir", "tindre"), ("dues", "dos"),
    ...     ("feina", "faena"), ("blat de moro", "dacsa")]]  # doctest: +NORMALIZE_WHITESPACE
    ['per a', 'demostratius', 'possessius', 'pronoms febles', 'participi sigut',
     'participis -ert → -it', 'incoatius', 'subjuntiu present', 'accent (è → é)', 'subjuntiu imperfet',
     'subjuntiu imperfet', 'subjuntiu present', '2a pl. -eu → -au', '1a persona (-o)', 'infinitiu -re',
     'dos / dues', 'lèxic i altres', 'diverses paraules']
    """
    a, b = a.lower(), b.lower()
    if not a:
        return "per a" if b == "a" else "pronoms febles" if "'" in b or b in ("li", "vos") else "altres insercions"
    if " " in a or " " in b:
        return "diverses paraules"
    if a in _DEM:
        return "demostratius"
    if a in _POS:
        return "possessius"
    if a == "us" or "'hi" in a:
        return "pronoms febles"
    if a == "dues" and b == "dos":
        return "dos / dues"
    if b in ("sigut", "siguts", "siguda", "sigudes"):
        return "participi sigut"
    if a.endswith(("ert", "erta", "erts", "ertes")) and b.endswith(("it", "ida", "its", "ides")):
        return "participis -ert → -it"
    if "eix" in a and "eix" not in b and any(x in b for x in ("ix", "ïx", "isc", "ïsc", "isq", "ïsq")):
        return "incoatius"
    if _sense_accents(a) == _sense_accents(b):
        return "accent (è → é)"
    if a in ("fos", "fossin", "fossis", "fóssim", "fóssiu") or (
            a.endswith(("és", "essin", "essis", "éssim", "éssiu"))
            and b.endswith(("ra", "ren", "res", "àrem", "àreu", "érem", "éreu", "írem", "íreu"))):
        return "subjuntiu imperfet"
    if a.endswith(("i", "is", "in")) and b.endswith(("a", "es", "en", "e", "am", "eu")) and a[:2] == b[:2] and len(a) > 2:
        return "subjuntiu present"
    if a.endswith("eu") and b.endswith("au"):
        return "2a pl. -eu → -au"
    if a.endswith("o") and (b == a[:-1] or b.endswith(("e", "esc", "isc"))) and a[:3] == b[:3]:
        return "1a persona (-o)"
    if a.endswith(("ir", "er")) and b.endswith("re"):
        return "infinitiu -re"
    return "lèxic i altres"


def familia_clau(k: str) -> str:
    """>>> familia_clau("∅ → a"), familia_clau("aquest → este")
    ('per a', 'demostratius')
    """
    a, b = (x if x != "∅" else "" for x in k.split(" → ", 1))
    return familia(a, b)


def explicacions(text: str) -> list[str]:
    """Explicació de cada tros de la fase 1, en el mateix ordre que
    `jutge.llig_spans`: el que el model escriu després del tros entre cometes.

    >>> explicacions('Major:\\naccuracy/mistranslation - "cabana" (means a hut)\\nMinor:\\nno-error')
    ['means a hut']
    >>> explicacions('Minor:\\nfluency/grammar - "vos oferisc"')
    ['']
    """
    eix, gravetat = [], None
    for linia in text.splitlines():
        neta = linia.strip().strip("*").strip()
        baix = neta.lower().rstrip(":")
        if baix in ("major", "minor"):
            gravetat = baix
            continue
        if not neta or gravetat is None or "no-error" in baix or baix in ("none", "no error", "no errors"):
            continue
        m = _LINIA.match(neta)
        resta = m.group(2).strip() if m else ""
        tros = _tros(resta) if resta else ""
        if not tros:
            continue
        i = resta.find(tros)
        despres = resta[i + len(tros):] if i >= 0 else ""
        eix.append(despres.strip().strip("\"”“'").strip().strip("—–-:").strip().removeprefix("(").removesuffix(")").strip())
    return eix


def trossos(d: dict | None, hyp: str, rangs: list[list[int]], metrica: str) -> dict | None:
    """Nota i trossos d'una passada, amb posició, canvis tocats i explicació."""
    if not d:
        return None
    if metrica == "x":
        s = [[x["severity"], round(x.get("confidence", 0), 2), x["text"],
              r := ([x["start"], x["end"]] if x.get("start") is not None else localitza(x["text"], hyp)),
              toca(r, rangs), ""] for x in d.get("spans", [])]
        return {"n": d["nota"], "s": s}
    exp = explicacions(d.get("resposta_fase1", ""))
    if len(exp) != len(d.get("spans", [])):
        exp = [""] * len(d.get("spans", []))
    s = []
    for x, e in zip(d.get("spans", []), exp):
        r = localitza(x["text"], hyp)
        s.append([x["severity"], x["category"], x["text"], r, toca(r, rangs), e])
    nota = None if d.get("fi_fase2") == "length" else llig_nota(d.get("resposta_fase2", ""))
    return {"n": nota, "s": s}


def classe(va: bool, ca: bool) -> str:
    """>>> classe(True, False), classe(True, True), classe(False, True), classe(False, False)
    ('només VA', 'tots dos', 'només CA', 'cap')
    """
    return {(True, False): "només VA", (True, True): "tots dos", (False, True): "només CA"}.get((va, ca), "cap")


CURT = 3  # paraules màximes d'un tros «dirigit» a la paraula


def dirigida(spans: list[list], k: int) -> bool:
    """Algun tros que toca el canvi `k` té CURT paraules o menys.

    >>> dirigida([["minor", "spelling", "servicis", [0, 8], [0], ""]], 0)
    True
    >>> dirigida([["major", "accuracy", "per a experts internacionals per a", [0, 9], [0], ""]], 0)
    False
    """
    return any(len(s[2].split()) <= CURT for s in spans if k in s[4])


def nou_rec() -> dict:
    return {"n": 0, "ins": 0, "dir": Counter(), "c": {p: Counter() for p in VA}, "cat": {p: Counter() for p in VA},
            "grav": {p: Counter() for p in VA}, "x": Counter()}


def tanda(nom: str, cfg: dict, frases: dict, respostes: dict, rec: dict) -> None:
    fitxers = {}
    for p, (camp, cond, _) in PASSADES.items():
        if cfg[camp].exists():
            fitxers[p] = {d["id"]: d for d in llig(cfg[camp]) if d["condicio"] == cond}
    for f in llig(cfg["mostra"]):
        canvis = canvis_posicio(f["ca_OPUS"], f["va_OPUS"])
        rangs = {"CA": [c["ra"] for c in canvis], "VA": [c["rb"] for c in canvis]}
        hyp = {"CA": f["ca_OPUS"], "VA": f["va_OPUS"]}
        pas = {}
        for p, (_, cond, met) in PASSADES.items():
            pas[p] = trossos(fitxers.get(p, {}).get(f["id"]), hyp[cond], rangs[cond], met)
        tocats = {p: {k for s in (v["s"] if v else []) for k in s[4]} for p, v in pas.items()}
        clau_f = f"{nom}:{f['id']}"
        occ, alguna = [], False
        for k, c in enumerate(canvis):
            par = clau(c["a"], c["b"])
            ins = c["ra"][1] == c["ra"][0]
            r = rec[nom][par]
            r["n"] += 1
            r["ins"] += ins
            ca = k in tocats["CA"]
            cl, dr = {}, {}
            for p in VA:
                if pas[p] is None:
                    continue
                cl[p] = classe(k in tocats[p], ca)
                r["c"][p][cl[p]] += 1
                if cl[p] == "només VA":
                    dr[p] = dirigida(pas[p]["s"], k)
                    r["dir"][p] += dr[p]
                if k in tocats[p]:
                    for s in pas[p]["s"]:
                        if k in s[4]:
                            r["cat"][p][s[1]] += 1
                            r["grav"][p][s[0]] += 1
                alguna |= k in tocats[p]
            if pas["X-VA"] is not None:
                r["x"]["X-VA"] += k in tocats["X-VA"]
                r["x"]["X-CA"] += k in tocats["X-CA"]
            occ.append({"par": par, "k": k, "ins": ins, "cl": cl, "d": dr})
        frases[clau_f] = {"t": nom, "id": f["id"], "e": f["estrat"], "en": f["en"], "rc": f["ca"], "rv": f["va_ref"],
                          "hc": f["ca_OPUS"], "hv": f["va_OPUS"],
                          "ch": [[c["a"], c["b"], c["ra"], c["rb"]] for c in canvis], "occ": occ,
                          "p": {p: v for p, v in pas.items() if v is not None}}
        if alguna:
            respostes[clau_f] = {p: [fitxers[p][f["id"]].get("resposta_fase1", ""),
                                     fitxers[p][f["id"]].get("resposta_fase2", "")]
                                 for p in ("CA", *VA) if p in fitxers and f["id"] in fitxers[p]}


def fusiona(a: dict, b: dict) -> dict:
    eix = defaultdict(nou_rec)
    for d in (a, b):
        for k, r in d.items():
            e = eix[k]
            e["n"] += r["n"]
            e["ins"] += r["ins"]
            e["dir"].update(r["dir"])
            e["x"].update(r["x"])
            for p in VA:
                e["c"][p].update(r["c"][p])
                e["cat"][p].update(r["cat"][p])
                e["grav"][p].update(r["grav"][p])
    return eix


def exces(r: dict, p: str = "VA-val") -> int:
    """«Només VA» − «només CA» de la passada `p`.

    >>> exces({"c": {"VA-val": Counter({"només VA": 5, "només CA": 2})}})
    3
    """
    return r["c"][p]["només VA"] - r["c"][p]["només CA"]


def pc(m: int, n: int) -> str:
    return f"{100 * m / n:.0f} %" if n else "—"


def a_json(r: dict, k: str) -> dict:
    return {"f": familia_clau(k), "n": r["n"], "ins": r["ins"], "classes": {p: dict(r["c"][p]) for p in VA}, "dirigides": dict(r["dir"]),
            "categories": {p: dict(r["cat"][p]) for p in VA}, "gravetats": {p: dict(r["grav"][p]) for p in VA},
            "xcomet": dict(r["x"])}


def taula(rec: dict, minim: int) -> list[str]:
    tot = fusiona(rec["A"], rec["B"])
    lin = ["| Parella (CA → VA) | Fenomen | n A+B | Només VA-val A+B | dirigides | Només CA | Excés VA-val | % A | % B "
           "| Només VA-cat A+B (dirigides) | Excés VA-cat | Tots dos (VA-val) | Categoria principal VA-val "
           "| Major / minor VA-val | XCOMET X-VA / X-CA |",
           "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    ordre = sorted(tot.items(), key=lambda kv: (-kv[1]["dir"]["VA-val"], -kv[1]["c"]["VA-val"]["només VA"],
                                                -kv[1]["n"]))
    for k, r in ordre:
        nv = r["c"]["VA-val"]["només VA"]
        if r["n"] < minim and nv < 3:
            continue
        a, b = rec["A"].get(k), rec["B"].get(k)
        pa = pc(a["c"]["VA-val"]["només VA"], a["n"]) if a else "—"
        pb = pc(b["c"]["VA-val"]["només VA"], b["n"]) if b else "—"
        cat = r["cat"]["VA-val"].most_common(1)[0][0] if r["cat"]["VA-val"] else ""
        g = r["grav"]["VA-val"]
        ins = " (inserció)" if r["ins"] == r["n"] else ""
        lin.append(f"| {k}{ins} | {familia_clau(k)} | {r['n']} | {nv} ({pc(nv, r['n'])}) | {r['dir']['VA-val']} "
                   f"| {r['c']['VA-val']['només CA']} | {exces(r):+d} | {pa} | {pb} "
                   f"| {r['c']['VA-cat']['només VA']} ({r['dir']['VA-cat']}) | {exces(r, 'VA-cat'):+d} "
                   f"| {r['c']['VA-val']['tots dos']} | {cat} "
                   f"| {g['major']} / {g['minor']} | {r['x']['X-VA']} / {r['x']['X-CA']} |")
    return lin


def per_familia(d: dict) -> dict:
    eix = defaultdict(nou_rec)
    for k, r in d.items():
        e = eix[familia_clau(k)]
        e["n"] += r["n"]
        e["ins"] += r["ins"]
        e["dir"].update(r["dir"])
        e["x"].update(r["x"])
        for p in VA:
            e["c"][p].update(r["c"][p])
            e["cat"][p].update(r["cat"][p])
            e["grav"][p].update(r["grav"][p])
    return eix


def taula_families(rec: dict) -> list[str]:
    fa, fb, ft = per_familia(rec["A"]), per_familia(rec["B"]), per_familia(fusiona(rec["A"], rec["B"]))
    lin = ["| Fenomen | n A+B | Només VA-val | dirigides | Només CA | **Excés VA-val** | % A | % B "
           "| Només VA-cat (dirigides) | Només CA (VA-cat) | **Excés VA-cat** | Tots dos | Categoria principal VA-val |",
           "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for f, r in sorted(ft.items(), key=lambda kv: -exces(kv[1]) / max(kv[1]["n"], 1)):
        nv = r["c"]["VA-val"]["només VA"]
        pa = pc(fa[f]["c"]["VA-val"]["només VA"], fa[f]["n"]) if f in fa else "—"
        pb = pc(fb[f]["c"]["VA-val"]["només VA"], fb[f]["n"]) if f in fb else "—"
        cat = r["cat"]["VA-val"].most_common(1)[0][0] if r["cat"]["VA-val"] else ""
        lin.append(f"| {f} | {r['n']} | {nv} ({pc(nv, r['n'])}) | {r['dir']['VA-val']} "
                   f"| {r['c']['VA-val']['només CA']} | {exces(r):+d} ({pc(exces(r), r['n'])}) | {pa} | {pb} "
                   f"| {r['c']['VA-cat']['només VA']} ({r['dir']['VA-cat']}) | {r['c']['VA-cat']['només CA']} "
                   f"| {exces(r, 'VA-cat'):+d} ({pc(exces(r, 'VA-cat'), r['n'])}) | {r['c']['VA-val']['tots dos']} | {cat} |")
    return lin


def resum(rec: dict) -> list[str]:
    lin = ["| Tanda | Aparicions de canvis | Només VA-val | dirigides | Tots dos | Només CA | Només VA-cat | dirigides |",
           "|---|---|---|---|---|---|---|---|"]
    for nom, d in (("A", rec["A"]), ("B", rec["B"]), ("A+B", fusiona(rec["A"], rec["B"]))):
        n = sum(r["n"] for r in d.values())
        c, dr = {p: Counter() for p in VA}, Counter()
        for r in d.values():
            dr.update(r["dir"])
            for p in VA:
                c[p].update(r["c"][p])
        lin.append(f"| {nom} | {n} | {c['VA-val']['només VA']} ({pc(c['VA-val']['només VA'], n)}) | {dr['VA-val']} "
                   f"| {c['VA-val']['tots dos']} | {c['VA-val']['només CA']} "
                   f"| {c['VA-cat']['només VA']} ({pc(c['VA-cat']['només VA'], n)}) | {dr['VA-cat']} |")
    return lin


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--minim", type=int, default=5,
                    help="aparicions mínimes (A+B) per a eixir en la taula si «només VA-val» < 3")
    ap.add_argument("--eixida", type=Path, default=AQUI / "resultats" / "paraules_sistematiques")
    args = ap.parse_args(argv)

    frases, respostes, rec = {}, {"A": {}, "B": {}}, {"A": defaultdict(nou_rec), "B": defaultdict(nou_rec)}
    for nom, cfg in TANDES.items():
        tanda(nom, cfg, frases, respostes[nom], rec)
        print(f"Tanda {nom}: {sum(r['n'] for r in rec[nom].values())} aparicions, {len(rec[nom])} parelles")
    tot = fusiona(rec["A"], rec["B"])

    md = ["# Formes valencianes que el jutge marca com a error (tandes A i B)", "",
          "Generat per `frases_marcades.py`. Per a cada aparició d'un canvi d'AVLizador,",
          "**només VA** = el jutge marca la forma valenciana (passada VA-val, etiqueta",
          "«Valencian»; o VA-cat, etiqueta «Catalan») i NO marca la catalana en la mateixa",
          "frase (passada CA). És el candidat a error mal posat: cal revisar-ho a mà, perquè",
          "AVLizador també pot equivocar-se. **Tots dos** = el jutge marca la paraula en les",
          "dues versions (el problema sol ser la frase). % A / % B = «només VA-val» sobre les",
          "aparicions de cada tanda: si és alt en les dues, la marca és habitual, no casual.",
          "**Excés** = «només VA» − «només CA»: «només CA» és el cas simètric (el jutge marca una",
          "versió i no l'altra per atzar), així que l'excés és el que es deu al valencià.",
          f"**Dirigida** = algun tros que toca el canvi té {CURT} paraules o menys (el jutge assenyala la",
          "paraula); si no, el tros cobrix mitja frase i toca la paraula de passada. Ordenat per dirigides.",
          "Les insercions («∅ → a») no es poden marcar en CA i compten sempre com a «només VA».",
          "Les frases i les explicacions del jutge, en `paraules.html` (dades fora de git, G8).", "",
          "## Resum", "", *resum(rec), "",
          "## Per fenomen (agrupació aproximada per la forma de les paraules), ordenat per % d'excés", "",
          *taula_families(rec), "",
          f"## Parelles (n A+B ≥ {args.minim} o «només VA-val» ≥ 3), ordenades per «només VA-val» dirigides", "",
          *taula(rec, args.minim), ""]
    args.eixida.with_suffix(".md").write_text("\n".join(md), encoding="utf-8")
    js = {t: {k: a_json(r, k) for k, r in d.items()} for t, d in (("A", rec["A"]), ("B", rec["B"]), ("A+B", tot))}
    args.eixida.with_suffix(".json").write_text(json.dumps(js, ensure_ascii=False, indent=1), encoding="utf-8")

    EIXIDA.mkdir(parents=True, exist_ok=True)
    pag = {"parelles": {t: {k: a_json(r, k) for k, r in d.items()}
                        for t, d in (("A", rec["A"]), ("B", rec["B"]), ("A+B", tot))},
           "frases": frases}
    (EIXIDA / "paraules_frases.json").write_text(json.dumps(pag, ensure_ascii=False, separators=(",", ":")),
                                                 encoding="utf-8")
    for nom, r in respostes.items():
        (EIXIDA / f"paraules_respostes_{nom}.json").write_text(
            json.dumps(r, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    for p in (args.eixida.with_suffix(".md"), EIXIDA / "paraules_frases.json",
              *(EIXIDA / f"paraules_respostes_{n}.json" for n in respostes)):
        print(f"-> {p} ({p.stat().st_size / 1e6:.1f} MB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
