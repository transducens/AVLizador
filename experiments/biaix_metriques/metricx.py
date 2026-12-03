"""metricx.py -- MetricX-24 (híbrid) per a l'experiment del biaix de les
mètriques. Vore DECISIONS.md (prova 6).

Condicions (les mateixes que el jutge i XCOMET; `xcomet.CONDICIONS`):

    CA: src `en`, mt `ca_OPUS`, ref `ca`
    VA: src `en`, mt `va_OPUS`, ref `va_ref`

Amb `--creuades` (prova 6b) puntua les condicions creuades de
`xcomet.CREUADES` (VA_refCA, CA_refVA), només en mode ref (el qe no veu la
referència).

El model híbrid puntua en dos modes amb els mateixos pesos:

    ref: "source: {src} candidate: {mt} reference: {ref}"
    qe:  "source: {src} candidate: {mt}"   (sense referència)

Codi del model: `metricx24.models.MT5ForRegression` del repositori oficial
(github.com/google-research/metricx, clonat en `--metricx-dir`). La
preparació de l'entrada és la de `metricx24/predict.py`: es lleva l'últim
token (EOS) i la puntuació és el logit de `<extra_id_10>` del primer pas del
descodificador, tallat a [0, 25].

MetricX dona un ERROR (0 = perfecta, 25 = pitjor). Es guarda tal qual
(`puntuacio`) i, perquè l'anàlisi siga la mateixa que la de les altres
mètriques (més alt = millor), també `nota` = 100 − 4 · puntuacio (0-100).

Eixida (fora de git; G8):
`dades/biaix_metriques/resultats/metricx_<model>_<mode>[_<mostra>][_limitN].jsonl`.

Ús (en Abaco, venv ~/venvs/comet; vore metricx.sh):
    python metricx.py [--modes ref qe] [--limit 10] [--mostra ...]
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from datetime import datetime
from pathlib import Path

from xcomet import CONDICIONS, CREUADES, MOSTRA, RESULTATS, mostres

MAX_LONGITUD = 1536  # la de MetricX-24 (README del repositori)


def entrada(m: dict, mode: str) -> str:
    """
    >>> entrada({"src": "a", "mt": "b", "ref": "c"}, "ref")
    'source: a candidate: b reference: c'
    >>> entrada({"src": "a", "mt": "b", "ref": "c"}, "qe")
    'source: a candidate: b'
    """
    text = f"source: {m['src']} candidate: {m['mt']}"
    return text + (f" reference: {m['ref']}" if mode == "ref" else "")


def nota(puntuacio: float) -> float:
    """MetricX (0 millor, 25 pitjor) -> 0-100, més alt millor.

    >>> nota(0.0), nota(25.0), nota(2.5)
    (100.0, 0.0, 90.0)
    """
    return round(100 - 4 * puntuacio, 4)


def nom_eixida(model: str, mode: str, mostra: Path, limit: int | None, creuades: bool = False) -> Path:
    """
    >>> nom_eixida("google/metricx-24-hybrid-xl-v2p6", "qe", MOSTRA, None).name
    'metricx_metricx-24-hybrid-xl-v2p6_qe.jsonl'
    >>> nom_eixida("m/x", "ref", Path("mostra_1000_b.jsonl"), 10).name
    'metricx_x_ref_mostra_1000_b_limit10.jsonl'
    >>> nom_eixida("m/x", "ref", Path("mostra_1000_b.jsonl"), None, creuades=True).name
    'metricx_x_ref_mostra_1000_b_creuades.jsonl'
    """
    sufix = "" if mostra.name == MOSTRA.name else f"_{mostra.stem}"
    sufix += "_creuades" if creuades else ""
    sufix += f"_limit{limit}" if limit else ""
    return RESULTATS / f"metricx_{model.split('/')[-1]}_{mode}{sufix}.jsonl"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--model", default="google/metricx-24-hybrid-xl-v2p6")
    ap.add_argument("--tokenitzador", default="google/mt5-xl")
    ap.add_argument("--metricx-dir", type=Path, default=Path.home() / "metricx")
    ap.add_argument("--modes", nargs="+", choices=["ref", "qe"], default=["ref", "qe"])
    ap.add_argument("--mostra", type=Path, default=MOSTRA)
    ap.add_argument("--limit", type=int)
    ap.add_argument("--lot", type=int, default=8)
    ap.add_argument("--memoria-gpu", default="7GiB",
                    help="Màxim de pesos per GPU en repartir el model (accelerate)")
    ap.add_argument("--creuades", action="store_true",
                    help="Prova 6b: condicions creuades (hipòtesi amb la referència de l'altra varietat), mode ref.")
    args = ap.parse_args(argv)
    condicions = CREUADES if args.creuades else CONDICIONS
    if args.creuades:
        args.modes = ["ref"]

    import torch
    import transformers

    sys.path.insert(0, str(args.metricx_dir))
    from metricx24 import models

    frases = [json.loads(l) for l in args.mostra.read_text(encoding="utf-8").splitlines() if l.strip()]
    frases = frases[: args.limit] if args.limit else frases
    ngpu = torch.cuda.device_count()
    print(f"Carregant {args.model} (fp32, {ngpu} GPU); transformers {transformers.__version__}, "
          f"torch {torch.__version__}", flush=True)
    tok = transformers.AutoTokenizer.from_pretrained(args.tokenitzador)
    # fp32: mT5 en fp16 desborda, i les GPU d'Abaco (Turing) no fan bf16.
    model = models.MT5ForRegression.from_pretrained(args.model, dtype=torch.float32)
    if ngpu > 1:
        # Es carrega en la CPU i després es reparteix: carregar-lo directament
        # amb device_map ompli una GPU de més i falla (RTX 2080 Ti, 11 GB).
        from accelerate import dispatch_model, infer_auto_device_map
        mapa = infer_auto_device_map(model, max_memory={i: args.memoria_gpu for i in range(ngpu)},
                                     no_split_module_classes=model._no_split_modules)
        model = dispatch_model(model, mapa)
    else:
        model.to("cuda" if ngpu else "cpu")
    model.eval()
    primer = next(model.parameters()).device

    RESULTATS.mkdir(parents=True, exist_ok=True)
    for mode in args.modes:
        eixida = nom_eixida(args.model, mode, args.mostra, args.limit, args.creuades)
        with eixida.open("w", encoding="utf-8") as fo:
            for cond in condicions:
                t = time.time()
                m = mostres(frases, cond)
                ids = [tok(entrada(x, mode), max_length=MAX_LONGITUD, truncation=True)["input_ids"][:-1]
                       for x in m]
                ordre = sorted(range(len(ids)), key=lambda i: len(ids[i]))
                punts = [0.0] * len(ids)
                with torch.no_grad():
                    for k in range(0, len(ordre), args.lot):
                        lot = ordre[k: k + args.lot]
                        enc = tok.pad({"input_ids": [ids[i] for i in lot]}, return_tensors="pt")
                        # use_cache=False: un sol pas del descodificador; amb la
                        # memòria cau de transformers >= 4.5x l'atenció creuada
                        # falla (el codi oficial és per a la 4.30).
                        pred = model(input_ids=enc["input_ids"].to(primer),
                                     attention_mask=enc["attention_mask"].to(primer),
                                     use_cache=False).predictions
                        for i, p in zip(lot, pred.float().cpu().tolist()):
                            punts[i] = p
                for f, mo, p, ii in zip(frases, m, punts, ids):
                    fo.write(json.dumps({
                        "id": f["id"], "condicio": cond, "mode": mode, "src": mo["src"],
                        "ref": mo["ref"] if mode == "ref" else None, "hyp": mo["mt"],
                        "puntuacio": round(p, 4), "nota": nota(p), "tokens": len(ii),
                        "model": args.model, "precisio": "fp32",
                        "data": datetime.now().isoformat(timespec="seconds"),
                    }, ensure_ascii=False) + "\n")
                print(f"  {mode} {cond}: {len(m)} segments, MetricX mitjana {sum(punts) / len(punts):.3f} "
                      f"(nota {nota(sum(punts) / len(punts)):.2f}; {time.time() - t:.0f} s)", flush=True)
        print(f"-> {eixida}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
