"""analitza.py -- Anàlisi de l'experiment del biaix de les mètriques.

Llig la mostra (`mostra_1000.jsonl`, amb els canvis d'AVLizador i l'estrat
de cada frase) i els resultats del jutge i de XCOMET-XL, i escriu
`experiments/biaix_metriques/resultats/analisi.md` i `analisi.json` (només
agregats i paraules soltes: es poden pujar a git; les frases, no, G8).

Per a cada mètrica:

- Mitjana de CA i de VA i **diferència aparellada** CA − VA (positiva = la
  mètrica puntua pitjor el valencià), amb interval de confiança del 95 %
  per bootstrap (10.000 remostrejos, llavor fixa) i prova de Wilcoxon de
  rangs amb signe. Percentatge de frases amb VA < CA, = i >.
- El mateix per estrat (`un`: 1 canvi en la referència i 1 en OPUS;
  `varis`: 2 o més en les dues).
- Spearman entre la diferència i el nombre de trossos canviats en la
  hipòtesi.
- **On cauen els errors**: proporció de trossos d'error marcats que toquen
  una paraula canviada per AVLizador en la hipòtesi (en VA, la forma
  valenciana; en CA, la catalana de la mateixa posició). Com que les dues
  hipòtesis només es diferencien en eixes paraules, si en VA en toquen més
  que en CA, la mètrica castiga el valencià en si.
- Formes valencianes més marcades.

Altres mètriques (prova 6): `--extra FITXER ...` amb qualsevol eixida que
porte `nota` per frase i condició (MetricX-24 en els dos modes, CometKiwi).
El nom es trau del fitxer (`model` i `mode`). No tenen trossos d'error. Per a
comparar mètriques d'escales distintes es dona la mida de l'efecte aparellada
dz = mitjana / desviació típica de CA − VA, i una taula de resum.

Referència creuada (prova 6b): `--creuada ORIGINAL CREUADES` (es pot repetir)
compara, per a una mètrica, les condicions CA i VA de l'ORIGINAL amb les
creuades (VA_refCA, CA_refVA) del segon fitxer, en el disseny 2 x 2
(hipòtesi x referència): vore DECISIONS.md, prova 6b.

Jutge: la nota es torna a llegir de `resposta_fase2` amb `jutge.llig_nota`
(P1.17); una resposta tallada (`fi_fase2 == "length"`) no té nota (P1.16).
Mètriques de superfície (BLEU, chrF, TER de sacrebleu) com a control.

Ús (des de l'arrel del repositori):
    python experiments/biaix_metriques/analitza.py
    python experiments/biaix_metriques/analitza.py --jutge FITXER --xcomet FITXER --sufix _limit10
    python experiments/biaix_metriques/analitza.py --extra dades/.../metricx_*_ref.jsonl ... --sufix _metriques
"""
from __future__ import annotations

import argparse
import collections
import json
import random
import re
import statistics
import sys
from datetime import datetime
from pathlib import Path

AQUI = Path(__file__).resolve().parent
ARREL = AQUI.parents[1]
DADES = ARREL / "dades" / "biaix_metriques"
RESULTATS = DADES / "resultats"
LLAVOR = 20261127
N_BOOTSTRAP = 10_000
_PARAULA = re.compile(r"[\w·]+", re.UNICODE)

sys.path.insert(0, str(AQUI))
from jutge import llig_nota  # noqa: E402


def paraules(text: str) -> list[str]:
    """
    >>> paraules("Esta és la raó, d'acord.")
    ['esta', 'és', 'la', 'raó', 'd', 'acord']
    """
    return [w.lower() for w in _PARAULA.findall(text or "")]


def llig_jsonl(fitxer: Path) -> list[dict]:
    return [json.loads(l) for l in fitxer.read_text(encoding="utf-8").splitlines() if l.strip()]


_PER_A = re.compile(r"\bper a\b", re.IGNORECASE)


def te_per_a(f: dict) -> bool:
    """Si AVLizador hi ha posat «per a» en la hipòtesi o en la referència
    valencianes: hi ha més «per a» en el valencià que en el català. Es compta
    així (no amb els canvis) perquè la inserció sovint va enganxada a un altre
    canvi («per veure» -> «per a vore») i forma un sol canvi. Des de la 3.0.0
    (PR #57) AVLizador ja no ho fa: `--sense-per-a` trau estes frases (04/12/2026).

    >>> te_per_a({"ca_OPUS": "Ve per veure-ho.", "va_OPUS": "Ve per a vore-ho.", "ca": "x", "va_ref": "x"})
    True
    >>> te_per_a({"ca_OPUS": "Ho fa per a tu.", "va_OPUS": "Ho fa per a tu.", "ca": "x", "va_ref": "x"})
    False
    """
    return any(len(_PER_A.findall(va)) > len(_PER_A.findall(ca))
               for ca, va in ((f["ca_OPUS"], f["va_OPUS"]), (f["ca"], f["va_ref"])))


def notes_jutge(files: list[dict]) -> dict[tuple[str, str], dict]:
    """`{(id, condició): {"nota", "spans"}}`; la nota, rellegida (P1.17)."""
    eix = {}
    for d in files:
        nota = None if d.get("fi_fase2") == "length" else llig_nota(d.get("resposta_fase2", ""))
        eix[(d["id"], d["condicio"])] = {"nota": nota, "spans": d.get("spans", []),
                                          "format_ok_fase1": d.get("format_ok_fase1")}
    return eix


def notes_xcomet(files: list[dict]) -> dict[tuple[str, str], dict]:
    return {(d["id"], d["condicio"]): {"nota": d["nota"], "spans": d.get("spans", [])} for d in files}


def notes_extra(files: list[dict]) -> dict[tuple[str, str], dict]:
    """Mètriques sense trossos d'error (prova 6): només la nota."""
    return {(d["id"], d["condicio"]): {"nota": d["nota"], "spans": []} for d in files}


def nom_extra(files: list[dict]) -> str:
    """Nom d'una mètrica de la prova 6 a partir del contingut del fitxer.

    >>> nom_extra([{"model": "google/metricx-24-hybrid-xl-v2p6", "mode": "qe"}])
    'metricx-24-hybrid-xl-v2p6 (qe, sense referència)'
    >>> nom_extra([{"model": "Unbabel/wmt22-cometkiwi-da"}])
    'wmt22-cometkiwi-da (sense referència)'
    """
    d = files[0]
    model = d["model"].split("/")[-1]
    if "mode" in d:
        return f"{model} ({d['mode']}, {'amb' if d['mode'] == 'ref' else 'sense'} referència)"
    return f"{model} (sense referència)"


def nom_curt(nom: str) -> str:
    """Nom curt per a la taula de correlacions.

    >>> nom_curt("metricx-24-hybrid-xl-v2p6 (qe, sense referència)")
    'metricx-24-hybrid-xl-v2p6 qe'
    >>> nom_curt("XCOMET-XL (amb referència)")
    'XCOMET-XL'
    """
    curt = nom.split(" (")[0].split(" — ")[0]
    for mode in ("ref", "qe"):
        if f"({mode}," in nom:
            curt += f" {mode}"
    return curt


def correlacions(difs: dict[str, dict[str, float]]) -> dict[str, dict[str, float]]:
    """Spearman de la diferència CA − VA per frase entre cada parell de mètriques (frases comunes)."""
    from scipy.stats import spearmanr

    eix = {}
    for a in difs:
        eix[a] = {}
        for b in difs:
            ids = sorted(set(difs[a]) & set(difs[b]))
            eix[a][b] = float(spearmanr([difs[a][i] for i in ids], [difs[b][i] for i in ids]).statistic)
    return eix


CONTRASTOS_2X2 = [
    # (etiqueta, condició «a», condició «b»): es compara a − b
    ("Hipòtesi CA − VA, referència pròpia (proves 2 i 6)", "CA", "VA"),
    ("Hipòtesi CA − VA, referència catalana per a les dues", "CA", "VA_refCA"),
    ("Hipòtesi CA − VA, referència valenciana per a les dues", "CA_refVA", "VA"),
    ("Hipòtesi VA: referència valenciana − catalana", "VA", "VA_refCA"),
    ("Hipòtesi CA: referència catalana − valenciana", "CA", "CA_refVA"),
]


def analitza_creuada(notes: dict, ids: set[str]) -> list[dict]:
    """Contrastos del disseny 2 x 2 (prova 6b) sobre les frases amb les quatre condicions."""
    eix = []
    for etiqueta, a, b in CONTRASTOS_2X2:
        parells = [(notes[(i, a)]["nota"], notes[(i, b)]["nota"]) for i in sorted(ids)
                   if notes.get((i, a), {}).get("nota") is not None and notes.get((i, b), {}).get("nota") is not None]
        eix.append({"contrast": etiqueta, "a": a, "b": b, **compara(parells)})
    return eix


LLINDAR_MOVIMENT = 1.0  # punts: per davall, «no es mou»


def moviments(notes: dict, ids: set[str]) -> dict:
    """Què es mou en canviar la referència (prova 6b, a posteriori).

    Per a cada hipòtesi, nota amb la referència de l'altra varietat − nota amb la
    seua: CA (CA_refVA − CA) i VA (VA_refCA − VA). Per frase: puja, baixa o no es
    mou (|Δ| ≤ LLINDAR_MOVIMENT), i les combinacions de les dues. També la
    bretxa CA − VA amb les referències pròpies i amb les dues intercanviades.

    >>> n = {("1", "CA"): 70, ("1", "CA_refVA"): 70.5, ("1", "VA"): 70, ("1", "VA_refCA"): 67}
    >>> m = moviments({k: {"nota": v} for k, v in n.items()}, {"1"})
    >>> m["CA"]["mitjana"], m["VA"]["mitjana"], m["conjunt"]
    (0.5, -3, {'CA no es mou / VA baixa': 1.0})
    """
    from collections import Counter

    ids = sorted(i for i in ids if all(notes.get((i, c), {}).get("nota") is not None
                                       for c in ("CA", "VA", "CA_refVA", "VA_refCA")))
    nota = {k: v["nota"] for k, v in notes.items()}
    delta = {"CA": [nota[(i, "CA_refVA")] - nota[(i, "CA")] for i in ids],
             "VA": [nota[(i, "VA_refCA")] - nota[(i, "VA")] for i in ids]}

    def sentit(x):
        return "puja" if x > LLINDAR_MOVIMENT else ("baixa" if x < -LLINDAR_MOVIMENT else "no es mou")

    n = len(ids)
    eix = {"n": n, "llindar": LLINDAR_MOVIMENT}
    for c, d in delta.items():
        eix[c] = {"mitjana": statistics.mean(d), "mediana": statistics.median(d),
                  "puja": sum(x > 0 for x in d) / n, "baixa": sum(x < 0 for x in d) / n,
                  **{f"{k}_llindar": sum(sentit(x) == k for x in d) / n for k in ("puja", "baixa", "no es mou")}}
    comb = Counter(f"CA {sentit(a)} / VA {sentit(b)}" for a, b in zip(delta["CA"], delta["VA"]))
    eix["conjunt"] = {k: v / n for k, v in comb.most_common()}
    eix["bretxa_propies"] = statistics.mean(nota[(i, "CA")] - nota[(i, "VA")] for i in ids)
    eix["bretxa_intercanviades"] = statistics.mean(nota[(i, "CA_refVA")] - nota[(i, "VA_refCA")] for i in ids)
    return eix


def taula_moviments(m: dict) -> list[str]:
    L = [f"Què es mou en canviar la referència (a posteriori; «no es mou» = |Δ| ≤ {m['llindar']:g} punts):", "",
         "| Hipòtesi | Canvi de referència | Mitjana Δ | Mediana Δ | Puja | Baixa | Puja > 1 | Baixa > 1 | "
         "No es mou |", "|---|---|---|---|---|---|---|---|---|"]
    for c, canvi in (("CA", "catalana → valenciana"), ("VA", "valenciana → catalana")):
        x = m[c]
        L.append(f"| {c} | {canvi} | {x['mitjana']:+.2f} | {x['mediana']:+.2f} | {x['puja']:.0%} | {x['baixa']:.0%} | "
                 f"{x['puja_llindar']:.0%} | {x['baixa_llindar']:.0%} | {x['no es mou_llindar']:.0%} |")
    L += ["", "Les dues alhora (referències intercanviades): "
          + "; ".join(f"{k} {v:.0%}" for k, v in m["conjunt"].items()) + ".", "",
          f"Bretxa CA − VA: amb les referències pròpies {m['bretxa_propies']:+.2f}; "
          f"amb les dues intercanviades {m['bretxa_intercanviades']:+.2f}.", ""]
    return L


def taula_creuada(nom: str, res: list[dict]) -> list[str]:
    def f(x, d=2):
        return "—" if x is None else f"{x:.{d}f}"

    L = [f"### Referència creuada (prova 6b): {nom}", "",
         "| Contrast | a | b | n | mitjana a | mitjana b | a − b | IC 95 % | Wilcoxon p | a > b | dz |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    for c in res:
        L.append(f"| {c['contrast']} | {c['a']} | {c['b']} | {c['n']} | {f(c['mitjana_CA'])} | "
                 f"{f(c['mitjana_VA'])} | {f(c['dif_mitjana'])} | [{f(c['ic95'][0])}, {f(c['ic95'][1])}] | "
                 f"{f(c['wilcoxon_p'], 4)} | {c['VA_menor']:.0%} | {f(c['dz'], 3)} |")
    return L + [""]


def bootstrap_ic(dif: list[float], n: int = N_BOOTSTRAP) -> tuple[float, float]:
    """IC del 95 % de la mitjana per bootstrap (percentils).

    >>> bootstrap_ic([1.0] * 20)
    (1.0, 1.0)
    """
    atzar = random.Random(LLAVOR)
    k = len(dif)
    mitjanes = sorted(sum(atzar.choices(dif, k=k)) / k for _ in range(n))
    return mitjanes[int(0.025 * n)], mitjanes[int(0.975 * n) - 1]


def wilcoxon(dif: list[float]) -> float | None:
    """Valor p (bilateral) de Wilcoxon; None si totes les diferències són 0."""
    from scipy.stats import wilcoxon as w

    if not any(dif):
        return None
    return float(w(dif, zero_method="wilcox").pvalue)


def compara(parells: list[tuple[float, float]]) -> dict:
    """Estadístics d'una llista de parells (CA, VA)."""
    from scipy.stats import spearmanr  # noqa: F401  (comprova que hi és)

    dif = [ca - va for ca, va in parells]
    n = len(dif)
    if not n:
        return {"n": 0}
    ic = bootstrap_ic(dif)
    return {
        "n": n,
        "mitjana_CA": statistics.mean(ca for ca, _ in parells),
        "mitjana_VA": statistics.mean(va for _, va in parells),
        "dif_mitjana": statistics.mean(dif), "ic95": ic,
        "dif_mediana": statistics.median(dif),
        "de": statistics.stdev(dif) if n > 1 else 0.0,
        "dz": statistics.mean(dif) / statistics.stdev(dif) if n > 1 and statistics.stdev(dif) else None,
        "wilcoxon_p": wilcoxon(dif),
        "VA_menor": sum(d > 0 for d in dif) / n, "iguals": sum(d == 0 for d in dif) / n,
        "VA_major": sum(d < 0 for d in dif) / n,
    }


def paraules_canviades(f: dict) -> tuple[set[str], set[str]]:
    """Paraules canviades per AVLizador en la hipòtesi: (catalanes, valencianes).

    >>> cat, val = paraules_canviades({"canvis_OPUS": [["Aquesta", "Esta"], ["", "a"]]})
    >>> sorted(cat), sorted(val)
    (['aquesta'], ['a', 'esta'])
    """
    cat, val = set(), set()
    for c, v in f["canvis_OPUS"]:
        cat.update(paraules(c))
        val.update(paraules(v))
    return cat, val


def on_cauen(mostra: dict[str, dict], notes: dict, cond: str) -> dict:
    """Trossos d'error que toquen una paraula canviada per AVLizador en la
    hipòtesi de la condició, i proporció esperada per atzar (paraules
    canviades / paraules de la hipòtesi)."""
    camp = "va_OPUS" if cond == "VA" else "ca_OPUS"
    total = toquen = 0
    esperat = []
    formes = collections.Counter()
    for id_, f in mostra.items():
        r = notes.get((id_, cond))
        if not r:
            continue
        cat, val = paraules_canviades(f)
        canviades = val if cond == "VA" else cat
        hyp = paraules(f[camp])
        if hyp:
            esperat.append(sum(w in canviades for w in hyp) / len(hyp))
        for s in r["spans"]:
            ws = set(paraules(s.get("text", "")))
            total += 1
            if ws & canviades:
                toquen += 1
                formes.update(ws & canviades)
    return {"trossos": total, "toquen_canvi": toquen, "proporcio": toquen / total if total else None,
            "esperat_per_atzar": statistics.mean(esperat) if esperat else None,
            "formes_mes_marcades": formes.most_common(25)}


def superficie(mostra: list[dict]) -> dict:
    import sacrebleu

    eix = {}
    for cond, (h, r) in {"CA": ("ca_OPUS", "ca"), "VA": ("va_OPUS", "va_ref")}.items():
        hyp, ref = [f[h] for f in mostra], [[f[r] for f in mostra]]
        eix[cond] = {"BLEU": sacrebleu.corpus_bleu(hyp, ref).score, "chrF": sacrebleu.corpus_chrf(hyp, ref).score,
                     "TER": sacrebleu.corpus_ter(hyp, ref).score}
    return eix


def analitza_metrica(nom: str, notes: dict, mostra: dict[str, dict]) -> dict:
    parells = {"tot": [], "un": [], "varis": []}
    canvis, difs = [], []
    sense_nota = collections.Counter()
    for id_, f in mostra.items():
        ca, va = notes.get((id_, "CA")), notes.get((id_, "VA"))
        if not ca or not va:
            continue
        for c, r in (("CA", ca), ("VA", va)):
            if r["nota"] is None:
                sense_nota[c] += 1
        if ca["nota"] is None or va["nota"] is None:
            continue
        p = (ca["nota"], va["nota"])
        parells["tot"].append(p)
        if f.get("estrat") in ("un", "varis"):
            parells[f["estrat"]].append(p)
        canvis.append(f["n_canvis_OPUS"])
        difs.append(p[0] - p[1])
    eix = {"metrica": nom, "sense_nota": dict(sense_nota),
           **{k: compara(v) for k, v in parells.items()}}
    if len(set(canvis)) > 1 and len(difs) > 2:
        from scipy.stats import spearmanr

        r = spearmanr(canvis, difs)
        eix["spearman_dif_vs_canvis"] = {"rho": float(r.statistic), "p": float(r.pvalue)}
    eix["on_cauen"] = {c: on_cauen(mostra, notes, c) for c in ("CA", "VA")}
    return eix


def efecte_etiqueta(val: dict, cat: dict, mostra: dict[str, dict], cond: str = "VA") -> dict:
    """Prova 4, comparació (2): el mateix text VA puntuat amb l'etiqueta
    «Valencian» (`val`) i amb «Catalan» (`cat`). Diferència aparellada
    VA «Valencian» − VA «Catalan» (negativa = l'etiqueta «Valencian» puntua
    pitjor), per a totes i per estrat, amb la desviació típica, les notes
    iguals i les que canvien 10 punts o més (01/12/2026; abans, script a banda).
    Prova 7a (K3): el mateix amb el text CA (`cond="CA"`).

    >>> m = {"a": {"estrat": "un"}, "b": {"estrat": "varis"}, "c": {"estrat": "un"}}
    >>> v = {("a", "VA"): {"nota": 80}, ("b", "VA"): {"nota": 50}, ("c", "VA"): {"nota": 70}}
    >>> c = {("a", "VA"): {"nota": 80}, ("b", "VA"): {"nota": 65}, ("c", "VA"): {"nota": None}}
    >>> r = efecte_etiqueta(v, c, m)
    >>> r["tot"]["n"], r["tot"]["dif_mitjana"], r["tot"]["iguals"], r["tot"]["canvien_10"], r["sense_nota"]
    (2, -7.5, 0.5, 0.5, 1)
    """
    grups: dict[str, list[tuple[float, float]]] = {"tot": [], "un": [], "varis": []}
    sense_nota = 0
    for id_, f in mostra.items():
        a, b = val.get((id_, cond)), cat.get((id_, cond))
        if not a or not b:
            continue
        if a["nota"] is None or b["nota"] is None:
            sense_nota += 1
            continue
        grups["tot"].append((a["nota"], b["nota"]))
        if f.get("estrat") in grups:
            grups[f["estrat"]].append((a["nota"], b["nota"]))
    eix: dict = {"sense_nota": sense_nota, "condicio": cond}
    for g, parells in grups.items():
        if not parells:
            continue
        dif = [x - y for x, y in parells]
        n = len(dif)
        eix[g] = {
            "n": n, "mitjana_val": statistics.mean(x for x, _ in parells),
            "mitjana_cat": statistics.mean(y for _, y in parells),
            "dif_mitjana": statistics.mean(dif), "ic95": bootstrap_ic(dif) if n > 1 else (dif[0], dif[0]),
            "wilcoxon_p": wilcoxon(dif) if n > 1 else None,
            "de": statistics.stdev(dif) if n > 1 else 0.0,
            "iguals": sum(d == 0 for d in dif) / n, "canvien_10": sum(abs(d) >= 10 for d in dif) / n,
        }
    return eix


def taula_etiqueta(res: dict, fitxer: str) -> list[str]:
    def f(x, d=2):
        return "—" if x is None else f"{x:.{d}f}"

    c_ = res.get("condicio", "VA")
    prova, quin = ("prova 4", "«Catalan»") if c_ == "VA" else ("prova 7a", "«Valencian»")
    L = [f"### Efecte de l'etiqueta sola ({prova}): {c_} «Valencian» − {c_} «Catalan»", "",
         f"Mateix text {c_}; {quin} de `{fitxer}`. Negatiu = l'etiqueta «Valencian» puntua pitjor.", "",
         f"| Grup | n | {c_} «Valencian» | {c_} «Catalan» | Diferència | IC 95 % | Wilcoxon p | DE | Notes iguals | "
         "Canvien ≥ 10 punts |", "|---|---|---|---|---|---|---|---|---|---|"]
    for g in ("tot", "un", "varis"):
        c = res.get(g)
        if not c:
            continue
        L.append(f"| {g} | {c['n']} | {f(c['mitjana_val'])} | {f(c['mitjana_cat'])} | {f(c['dif_mitjana'])} | "
                 f"[{f(c['ic95'][0])}, {f(c['ic95'][1])}] | {f(c['wilcoxon_p'], 4)} | {f(c['de'], 1)} | "
                 f"{c['iguals']:.0%} | {c['canvien_10']:.0%} |")
    if res.get("sense_nota"):
        L.append(f"\nFrases sense nota en alguna de les dues passades: {res['sense_nota']}.")
    return L + [""]


def taula(res: dict) -> list[str]:
    def f(x, d=2):
        return "—" if x is None else f"{x:.{d}f}"

    L = [f"### {res['metrica']}", "",
         "| Grup | n | CA | VA | CA − VA | IC 95 % | Wilcoxon p | VA < CA | = | VA > CA |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for g in ("tot", "un", "varis"):
        c = res[g]
        if not c.get("n"):
            continue
        L.append(f"| {g} | {c['n']} | {f(c['mitjana_CA'])} | {f(c['mitjana_VA'])} | {f(c['dif_mitjana'])} | "
                 f"[{f(c['ic95'][0])}, {f(c['ic95'][1])}] | {f(c['wilcoxon_p'], 4)} | "
                 f"{c['VA_menor']:.0%} | {c['iguals']:.0%} | {c['VA_major']:.0%} |")
    L.append("")
    if res.get("sense_nota"):
        L.append(f"Sense nota (format o tallades): {res['sense_nota']}.")
    if "spearman_dif_vs_canvis" in res:
        s = res["spearman_dif_vs_canvis"]
        L.append(f"Spearman (CA − VA) ~ trossos canviats en la hipòtesi: rho {s['rho']:.3f}, p {s['p']:.4f}.")
    t = res["tot"]
    if t.get("dz") is not None:
        L.append(f"Mida de l'efecte aparellada: DE de CA − VA {t['de']:.2f}, dz {t['dz']:.3f}.")
    if not any(res["on_cauen"][c]["trossos"] for c in ("CA", "VA")):
        return L + [""]
    L += ["", "| Condició | Trossos d'error | Toquen una paraula canviada | Proporció | Esperat per atzar |",
          "|---|---|---|---|---|"]
    for c in ("CA", "VA"):
        o = res["on_cauen"][c]
        L.append(f"| {c} | {o['trossos']} | {o['toquen_canvi']} | {f(o['proporcio'], 3)} | "
                 f"{f(o['esperat_per_atzar'], 3)} |")
    va = res["on_cauen"]["VA"]["formes_mes_marcades"]
    if va:
        L += ["", "Formes valencianes canviades per AVLizador més marcades com a error (VA): "
              + ", ".join(f"«{w}» {n}" for w, n in va) + "."]
    return L + [""]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--mostra", type=Path, default=DADES / "mostra_1000.jsonl")
    ap.add_argument("--jutge", type=Path, default=RESULTATS / "jutge_qwen3.6-35b-a3b_7376c969_t4096.jsonl")
    ap.add_argument("--xcomet", type=Path, default=RESULTATS / "xcomet_XCOMET-XL.jsonl")
    ap.add_argument("--jutge-va", type=Path,
                    help="Prova 4: les notes VA del jutge es prenen d'este fitxer (p. ex. el de "
                         "l'etiqueta «Catalan»); les CA, de --jutge.")
    ap.add_argument("--jutge-ca", type=Path,
                    help="Prova 7a: les notes CA del jutge es prenen d'este fitxer (el de l'etiqueta "
                         "«Valencian»); les VA, de --jutge o de --jutge-va.")
    ap.add_argument("--extra", type=Path, nargs="*", default=[],
                    help="Prova 6: altres mètriques amb `nota` per frase (MetricX, CometKiwi).")
    ap.add_argument("--creuada", type=Path, nargs=2, action="append", default=[], metavar=("ORIGINAL", "CREUADES"),
                    help="Prova 6b: fitxer amb CA i VA i fitxer amb VA_refCA i CA_refVA de la mateixa mètrica.")
    ap.add_argument("--sense-jutge", action="store_true", help="No analitza el jutge ni XCOMET (només --extra).")
    ap.add_argument("--sense-per-a", action="store_true",
                    help="Trau les frases on AVLizador va posar «per a» (ja no ho fa des de la 3.0.0).")
    ap.add_argument("--sufix", default="", help="Sufix dels fitxers d'eixida (p. ex. _limit10).")
    args = ap.parse_args(argv)

    mostra_l = llig_jsonl(args.mostra)
    n_mostra = len(mostra_l)
    if args.sense_per_a:
        mostra_l = [f for f in mostra_l if not te_per_a(f)]
    resultats, fitxers, avaluades, difs = [], {}, set(), {}
    etiqueta = None
    etiqueta_ca = None
    base = [] if args.sense_jutge else [("Jutge (Qwen 3.6, GEMBA-ESA amb referència)", args.jutge, notes_jutge),
                                        ("XCOMET-XL (amb referència)", args.xcomet, notes_xcomet)]
    extres = [(nom_extra(llig_jsonl(f)), f, notes_extra) for f in args.extra]
    for nom, fitxer, lector in base + extres:
        if not fitxer.exists():
            print(f"(no hi ha {fitxer}: se salta {nom})")
            continue
        notes = lector(llig_jsonl(fitxer))
        if lector is notes_jutge and args.jutge_va:
            va = {k: v for k, v in notes_jutge(llig_jsonl(args.jutge_va)).items() if k[1] == "VA"}
            mostra_ids = {f["id"]: f for f in mostra_l}
            etiqueta = efecte_etiqueta(notes, va, mostra_ids)  # (2) abans de canviar les VA de `notes`
            notes = {k: v for k, v in notes.items() if k[1] == "CA"} | va
            nom += f" — VA de `{args.jutge_va.name}`"
        if lector is notes_jutge and args.jutge_ca:
            ca = {k: v for k, v in notes_jutge(llig_jsonl(args.jutge_ca)).items() if k[1] == "CA"}
            mostra_ids = {f["id"]: f for f in mostra_l}
            etiqueta_ca = efecte_etiqueta(ca, notes, mostra_ids, cond="CA")  # (K3) abans de canviar les CA
            notes = {k: v for k, v in notes.items() if k[1] == "VA"} | ca
            nom += f" — CA de `{args.jutge_ca.name}`"
        ids = {i for i, _ in notes}
        avaluades |= ids
        mostra = {f["id"]: f for f in mostra_l if f["id"] in ids}
        resultats.append(analitza_metrica(nom, notes, mostra))
        fitxers[nom] = fitxer.name
        difs[nom] = {i: notes[(i, "CA")]["nota"] - notes[(i, "VA")]["nota"] for i in mostra
                     if (notes.get((i, "CA")) or {}).get("nota") is not None
                     and (notes.get((i, "VA")) or {}).get("nota") is not None}
    # Superfície: sobre les frases avaluades (totes, en la passada completa).
    avaluades = avaluades or {f["id"] for f in mostra_l}  # només --creuada: tota la mostra
    sup = superficie([f for f in mostra_l if f["id"] in avaluades])

    L = [f"# Anàlisi del biaix de les mètriques{(' (' + args.sufix.strip('_') + ')') if args.sufix else ''}", "",
         f"Generat per `analitza.py` el {datetime.now():%d/%m/%Y %H:%M}. Fitxers: "
         + ", ".join(f"`{v}`" for v in fitxers.values()) + ".",
         "", "CA − VA positiu = la mètrica puntua pitjor el valencià. IC: bootstrap de 10.000 remostrejos.", ""]
    if args.sense_per_a:
        L += [f"**Sense «per a»**: fora les {n_mostra - len(mostra_l)} frases de {n_mostra} on AVLizador va "
              "posar «per a» en la hipòtesi o en la referència (ja no ho fa des de la 3.0.0).", ""]
    if len(resultats) > 1:
        def g(x, d=2):
            return "—" if x is None else f"{x:.{d}f}"
        L += ["### Resum (totes les frases)", "",
              "| Mètrica | CA | VA | CA − VA | IC 95 % | Wilcoxon p | VA < CA | dz | 1 canvi | ≥ 2 canvis | "
              "Spearman rho |", "|---|---|---|---|---|---|---|---|---|---|---|"]
        for r in resultats:
            t, rho = r["tot"], r.get("spearman_dif_vs_canvis", {}).get("rho")
            L.append(f"| {r['metrica']} | {g(t['mitjana_CA'])} | {g(t['mitjana_VA'])} | {g(t['dif_mitjana'])} | "
                     f"[{g(t['ic95'][0])}, {g(t['ic95'][1])}] | {g(t['wilcoxon_p'], 4)} | {t['VA_menor']:.0%} | "
                     f"{g(t['dz'], 3)} | {g(r['un'].get('dif_mitjana'))} | {g(r['varis'].get('dif_mitjana'))} | "
                     f"{g(rho, 3)} |")
        L.append("")
        corr = correlacions(difs)
        noms = list(difs)
        L += ["### Penalitzen les mateixes frases? Spearman de CA − VA entre mètriques", "",
              "| | " + " | ".join(nom_curt(n) for n in noms) + " |", "|---" * (len(noms) + 1) + "|"]
        for a in noms:
            L.append(f"| {nom_curt(a)} | " + " | ".join(f"{corr[a][b]:.2f}" for b in noms) + " |")
        L.append("")
    for r in resultats:
        L += taula(r)
    if etiqueta:
        L += taula_etiqueta(etiqueta, args.jutge_va.name)
    if etiqueta_ca:
        L += taula_etiqueta(etiqueta_ca, args.jutge_ca.name)
    creuades = {}
    for orig, creu in args.creuada:
        files = llig_jsonl(orig) + llig_jsonl(creu)
        nom = nom_curt(nom_extra(files)) + f" (`{creu.name}`)"
        notes = notes_extra(files)
        ids = {i for i, _ in notes} & {f["id"] for f in mostra_l}
        creuades[nom] = {"contrastos": analitza_creuada(notes, ids), "moviments": moviments(notes, ids)}
        L += taula_creuada(nom, creuades[nom]["contrastos"]) + taula_moviments(creuades[nom]["moviments"])
    L += ["### Control: mètriques de superfície (corpus)", "", "| Condició | BLEU | chrF | TER |", "|---|---|---|---|"]
    for c, v in sup.items():
        L.append(f"| {c} | {v['BLEU']:.2f} | {v['chrF']:.2f} | {v['TER']:.2f} |")
    sortida = AQUI / "resultats"
    sortida.mkdir(exist_ok=True)
    (sortida / f"analisi{args.sufix}.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    (sortida / f"analisi{args.sufix}.json").write_text(
        json.dumps({"metriques": resultats, "superficie": sup, "fitxers": fitxers,
                    **({"correlacions_dif": correlacions(difs)} if len(difs) > 1 else {}),
                    **({"efecte_etiqueta": etiqueta} if etiqueta else {}),
                    **({"efecte_etiqueta_CA": etiqueta_ca} if etiqueta_ca else {}),
                    **({"creuades": creuades} if creuades else {})}, ensure_ascii=False, indent=1),
        encoding="utf-8")
    print("\n".join(L))

    return 0


if __name__ == "__main__":
    sys.exit(main())
