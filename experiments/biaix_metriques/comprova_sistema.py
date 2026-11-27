"""comprova_sistema.py -- Comprova que la conversió de la mostra amb el motor
sol (la de `prepara.py`, en Windows sense KenLM) és la mateixa que la del
sistema complet d'AVLizador (motor + KenLM). Vore DECISIONS.md, P0.8.

En caimán (CPU; venv amb kenlm i el model descarregat):
    ~/venvs/avlizador/bin/python comprova_sistema.py
Si alguna frase dona distint, l'escriu i acaba amb codi 1.
"""
from __future__ import annotations

import json
import sys
import warnings
from pathlib import Path

ARREL = Path(__file__).resolve().parents[2]
MOSTRA = ARREL / "dades" / "biaix_metriques" / "mostra_1000.jsonl"


def main() -> int:
    from avlizador.traductor_cat_val import AvisSenseModelLlengua, translate_cat_val

    # Sense KenLM, translate_cat_val avisa i fa el motor sol: que pete.
    warnings.simplefilter("error", AvisSenseModelLlengua)
    from avlizador.traductor_cat_val.model_llengua.kenlm import kenlm_disponible

    if not kenlm_disponible():
        print("ERROR: KenLM no disponible: no es comprovaria res", file=sys.stderr)
        return 2
    frases = [json.loads(l) for l in MOSTRA.read_text(encoding="utf-8").splitlines() if l.strip()]
    distintes = 0
    for f in frases:
        for cat, va in (("ca", "va_ref"), ("ca_OPUS", "va_OPUS")):
            sistema = translate_cat_val(f[cat])
            if sistema != f[va]:
                distintes += 1
                print(f"{f['id']} {cat}\n  motor:   {f[va]}\n  sistema: {sistema}")
    print(f"{len(frases) * 2} textos, {distintes} distints")
    return 1 if distintes else 0


if __name__ == "__main__":
    sys.exit(main())
