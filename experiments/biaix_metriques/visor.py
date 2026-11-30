"""visor.py -- Dades del visor HTML de l'experiment del biaix de les mètriques.

Per a cada tanda (mostra + resultats del jutge i de XCOMET + `analisi*.json`)
escriu, en `dades/biaix_metriques/visor/` (fora de git: porta les frases, G8):

- `dades.json`: per frase, els textos (original anglés, referències i
  hipòtesis CA/VA), els canvis d'AVLizador amb la seua POSICIÓ en cada text,
  i les notes i els trossos d'error de les dues mètriques, també amb posició
  i amb `toca` = el tros se solapa amb una paraula canviada per AVLizador.
  Més el resum de `analitza.py` (IC i Wilcoxon) de cada tanda.
- `respostes_<tanda>.json`: les respostes completes del jutge (fases 1 i 2),
  que el visor carrega només quan cal.

El cruament per posició (i no per paraula soltes, com `analitza.py`) evita
que la «a» de «per a» compte com a tocada quan el jutge marca una altra «a».

La pàgina és `visor.html` (s'hi publica com a Artifact amb estos dos fitxers).

Ús (des de l'arrel del repositori):
    python experiments/biaix_metriques/visor.py
"""
from __future__ import annotations

import difflib
import json
import re
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
ARREL = AQUI.parents[1]
DADES = ARREL / "dades" / "biaix_metriques"
RES = DADES / "resultats"
EIXIDA = DADES / "visor"

sys.path.insert(0, str(AQUI))
from jutge import llig_nota  # noqa: E402

# Tanda -> fitxers. Les que encara no tenen resultats se salten.
TANDES = {
    "a": {"nom": "Tanda A (27/11)", "mostra": DADES / "mostra_1000.jsonl",
          "jutge": RES / "jutge_qwen3.6-35b-a3b_7376c969_t4096.jsonl", "xcomet": RES / "xcomet_XCOMET-XL.jsonl",
          "analisi": AQUI / "resultats" / "analisi.json"},
    "b": {"nom": "Tanda B (30/11)", "mostra": DADES / "mostra_1000_b.jsonl",
          "jutge": RES / "jutge_qwen3.6-35b-a3b_7376c969_t4096_mostra_1000_b.jsonl",
          "xcomet": RES / "xcomet_XCOMET-XL_mostra_1000_b.jsonl",
          "analisi": AQUI / "resultats" / "analisi_b.json"},
}
_TOKEN = re.compile(r"[\w·]+|[^\w\s]", re.UNICODE)


def canvis_posicio(abans: str, despres: str) -> list[dict]:
    """Canvis per paraules (mateix algorisme que `prepara.canvis`) amb la
    posició en els dos textos. Una inserció té amplada 0 en `abans`.

    >>> canvis_posicio("per fer-ho", "per a fer-ho")
    [{'a': '', 'b': 'a', 'ra': [4, 4], 'rb': [4, 5]}]
    >>> canvis_posicio("Aquesta és", "Esta és")
    [{'a': 'Aquesta', 'b': 'Esta', 'ra': [0, 7], 'rb': [0, 4]}]
    """
    ta, tb = list(_TOKEN.finditer(abans)), list(_TOKEN.finditer(despres))
    sa, sb = [m.group() for m in ta], [m.group() for m in tb]

    def rang(toks, text, i1, i2):
        if i2 > i1:
            return [toks[i1].start(), toks[i2 - 1].end()]
        p = toks[i1].start() if i1 < len(toks) else len(text)
        return [p, p]

    eix = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(a=sa, b=sb, autojunk=False).get_opcodes():
        if op != "equal":
            eix.append({"a": " ".join(sa[i1:i2]), "b": " ".join(sb[j1:j2]),
                        "ra": rang(ta, abans, i1, i2), "rb": rang(tb, despres, j1, j2)})
    return eix


def localitza(tros: str, text: str) -> list[int] | None:
    """Posició del tros en el text (primera aparició; si no, sense majúscules;
    si no, sense cometes ni punt final). None si no hi és.

    >>> localitza("Esta", "Hui. Esta és"), localitza("ESTA", "esta"), localitza("x", "a")
    ([5, 9], [0, 4], None)
    """
    for t in (tros, tros.strip("\"'“”«» .")):
        if not t:
            continue
        i = text.find(t)
        if i < 0:
            i = text.lower().find(t.lower())
        if i >= 0:
            return [i, i + len(t)]
    return None


def toca(rang: list[int] | None, canvis: list[list[int]]) -> list[int]:
    """Índexs dels canvis (amb amplada) que se solapen amb el rang.

    >>> toca([0, 5], [[3, 6], [6, 8], [2, 2]])
    [0]
    """
    if not rang:
        return []
    return [k for k, (s, e) in enumerate(canvis) if e > s and rang[0] < e and s < rang[1]]


def llig(fitxer: Path) -> list[dict]:
    return [json.loads(l) for l in fitxer.read_text(encoding="utf-8").splitlines() if l.strip()]


def tanda(clau: str, cfg: dict) -> tuple[dict, dict] | None:
    if not all(cfg[k].exists() for k in ("mostra", "jutge", "xcomet")):
        print(f"Tanda {clau}: falten fitxers, se salta.")
        return None
    jutge = {(d["id"], d["condicio"]): d for d in llig(cfg["jutge"])}
    xcomet = {(d["id"], d["condicio"]): d for d in llig(cfg["xcomet"])}
    frases, respostes = [], {}
    for f in llig(cfg["mostra"]):
        c_hyp = canvis_posicio(f["ca_OPUS"], f["va_OPUS"])
        c_ref = canvis_posicio(f["ca"], f["va_ref"])
        assert [[c["a"], c["b"]] for c in c_hyp] == f["canvis_OPUS"], f["id"]
        rangs = {"CA": [c["ra"] for c in c_hyp], "VA": [c["rb"] for c in c_hyp]}
        hyp = {"CA": f["ca_OPUS"], "VA": f["va_OPUS"]}
        reg = {"id": f["id"], "e": f["estrat"], "en": f["en"], "rc": f["ca"], "rv": f["va_ref"],
               "hc": f["ca_OPUS"], "hv": f["va_OPUS"],
               "ch": [[c["a"], c["b"], c["ra"], c["rb"]] for c in c_hyp],
               "cr": [[c["a"], c["b"], c["ra"], c["rb"]] for c in c_ref], "j": {}, "x": {}}
        for cond in ("CA", "VA"):
            d = jutge.get((f["id"], cond))
            if d:
                nota = None if d.get("fi_fase2") == "length" else llig_nota(d.get("resposta_fase2", ""))
                spans = []
                for s in d.get("spans", []):
                    r = localitza(s["text"], hyp[cond])
                    spans.append([s["severity"], s["category"], s["text"], r, toca(r, rangs[cond])])
                reg["j"][cond] = {"n": nota, "s": spans, "ok": bool(d.get("format_ok_fase1"))}
                respostes.setdefault(f["id"], {})[cond] = [d.get("resposta_fase1", ""), d.get("resposta_fase2", "")]
            d = xcomet.get((f["id"], cond))
            if d:
                spans = []
                for s in d.get("spans", []):
                    r = [s["start"], s["end"]] if s.get("start") is not None else localitza(s["text"], hyp[cond])
                    spans.append([s["severity"], s["confidence"], s["text"], r, toca(r, rangs[cond])])
                reg["x"][cond] = {"n": d["nota"], "s": spans}
        frases.append(reg)
    resum = json.loads(cfg["analisi"].read_text(encoding="utf-8")) if cfg["analisi"].exists() else None
    print(f"Tanda {clau}: {len(frases)} frases, {len(respostes)} amb respostes del jutge.")
    return {"nom": cfg["nom"], "mostra": cfg["mostra"].name, "resum": resum, "frases": frases}, respostes


def main() -> int:
    EIXIDA.mkdir(parents=True, exist_ok=True)
    totes = {}
    for clau, cfg in TANDES.items():
        r = tanda(clau, cfg)
        if r:
            totes[clau], respostes = r
            (EIXIDA / f"respostes_{clau}.json").write_text(json.dumps(respostes, ensure_ascii=False),
                                                         encoding="utf-8")
    (EIXIDA / "dades.json").write_text(json.dumps({"tandes": totes}, ensure_ascii=False, separators=(",", ":")),
                                       encoding="utf-8")
    for p in sorted(EIXIDA.iterdir()):
        print(f"  {p.name}: {p.stat().st_size / 1e6:.1f} MB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
