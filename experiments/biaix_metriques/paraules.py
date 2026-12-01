"""paraules.py -- Quines paraules canviades per AVLizador marca com a error
cada mètrica, i amb quina etiqueta de llengua (prova 4, DECISIONS.md).

Per a cada canvi d'AVLizador en la hipòtesi (català `ca_OPUS` -> valencià
`va_OPUS`) mira si algun tros d'error se li solapa (per POSICIÓ, com
`visor.py`) en cada passada:

    CA       jutge, hipòtesi catalana, etiqueta «Catalan»       (tandes A i B)
    VA-val   jutge, hipòtesi valenciana, etiqueta «Valencian»   (tandes A i B)
    VA-cat   jutge, hipòtesi valenciana, etiqueta «Catalan»     (prova 4)
    X-CA / X-VA   XCOMET-XL (no porta nom de llengua)

i ho agrupa per parella de formes (minúscules). Un canvi compta una vegada
per passada encara que el toquen diversos trossos. Les insercions («per» ->
«per a») no tenen amplada en el català: en CA no es poden marcar («—»).

Eixida: `resultats/paraules.md` (taules) i `resultats/paraules.json`.
Una passada que encara no té fitxer se salta (columna buida).

Ús (des de l'arrel del repositori):
    python experiments/biaix_metriques/paraules.py [--minim 3]
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from visor import DADES, RES, canvis_posicio, llig, localitza, toca  # noqa: E402

BASE = "jutge_qwen3.6-35b-a3b_7376c969_t4096"
TANDES = {
    "A": {"mostra": DADES / "mostra_1000.jsonl",
          "jutge": RES / f"{BASE}.jsonl",
          "jutge_cat": RES / f"{BASE}_etiqueta-Catalan.jsonl",
          "xcomet": RES / "xcomet_XCOMET-XL.jsonl"},
    "B": {"mostra": DADES / "mostra_1000_b.jsonl",
          "jutge": RES / f"{BASE}_mostra_1000_b.jsonl",
          "jutge_cat": RES / f"{BASE}_mostra_1000_b_etiqueta-Catalan.jsonl",
          "xcomet": RES / "xcomet_XCOMET-XL_mostra_1000_b.jsonl"},
}
# Passada -> (fitxer de la tanda, condició, mètrica)
PASSADES = {
    "CA": ("jutge", "CA", "j"),
    "VA-val": ("jutge", "VA", "j"),
    "VA-cat": ("jutge_cat", "VA", "j"),
    "X-CA": ("xcomet", "CA", "x"),
    "X-VA": ("xcomet", "VA", "x"),
}


def clau(a: str, b: str) -> str:
    """Parella de formes en minúscules.

    >>> clau("Aquesta", "Esta"), clau("", "a")
    ('aquesta → esta', '∅ → a')
    """
    return f"{a.lower() or '∅'} → {b.lower() or '∅'}"


def marcats(spans: list[dict], hyp: str, rangs: list[list[int]], metrica: str) -> dict[int, list[str]]:
    """Índex del canvi -> categories (o gravetats en XCOMET) dels trossos que el toquen.

    >>> marcats([{"text": "Esta", "severity": "minor", "category": "fluency/spelling"}],
    ...         "Esta és", [[0, 4], [5, 7]], "j")
    {0: ['fluency/spelling']}
    """
    eix: dict[int, list[str]] = defaultdict(list)
    for s in spans:
        if metrica == "x" and s.get("start") is not None:
            r = [s["start"], s["end"]]
        else:
            r = localitza(s["text"], hyp)
        for k in toca(r, rangs):
            eix[k].append(s.get("category") or s.get("severity") or "?")
    return dict(eix)


def tanda(cfg: dict) -> tuple[dict, list[str]]:
    """Per parella: ocurrències i, per passada, canvis marcats i categories."""
    fitxers = {}
    for nom, (camp, cond, _) in PASSADES.items():
        if cfg[camp].exists():
            fitxers[nom] = {d["id"]: d for d in llig(cfg[camp]) if d["condicio"] == cond}
    presents = [n for n in PASSADES if n in fitxers and fitxers[n]]
    res: dict[str, dict] = defaultdict(lambda: {"n": 0, "n_ca": 0, "m": Counter(), "cat": defaultdict(Counter)})
    for f in llig(cfg["mostra"]):
        canvis = canvis_posicio(f["ca_OPUS"], f["va_OPUS"])
        rangs = {"CA": [c["ra"] for c in canvis], "VA": [c["rb"] for c in canvis]}
        hyp = {"CA": f["ca_OPUS"], "VA": f["va_OPUS"]}
        tots = {}
        for nom in presents:
            camp, cond, met = PASSADES[nom]
            d = fitxers[nom].get(f["id"])
            tots[nom] = marcats(d.get("spans", []), hyp[cond], rangs[cond], met) if d else None
        for k, c in enumerate(canvis):
            r = res[clau(c["a"], c["b"])]
            r["n"] += 1
            r["n_ca"] += c["ra"][1] > c["ra"][0]
            for nom in presents:
                m = tots[nom]
                if m and k in m:
                    r["m"][nom] += 1
                    r["cat"][nom].update(set(m[k]))
    return res, presents


def fusiona(a: dict, b: dict) -> dict:
    eix: dict[str, dict] = defaultdict(lambda: {"n": 0, "n_ca": 0, "m": Counter(), "cat": defaultdict(Counter)})
    for d in (a, b):
        for k, r in d.items():
            e = eix[k]
            e["n"] += r["n"]
            e["n_ca"] += r["n_ca"]
            e["m"].update(r["m"])
            for nom, c in r["cat"].items():
                e["cat"][nom].update(c)
    return eix


def spelling(cat: Counter) -> int:
    """Canvis amb alguna categoria d'ortografia (el jutge no sempre escriu
    «fluency/spelling»: també «spelling», «grammar/spelling»...).

    >>> spelling(Counter({"fluency/spelling": 2, "spelling": 1, "fluency/grammar": 4}))
    3
    """
    return sum(v for k, v in cat.items() if "spelling" in k)


def principal(cat: Counter) -> str:
    """Categoria més freqüent.

    >>> principal(Counter({"fluency/grammar": 1, "accuracy/mistranslation": 3})), principal(Counter())
    ('accuracy/mistranslation', '')
    """
    return cat.most_common(1)[0][0] if cat else ""


def pct(m: int, n: int) -> str:
    return f"{m} ({100 * m / n:.0f} %)" if n else "—"


def taula(res: dict, presents: list[str], minim: int) -> list[str]:
    cols = [p for p in PASSADES if p in presents]
    deltes = [p for p in ("VA-val", "VA-cat") if p in presents]
    lin = ["| Parella (CA → VA) | n | " + " | ".join(cols) + "".join(f" | {p} − CA" for p in deltes) + " | «spelling» CA / VA-val / VA-cat | Categoria més freqüent VA-val / VA-cat |",
           "|---|---|" + "---|" * (len(cols) + len(deltes)) + "---|---|"]
    # Primer les que el jutge marca més en valencià que en català (mateixes frases).
    ordre = sorted(res.items(), key=lambda kv: (-(kv[1]["m"]["VA-val"] - kv[1]["m"]["CA"]), -kv[1]["n"]))
    for k, r in ordre:
        if r["n"] < minim and max([r["m"][p] for p in cols if p.startswith("VA")] or [0]) < 2:
            continue
        cel = []
        for p in cols:
            n = r["n_ca"] if p in ("CA", "X-CA") else r["n"]
            cel.append(pct(r["m"][p], n))
        cel += [f"{r['m'][p] - r['m']['CA']:+d}" for p in deltes]
        sp = " / ".join(str(spelling(r["cat"][p])) if p in presents else "—" for p in ("CA", "VA-val", "VA-cat"))
        pr = " / ".join(principal(r["cat"][p]) if p in presents else "—" for p in ("VA-val", "VA-cat"))
        lin.append(f"| {k} | {r['n']} | " + " | ".join(cel) + f" | {sp} | {pr} |")
    return lin


def resum(res: dict, presents: list[str]) -> list[str]:
    lin = ["| Passada | Canvis marcats | Sense insercions (comparable amb CA) | dels quals «spelling» "
           "| Formes distintes marcades |", "|---|---|---|---|---|"]
    for p in PASSADES:
        if p not in presents:
            lin.append(f"| {p} | (encara no hi ha fitxer) | | | |")
            continue
        n = sum(r["n_ca"] if p in ("CA", "X-CA") else r["n"] for r in res.values())
        m = sum(r["m"][p] for r in res.values())
        sp = sum(spelling(r["cat"][p]) for r in res.values())
        formes = sum(1 for r in res.values() if r["m"][p])
        sense = {k: r for k, r in res.items() if not k.startswith("∅ →")}
        n2 = sum(r["n_ca"] if p in ("CA", "X-CA") else r["n"] for r in sense.values())
        m2 = sum(r["m"][p] for r in sense.values())
        lin.append(f"| {p} | {pct(m, n)} | {pct(m2, n2)} | {sp if p[0] != 'X' else '—'} | {formes} |")
    return lin


def a_json(res: dict) -> dict:
    return {k: {"n": r["n"], "n_ca": r["n_ca"], "marcats": dict(r["m"]),
                "categories": {p: dict(c) for p, c in r["cat"].items()}} for k, r in res.items()}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--minim", type=int, default=3, help="ocurrències mínimes per a eixir en la taula si cap passada VA la marca 2 vegades")
    ap.add_argument("--eixida", type=Path, default=AQUI / "resultats" / "paraules")
    args = ap.parse_args(argv)

    totes, presents_tot, md, js = {}, None, [], {}
    md += ["# Paraules canviades per AVLizador que les mètriques marquen com a error", "",
           "Generat per `paraules.py`. Un canvi està «marcat» si algun tros d'error se li",
           "solapa (per posició). CA = jutge amb la hipòtesi catalana i l'etiqueta «Catalan»;",
           "VA-val = hipòtesi valenciana amb «Valencian»; VA-cat = la mateixa hipòtesi",
           "valenciana amb «Catalan» (prova 4); X-CA / X-VA = XCOMET-XL. Percentatge sobre",
           "les aparicions de la parella (en CA, sense comptar les insercions). Ordenat per",
           "VA-val − CA (canvis marcats de més en valencià, mateixes frases; en les",
           "insercions CA = 0). «spelling» = canvis amb algun tros",
           "d'una categoria que conté «spelling»; un canvi compta una vegada encara que el",
           "toquen diversos trossos (per això ix menys que els recomptes per tros del visor).", ""]
    for nom, cfg in TANDES.items():
        if not cfg["mostra"].exists():
            continue
        res, presents = tanda(cfg)
        totes[nom] = res
        presents_tot = presents if presents_tot is None else [p for p in presents_tot if p in presents]
        md += [f"## Tanda {nom}", "", *resum(res, presents), "", *taula(res, presents, args.minim), ""]
        js[nom] = {"passades": presents, "parelles": a_json(res)}
        print(f"Tanda {nom}: passades {', '.join(presents)}; {sum(r['n'] for r in res.values())} canvis, "
              f"{len(res)} parelles")
    if len(totes) == 2:
        res = fusiona(*totes.values())
        md += ["## Tandes A + B", "", *resum(res, presents_tot), "", *taula(res, presents_tot, args.minim), ""]
        js["A+B"] = {"passades": presents_tot, "parelles": a_json(res)}
    args.eixida.with_suffix(".md").write_text("\n".join(md), encoding="utf-8")
    args.eixida.with_suffix(".json").write_text(json.dumps(js, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"-> {args.eixida.with_suffix('.md')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
