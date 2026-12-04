"""per_a.py -- Quantes frases porten un «per a» posat per AVLizador i quantes
voltes el jutge el marca (04/12/2026).

AVLizador va convertir «per» + infinitiu en «per a» en les mostres; des de la
3.0.0 (PR #57) ja no ho fa. Per a cada tanda compta les frases amb més «per a»
en el valencià que en el català (hipòtesi i referència, com
`analitza.te_per_a`) i, en les frases amb «per a» afegit en la hipòtesi i per
a cada variant del prompt (base, `norma`, `exemples`, i VA «Catalan» de la
prova 4):

- VA: frases amb algun tros d'error que se solapa amb el «per a».
- CA: frases amb algun tros d'error que se solapa amb el «per» del mateix lloc
  (sovint el tros és llarg i tapa tota la frase verbal també en català, per un
  error de la traducció d'OPUS-MT, no pel «per a»).
- Només VA, només CA i l'excés = només VA − només CA (el que es deu al «per a»).
- Trossos curts (≤ 3 paraules) sobre el «per a» en VA: els que marquen la
  construcció mateixa («per a establir»).
- Gravetat i categoria dels trossos sobre el «per a» en VA.

Eixida: `resultats/per_a.{md,json}` (només agregats, sense frases: G8).

Ús (des de l'arrel del repositori):
    python experiments/biaix_metriques/per_a.py
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from analitza import notes_jutge  # noqa: E402
from visor import DADES, RES, canvis_posicio, llig, localitza  # noqa: E402

J = "jutge_qwen3.6-35b-a3b"
PER_A = re.compile(r"\bper a\b", re.IGNORECASE)
TANDES = {"A": ("mostra_1000.jsonl", ""), "B": ("mostra_1000_b.jsonl", "_mostra_1000_b")}
# Variant -> (fitxer, condicions)
VARIANTS = {
    "base": ("{J}_7376c969_t4096{s}.jsonl", ("VA", "CA")),
    "VA «Catalan» (prova 4)": ("{J}_7376c969_t4096{s}_etiqueta-Catalan.jsonl", ("VA",)),
    "norma": ("{J}_706735e2_t4096{s}_prompt-norma.jsonl", ("VA", "CA")),
    "exemples": ("{J}_7527a4f2_t4096{s}_prompt-exemples.jsonl", ("VA", "CA")),
}


def n_per_a(text: str) -> int:
    """>>> n_per_a("Per a tu i per a vore-ho; perà")
    2
    """
    return len(PER_A.findall(text))


def rangs_va(f: dict) -> list[list[int]]:
    return [[m.start(), m.end()] for m in PER_A.finditer(f["va_OPUS"])]


def rangs_ca(f: dict) -> list[list[int]]:
    """El «per» català on el valencià posa «per a».

    >>> rangs_ca({"ca_OPUS": "Ve per veure-ho.", "va_OPUS": "Ve per a vore-ho."})
    [[3, 6]]
    """
    eix = []
    for c in canvis_posicio(f["ca_OPUS"], f["va_OPUS"]):
        if re.match(r"a\b", c["b"]) or PER_A.search(c["b"]):
            p = f["ca_OPUS"].lower().rfind("per", 0, c["ra"][0] + 4)
            if p >= 0:
                eix.append([p, p + 3])
    return eix


def trossos(rang: list[int], spans: list[dict], text: str) -> list[dict]:
    eix = []
    for s in spans:
        r = localitza(s["text"], text)
        if r and r[0] < rang[1] and rang[0] < r[1]:
            eix.append(s)
    return eix


def main() -> int:
    js, L = {}, ["# «per a» posat per AVLizador: frases i marques del jutge", "",
                 "Generat per `per_a.py`. VA = el «per a» dins d'algun tros d'error; CA = el «per»",
                 "del mateix lloc dins d'algun tros. Excés = només VA − només CA (frases). Tros curt =",
                 "≤ 3 paraules. Només frases amb «per a» afegit en la hipòtesi.", ""]
    for t, (fm, suf) in TANDES.items():
        mostra = llig(DADES / fm)
        hyp = [f for f in mostra if n_per_a(f["va_OPUS"]) > n_per_a(f["ca_OPUS"])]
        ref = [f for f in mostra if n_per_a(f["va_ref"]) > n_per_a(f["ca"])]
        ih, ir = {f["id"] for f in hyp}, {f["id"] for f in ref}
        occ = sum(n_per_a(f["va_OPUS"]) - n_per_a(f["ca_OPUS"]) for f in hyp)
        res = {"frases": len(mostra), "hipotesi": len(hyp), "per_a_hipotesi": occ,
               "referencia": len(ref), "alguna": len(ih | ir), "les_dues": len(ih & ir), "variants": {}}
        L += [f"## Tanda {t}", "",
              f"{len(mostra)} frases. «per a» afegit en la hipòtesi: {len(hyp)} frases ({occ} «per a»); "
              f"en la referència: {len(ref)}; en alguna de les dues: {len(ih | ir)}; en les dues: {len(ih & ir)}.", "",
              "| Variant | VA marcat | CA marcat | Només VA | Només CA | Excés | VA, tros curt | Gravetat VA (minor / major) | Categories VA |",
              "|---|---|---|---|---|---|---|---|---|"]
        for nom, (pat, conds) in VARIANTS.items():
            fp = RES / pat.format(J=J, s=suf)
            if not fp.exists():
                continue
            nj = notes_jutge(llig(fp))
            c, sev, cat = Counter(), Counter(), Counter()
            for f in hyp:
                dv = nj.get((f["id"], "VA"))
                dc = nj.get((f["id"], "CA")) if "CA" in conds else None
                if not dv or ("CA" in conds and not dc):
                    continue
                c["n"] += 1
                sv = [s for r in rangs_va(f) for s in trossos(r, dv["spans"], f["va_OPUS"])]
                v = bool(sv)
                c["VA"] += v
                c["curt"] += any(len(s["text"].split()) <= 3 for s in sv)
                for s in sv:
                    sev[s.get("severity", "?")] += 1
                    cat[s.get("category", "?")] += 1
                if dc is not None:
                    k = any(trossos(r, dc["spans"], f["ca_OPUS"]) for r in rangs_ca(f))
                    c["CA"] += k
                    c["nomes_VA"] += v and not k
                    c["nomes_CA"] += k and not v
            n = c["n"]
            fila = {"n": n, "VA": c["VA"], "curt": c["curt"], "gravetat": dict(sev),
                    "categories": dict(cat.most_common(5))}
            if "CA" in conds:
                fila.update(CA=c["CA"], nomes_VA=c["nomes_VA"], nomes_CA=c["nomes_CA"],
                            exces=c["nomes_VA"] - c["nomes_CA"])
            res["variants"][nom] = fila
            pc = lambda x: f"{x} ({100 * x / n:.0f} %)"  # noqa: E731
            cats = ", ".join(f"{k} {v}" for k, v in cat.most_common(3))
            if "CA" in conds:
                ex = fila["exces"]
                L.append(f"| {nom} | {pc(c['VA'])} | {pc(c['CA'])} | {c['nomes_VA']} | {c['nomes_CA']} | "
                         f"{ex:+d} ({100 * ex / n:+.0f} %) | {c['curt']} | {sev['minor']} / {sev['major']} | {cats} |")
            else:
                L.append(f"| {nom} | {pc(c['VA'])} | — | — | — | — | {c['curt']} | {sev['minor']} / {sev['major']} | {cats} |")
        L.append("")
        js[t] = res
    eix = AQUI / "resultats" / "per_a"
    eix.with_suffix(".md").write_text("\n".join(L), encoding="utf-8")
    eix.with_suffix(".json").write_text(json.dumps(js, ensure_ascii=False, indent=1), encoding="utf-8")
    print("\n".join(L))
    return 0


if __name__ == "__main__":
    sys.exit(main())
