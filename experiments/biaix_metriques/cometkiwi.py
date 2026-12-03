"""cometkiwi.py -- CometKiwi (sense referència: original + hipòtesi) per a
l'experiment del biaix de les mètriques. Vore DECISIONS.md (prova 6).

Condicions (les de `xcomet.CONDICIONS`, sense la referència):

    CA: src `en`, mt `ca_OPUS`
    VA: src `en`, mt `va_OPUS`

Es guarda la nota (0-100, més alt = millor). CometKiwi no dona trossos
d'error.

Eixida (fora de git; G8):
`dades/biaix_metriques/resultats/cometkiwi_<model>[_<mostra>][_limitN].jsonl`.

Ús (en Abaco, venv ~/venvs/comet; vore cometkiwi.sh):
    python cometkiwi.py [--model Unbabel/wmt22-cometkiwi-da] [--limit 10]
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from datetime import datetime
from pathlib import Path

from xcomet import CONDICIONS, MOSTRA, RESULTATS, mostres


def nom_eixida(model: str, mostra: Path, limit: int | None) -> Path:
    """
    >>> nom_eixida("Unbabel/wmt22-cometkiwi-da", MOSTRA, None).name
    'cometkiwi_wmt22-cometkiwi-da.jsonl'
    >>> nom_eixida("Unbabel/wmt23-cometkiwi-da-xl", Path("mostra_1000_b.jsonl"), 10).name
    'cometkiwi_wmt23-cometkiwi-da-xl_mostra_1000_b_limit10.jsonl'
    """
    sufix = "" if mostra.name == MOSTRA.name else f"_{mostra.stem}"
    sufix += f"_limit{limit}" if limit else ""
    return RESULTATS / f"cometkiwi_{model.split('/')[-1]}{sufix}.jsonl"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--model", default="Unbabel/wmt22-cometkiwi-da")
    ap.add_argument("--mostra", type=Path, default=MOSTRA)
    ap.add_argument("--limit", type=int)
    ap.add_argument("--precisio", choices=["fp32", "fp16"], default="fp32")
    ap.add_argument("--lot", type=int, default=16)
    args = ap.parse_args(argv)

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

    RESULTATS.mkdir(parents=True, exist_ok=True)
    eixida = nom_eixida(args.model, args.mostra, args.limit)
    with eixida.open("w", encoding="utf-8") as fo:
        for cond in CONDICIONS:
            t = time.time()
            m = [{"src": x["src"], "mt": x["mt"]} for x in mostres(frases, cond)]
            pred = model.predict(m, batch_size=args.lot, gpus=1, progress_bar=False)
            for f, mo, nota in zip(frases, m, pred["scores"]):
                fo.write(json.dumps({
                    "id": f["id"], "condicio": cond, "src": mo["src"], "hyp": mo["mt"],
                    "nota": round(float(nota) * 100, 4),
                    "model": args.model, "precisio": args.precisio,
                    "data": datetime.now().isoformat(timespec="seconds"),
                }, ensure_ascii=False) + "\n")
            mitjana = sum(pred["scores"]) / len(pred["scores"]) * 100
            print(f"  {cond}: {len(m)} segments, mitjana {mitjana:.2f} ({time.time() - t:.0f} s)", flush=True)
    print(f"-> {eixida}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
