"""prova7.py -- Criteris N2-N4 i K2 de la prova 7 (DECISIONS.md), que no
trau `analitza.py`: el jutge amb el prompt base, amb les etiquetes creuades
(7a), amb el prompt `norma` (7b) i amb el prompt `exemples` (7c), en les
mateixes frases de les tandes A i B.

Per a cada passada (variant x condició):

- Nota mitjana, % de frases sense cap tros d'error i trossos per frase (N3:
  ¿el jutge es torna cec?).
- Canvis d'AVLizador marcats (un canvi compta una vegada encara que el toquen
  diversos trossos, per posició, com `paraules.py`) i, d'estos, quants amb una
  categoria d'ortografia («spelling») (N2, K2).

Per a cada variant amb CA i VA (base, norma, exemples), l'**excés** per canvi
= «només VA» − «només CA» (com `frases_marcades.py`): VA marca la forma
valenciana i CA no marca la catalana, menys el cas contrari. Separat en
canvis d'un fenomen que ix en el paràgraf del prompt `norma` i els altres
(N4: ¿la norma només funciona en els fenòmens de la llista?). La
classificació és per regles sobre la parella de formes (`en_llista`), i és
aproximada: el N4 és descriptiu.

A més, CA − VA de la nota amb les dues tandes juntes (A + B, a posteriori,
com en les proves 3 i 4) per a cada variant i per a 7a (CA «Valencian» − VA
«Catalan»), amb IC per bootstrap i Wilcoxon.

Eixida: `resultats/prova7.{md,json}` (només agregats, sense frases: G8).

`--sense-per-a`: sense les frases on AVLizador va posar «per a» (ja no ho fa
des de la 3.0.0); eixida `resultats/prova7_sense_per_a.{md,json}`.

Ús (des de l'arrel del repositori):
    python experiments/biaix_metriques/prova7.py [--sense-per-a]
"""
from __future__ import annotations

import json
import statistics
import sys
from collections import Counter
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from analitza import bootstrap_ic, notes_jutge, te_per_a, wilcoxon  # noqa: E402
from paraules import marcats, spelling  # noqa: E402
from visor import DADES, RES, canvis_posicio, llig  # noqa: E402

J = "jutge_qwen3.6-35b-a3b"
TANDES = {
    "A": (DADES / "mostra_1000.jsonl", ""),
    "B": (DADES / "mostra_1000_b.jsonl", "_mostra_1000_b"),
}
# Passada -> (fitxer amb el sufix de la tanda, condició)
PASSADES = {
    "base CA": ("{J}_7376c969_t4096{s}.jsonl", "CA"),
    "base VA": ("{J}_7376c969_t4096{s}.jsonl", "VA"),
    "7a CA «Valencian»": ("{J}_7376c969_t4096{s}_etiqueta-Valencian.jsonl", "CA"),
    "7a VA «Catalan»": ("{J}_7376c969_t4096{s}_etiqueta-Catalan.jsonl", "VA"),
    "norma CA": ("{J}_706735e2_t4096{s}_prompt-norma.jsonl", "CA"),
    "norma VA": ("{J}_706735e2_t4096{s}_prompt-norma.jsonl", "VA"),
    "exemples CA": ("{J}_7527a4f2_t4096{s}_prompt-exemples.jsonl", "CA"),
    "exemples VA": ("{J}_7527a4f2_t4096{s}_prompt-exemples.jsonl", "VA"),
}
VARIANTS = ("base", "norma", "exemples")
# Comparació CA − VA (A + B): nom -> (passada CA, passada VA)
COMPARACIONS = {
    "base": ("base CA", "base VA"),
    "7a (CA «Valencian» − VA «Catalan»)": ("7a CA «Valencian»", "7a VA «Catalan»"),
    "norma": ("norma CA", "norma VA"),
    "exemples": ("exemples CA", "exemples VA"),
}

# Formes valencianes que el paràgraf de `norma` dona com a exemple (jutge.NORMA).
_FORMES_LLISTA = {
    "sigut", "este", "esta", "estos", "estes", "eixe", "eixa", "eixos", "eixes",
    "meua", "teua", "seua", "meues", "teues", "seues", "vos", "hui", "ací", "eixir",
    "xicotet", "xicoteta", "xicotets", "xicotetes", "faena", "faenes", "ferramenta",
    "ferramentes", "servici", "servicis", "agranar", "xiquet", "xiqueta", "xiquets",
    "xiquetes", "desenrotllament", "desenrotllaments", "fóra", "tindre", "vindre", "traure",
}


def en_llista(cat: str, va: str) -> bool:
    """Si la parella català -> valencià és d'un fenomen que ix en el paràgraf
    de `norma` (aproximat, per regles sobre les formes).

    >>> [en_llista(a, b) for a, b in [("", "a"), ("aquesta", "esta"), ("serveix", "servix"),
    ...  ("interès", "interés"), ("parlin", "parlen"), ("dues", "dos"), ("pogués", "poguera"),
    ...  ("penso", "pense"), ("obriu", "obrigueu"), ("gerro", "pitxer"), ("treure", "traure")]]
    [True, True, True, True, True, True, True, True, False, False, True]
    """
    cat, va = cat.lower(), va.lower()
    if not cat and va == "a":  # per a + infinitiu
        return True
    if va in _FORMES_LLISTA or (cat == "dues" and va == "dos"):
        return True
    for c, v in (("eix", "ix"), ("eixen", "ixen"), ("eixes", "ixes")):  # incoatius
        if cat.endswith(c) and va.endswith(v) and cat[:-len(c)] == va[:-len(v)]:
            return True
    if "è" in cat and cat.replace("è", "é") == va:  # e tancada
        return True
    for c, v in (("i", "e"), ("in", "en"), ("is", "es"), ("o", "e")):  # subjuntiu, 1a persona
        if cat.endswith(c) and va.endswith(v) and cat[:-len(c)] == va[:-len(v)]:
            return True
    if cat.endswith("és") and (va.endswith("ara") or va.endswith("era")):  # imperfet de subjuntiu
        return True
    return va.endswith("dre") and cat.endswith("nir")


def passada(files: list[dict], cond: str, mostra: list[dict]) -> dict:
    """Notes, trossos i canvis marcats d'una passada; `marques[id]` = índexs dels canvis tocats."""
    notes = {i: v for (i, c), v in notes_jutge(files).items() if c == cond}
    hyp = "ca_OPUS" if cond == "CA" else "va_OPUS"
    rang = "ra" if cond == "CA" else "rb"
    marques, n_canvis, n_marcats, n_sp, frases, per_id = {}, 0, 0, 0, [], {}
    for f in mostra:
        d = notes.get(f["id"])
        if d is None:
            continue
        canvis = canvis_posicio(f["ca_OPUS"], f["va_OPUS"])
        m = marcats(d["spans"], f[hyp], [c[rang] for c in canvis], "j")
        marques[f["id"]] = m
        n_canvis += len(canvis)
        n_marcats += len(m)
        n_sp += sum(1 for cats in m.values() if any("spelling" in c for c in cats))
        frases.append(d)
        per_id[f["id"]] = d["nota"]
    amb_nota = [d["nota"] for d in frases if d["nota"] is not None]
    return {
        "n": len(frases), "nota": statistics.mean(amb_nota) if amb_nota else None,
        "sense_errors": sum(not d["spans"] for d in frases) / len(frases),
        "trossos_frase": statistics.mean(len(d["spans"]) for d in frases),
        "canvis": n_canvis, "canvis_marcats": n_marcats, "spelling": n_sp, "marques": marques,
        "notes": per_id,
    }


def exces(ca: dict, va: dict, mostra: list[dict]) -> dict:
    """Excés «només VA» − «només CA» per canvi, en la llista de `norma` i fora."""
    comp = {g: Counter() for g in ("llista", "fora")}
    for f in mostra:
        if f["id"] not in ca["marques"] or f["id"] not in va["marques"]:
            continue
        mc, mv = ca["marques"][f["id"]], va["marques"][f["id"]]
        for k, c in enumerate(canvis_posicio(f["ca_OPUS"], f["va_OPUS"])):
            g = comp["llista" if en_llista(c["a"], c["b"]) else "fora"]
            g["n"] += 1
            g["nomes_VA"] += k in mv and k not in mc
            g["nomes_CA"] += k in mc and k not in mv
    return {g: {"n": c["n"], "nomes_VA": c["nomes_VA"], "nomes_CA": c["nomes_CA"],
                "exces": (c["nomes_VA"] - c["nomes_CA"]) / c["n"] if c["n"] else None}
            for g, c in comp.items()}


def main() -> int:
    sense_per_a = "--sense-per-a" in sys.argv[1:]
    js, L = {}, ["# Prova 7: criteris N2-N4 i K2", "",
                 "Generat per `prova7.py`. Canvis = canvis d'AVLizador en la hipòtesi; un canvi",
                 "està marcat si algun tros d'error li se solapa (per posició). «spelling» = canvis",
                 "marcats amb alguna categoria que conté «spelling». Excés = («només VA» − «només",
                 "CA») / canvis: la part de les marques que es deu a la forma valenciana.", ""]
    difs = {c: [] for c in COMPARACIONS}
    for tanda, (fmostra, sufix) in TANDES.items():
        mostra = llig(fmostra)
        if sense_per_a:
            n = len(mostra)
            mostra = [f for f in mostra if not te_per_a(f)]
            L += [f"Tanda {tanda} sense «per a»: {len(mostra)} frases de {n}.", ""]
        res = {}
        for nom, (patro, cond) in PASSADES.items():
            fitxer = RES / patro.format(J=J, s=sufix)
            if fitxer.exists():
                res[nom] = passada(llig(fitxer), cond, mostra)
        L += [f"## Tanda {tanda}", "",
              "| Passada | n | Nota mitjana | Sense errors | Trossos per frase | Canvis marcats | dels quals «spelling» |",
              "|---|---|---|---|---|---|---|"]
        for nom, r in res.items():
            L.append(f"| {nom} | {r['n']} | {r['nota']:.2f} | {r['sense_errors']:.1%} | {r['trossos_frase']:.2f} | "
                     f"{r['canvis_marcats']} / {r['canvis']} ({r['canvis_marcats'] / r['canvis']:.1%}) | "
                     f"{r['spelling']} |")
        L += ["", "| Variant | Fenòmens | Canvis | Només VA | Només CA | Excés |", "|---|---|---|---|---|---|"]
        excessos = {}
        for v in VARIANTS:
            if f"{v} CA" in res and f"{v} VA" in res:
                excessos[v] = e = exces(res[f"{v} CA"], res[f"{v} VA"], mostra)
                for g, nom_g in (("llista", "de la llista de `norma`"), ("fora", "fora de la llista")):
                    x = e[g]
                    L.append(f"| {v} | {nom_g} | {x['n']} | {x['nomes_VA']} | {x['nomes_CA']} | {x['exces']:.1%} |")
        L.append("")
        for c, (pca, pva) in COMPARACIONS.items():
            if pca in res and pva in res:
                nca, nva = res[pca]["notes"], res[pva]["notes"]
                difs[c] += [nca[i] - nva[i] for i in nca if nca[i] is not None and nva.get(i) is not None]
        js[tanda] = {"passades": {k: {c: v for c, v in r.items() if c not in ("marques", "notes")}
                                  for k, r in res.items()},
                     "exces": excessos}
    L += ["## Tandes A + B (a posteriori): CA − VA de la nota", "",
          "| Comparació | n | CA − VA | IC 95 % | Wilcoxon p |", "|---|---|---|---|---|"]
    js["A+B"] = {}
    for c, d in difs.items():
        if d:
            ic, p = bootstrap_ic(d), wilcoxon(d)
            js["A+B"][c] = {"n": len(d), "dif_mitjana": statistics.mean(d), "ic95": ic, "wilcoxon_p": p}
            L.append(f"| {c} | {len(d)} | {statistics.mean(d):.2f} | [{ic[0]:.2f}, {ic[1]:.2f}] | {p:.4f} |")
    L.append("")
    eix = AQUI / "resultats" / ("prova7_sense_per_a" if sense_per_a else "prova7")
    eix.with_suffix(".md").write_text("\n".join(L) + "\n", encoding="utf-8")
    eix.with_suffix(".json").write_text(json.dumps(js, ensure_ascii=False, indent=1), encoding="utf-8")
    print("\n".join(L))
    return 0


if __name__ == "__main__":
    sys.exit(main())
