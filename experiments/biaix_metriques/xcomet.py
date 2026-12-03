"""xcomet.py -- XCOMET-XL amb referència (mode complet: original + hipòtesi +
referència) per a l'experiment del biaix de les mètriques. Vore DECISIONS.md
(prova 2).

Condicions (les mateixes que el jutge):

    CA: src `en`, mt `ca_OPUS`, ref `ca`
    VA: src `en`, mt `va_OPUS`, ref `va_ref`

Condicions creuades (prova 6b, `--creuades`): la mateixa hipòtesi amb la
referència de l'altra varietat, per a completar el disseny 2 x 2 (hipòtesi
CA/VA x referència CA/VA):

    VA_refCA: src `en`, mt `va_OPUS`, ref `ca`
    CA_refVA: src `en`, mt `ca_OPUS`, ref `va_ref`

Cada segment es puntua per separat (XCOMET no barreja segments dins d'un
lot). Es guarda la nota (0-100) i els trossos d'error que marca XCOMET-XL.

Eixida (fora de git; G8): `dades/biaix_metriques/resultats/xcomet_<model>[_creuades].jsonl`.

Ús (en caimán, venv ~/venvs/comet; vore xcomet.sh):
    python xcomet.py [--limit 10] [--precisio fp32] [--creuades]
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from datetime import datetime
from pathlib import Path

ARREL = Path(__file__).resolve().parents[2]
MOSTRA = ARREL / "dades" / "biaix_metriques" / "mostra_1000.jsonl"
RESULTATS = ARREL / "dades" / "biaix_metriques" / "resultats"
CONDICIONS = {"CA": ("ca_OPUS", "ca"), "VA": ("va_OPUS", "va_ref")}
CREUADES = {"VA_refCA": ("va_OPUS", "ca"), "CA_refVA": ("ca_OPUS", "va_ref")}
TOTES = CONDICIONS | CREUADES


def mostres(frases: list[dict], cond: str) -> list[dict]:
    """
    >>> mostres([{"en": "e", "ca": "r", "ca_OPUS": "h", "va_ref": "vr", "va_OPUS": "vh"}], "VA")
    [{'src': 'e', 'mt': 'vh', 'ref': 'vr'}]
    >>> mostres([{"en": "e", "ca": "r", "ca_OPUS": "h", "va_ref": "vr", "va_OPUS": "vh"}], "VA_refCA")
    [{'src': 'e', 'mt': 'vh', 'ref': 'r'}]
    """
    hyp, ref = TOTES[cond]
    return [{"src": f["en"], "mt": f[hyp], "ref": f[ref]} for f in frases]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--model", default="Unbabel/XCOMET-XL")
    ap.add_argument("--mostra", type=Path, default=MOSTRA)
    ap.add_argument("--limit", type=int)
    ap.add_argument("--precisio", choices=["fp32", "fp16", "bf16"], default="fp32")
    ap.add_argument("--lot", type=int, default=16)
    ap.add_argument("--creuades", action="store_true",
                    help="Prova 6b: només les condicions creuades (hipòtesi amb la referència de l'altra varietat).")
    args = ap.parse_args(argv)
    condicions = CREUADES if args.creuades else CONDICIONS

    import torch
    from comet import download_model, load_from_checkpoint
    import comet

    frases = [json.loads(l) for l in args.mostra.read_text(encoding="utf-8").splitlines() if l.strip()]
    frases = frases[: args.limit] if args.limit else frases
    print(f"Carregant {args.model} ({args.precisio}); unbabel-comet {comet.__version__}, torch {torch.__version__}",
          flush=True)
    model = load_from_checkpoint(download_model(args.model))
    if args.precisio == "fp16":
        model = model.half()
    elif args.precisio == "bf16":
        model = model.to(torch.bfloat16)

    RESULTATS.mkdir(parents=True, exist_ok=True)
    # Una mostra distinta de la per defecte va al seu fitxer (no xafa l'altre).
    sufix = "" if args.mostra.name == MOSTRA.name else f"_{args.mostra.stem}"
    sufix += "_creuades" if args.creuades else ""
    sufix += (f"_limit{args.limit}" if args.limit else "")
    eixida = RESULTATS / f"xcomet_{args.model.split('/')[-1]}{sufix}.jsonl"
    with eixida.open("w", encoding="utf-8") as fo:
        for cond in condicions:
            t = time.time()
            m = mostres(frases, cond)
            pred = model.predict(m, batch_size=args.lot, gpus=1, progress_bar=False)
            spans = (pred.get("metadata") or {}).get("error_spans") or [[] for _ in m]
            for f, mo, nota, sp in zip(frases, m, pred["scores"], spans):
                fo.write(json.dumps({
                    "id": f["id"], "condicio": cond, "src": mo["src"], "ref": mo["ref"], "hyp": mo["mt"],
                    "nota": round(float(nota) * 100, 4),
                    "spans": [{"text": s.get("text"), "severity": s.get("severity"),
                               "confidence": round(float(s.get("confidence", 0)), 4),
                               "start": s.get("start"), "end": s.get("end")} for s in sp],
                    "model": args.model, "precisio": args.precisio,
                    "data": datetime.now().isoformat(timespec="seconds"),
                }, ensure_ascii=False) + "\n")
            mitjana = sum(pred["scores"]) / len(pred["scores"]) * 100
            print(f"  {cond}: {len(m)} segments, mitjana {mitjana:.2f} ({time.time() - t:.0f} s)", flush=True)
    print(f"-> {eixida}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
