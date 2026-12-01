"""
compara_models.py -- Compara FLOR-760M amb KenLM i fastText en la decisió
de les paraules ambigües del sistema cat->val (10/11/2026; pla en la
memòria del projecte: substituir FLOR per un model més lleuger en CPU).

El sistema ja accepta qualsevol "puntuador" amb `logprob(frase) ->
(puntuació, n)`: el motor construïx les frases valencianes completes de
cada candidat i guanya la de més puntuació (amb `Criteri`: marge i què es
queda per defecte). Ací cada model és un puntuador:

| clau            | puntuació d'una frase                                  |
|-----------------|--------------------------------------------------------|
| `flor`          | log P(frase) de FLOR-760M (el sistema actual)          |
| `kenlm_cat`     | − log P_cat (gana la MENYS probable en català; idea de l'usuari) |
| `kenlm_cat30`   | ídem amb el model del 30 % de MaCoCu (efecte de la grandària) |
| `kenlm_val`     | log P_val (KenLM valencià, totes les frases del filtre) |
| `kenlm_val_net` | log P_val (KenLM valencià net: ≥ 2 marcadors o el seu document) |
| `kenlm_val_net_dogv` | ídem, més el DOGV 2025-2026 filtrat (documents de GD ≥ 0,8; `dogv_apunt/prepara_dogv.py`) |
| `diff`          | log P_val − log P_cat (el que més guanya en valencià)  |
| `diff_net`      | ídem amb el valencià net                               |
| `fasttext`      | logit(val) − logit(cat) del classificador (sense la saturació de `predict`) |
| `kenlm_lemes`   | log P del KenLM de LEMES (12/11/2026, experiment): la frase passada a lemes (`model_llengua/lemes.py`) |
| `kenlm_lemes_c1` | ídem + el classificador de "cop" (camí C1) |
| `kenlm_mescla_c1` | log P del KenLM de formes + log P del de lemes, + classificador de "cop" |
| `kenlm_o6_c1`, `kenlm_o7_c1`, `kenlm_o8_c1` | el KenLM del sistema (`valencia_net_dogv`, mateix text i poda) d'ordre 6, 7 o 8 en lloc de 5, + classificador (16/11/2026; `prova_ordres.sh`) |
| `kenlm_dogv2_c1` | KenLM amb més text (16/11/2026; `prova_corpus.sh`): MaCoCu net + el DOGV nou sencer (2025-2026, +5.413 documents), + classificador |
| `kenlm_dogv2_avl_c1` | ídem + la AVL (sense els documents ni les frases dels benchmarks; `termes_ambigus.py`) |
| `kenlm_dogv2_avl_ua_c1` | ídem + les notícies de la UA (frases de GD ≥ 0,8) |
| `kenlm_dogv2_sint_c1`, `kenlm_dogv2_sint3_c1` | el KenLM del sistema 2.0.1 (`valencia_net_dogv2`) + les frases sintètiques d'homògrafs (`dades/sintetic_homografs/`, 25/11/2026; `prova_sintetic.sh`), una vegada o tres (la poda lleva els n-grames que només hi són una vegada) |
| `kenlm_dogv2_sint_fs_c1`, `kenlm_dogv2_sint3_fs_c1` | els mateixos KenLM amb sintètic, però amb la taula de freqüències del sistema (`valencia_net_dogv2_freq.json`): separa el que aporta el KenLM del que canvia el prior (26/11/2026) |
| `kenlm_dogv2_sintb3_fs_c1` | ídem amb el sintètic equilibrat x3 (+ reeixida adjectiu, manca nom, rentadores, panotxa de l'horta de Múrcia; sense gandula), taula del sistema (26/11/2026) |
| `kenlm_lemes_ref_dogv2_sintv2_3_fs_c1` | l'opció amb lemes de la 2.0.1 (`kenlm_lemes_ref_dogv2_c1`) amb el sintètic v2 x3 lematitzat, i la taula de freqüències de lemes del sistema (01/12/2026; `LEMES=1 prova_sintetic_obert.sh`) |
| `kenlm_dogv2_sintv2_3_fs_c1`, `kenlm_dogv2_sintv12_3_fs_c1` | ídem amb el sintètic v2 (01/12/2026, `dades/sintetic_homografs_obert/corpus/`) x3, i amb v1 (el de `sintb3`) + v2 x3; taula del sistema (`prova_sintetic_obert.sh`) |
| `kenlm_lemes_tot_dogv2`, `kenlm_lemes_tot_dogv2_c1`, `kenlm_mescla_tot_dogv2_c1` | ídem, però amb TOT el text a lema, també les candidates i les que concorden (`LematitzadorLM(tot=True)`); el prior, de la taula de formes de la 2.0.0 (20/11/2026; `TOT=1 prova_lemes_dogv2.sh`) |
| `kenlm_lemes_dogv2`, `kenlm_lemes_dogv2_c1`, `kenlm_mescla_dogv2_c1` | com `kenlm_lemes*` i `kenlm_mescla_c1`, però amb el text del sistema 2.0.0 (`valencia_net_dogv2`) passat a lemes; la mescla, amb el KenLM de formes de la 2.0.0 (20/11/2026; `prova_lemes_dogv2.sh`) |
| `kenlm_lemes_ref_dogv2`, `kenlm_lemes_tot_ref_dogv2` (+ `_c1`), `kenlm_mescla_ref_dogv2_c1`, `kenlm_mescla_tot_ref_dogv2_c1` | els mateixos, però amb el context lematitzat UNA vegada, sobre la frase del motor (`KenLMLemes(referencia=True)`, 23/11/2026; `REF=1 prova_lemes_dogv2.sh`) |

Els models `*_c1` es comparen amb el criteri del sistema KenLM
(`CRITERI_KENLM`: marge 3, la catalana per defecte, λ 1,5 / 0,75 en les
col·lisions, λ 1,25 en els irresolubles, desempat < 2 amb el
classificador); des del 23/11/2026 també la resta de KenLM, amb el mateix
criteri sense desempat (abans, `Criteri()`: marge 2, λ 0,5, i el "criteri
del sistema" dels KenLM sense classificador no ho era). FLOR, fastText i les
diferències, amb `Criteri()`.

Els logaritmes de KenLM (base 10) es passen a naturals, com FLOR, perquè
els marges siguen comparables. Cada model puntua UNA vegada cada frase de
cada benchmark; després es proven tots els criteris (`--marges`,
`--per-defecte catala motor`, `--lams`) sense tornar a cridar el model.

Mètriques, per benchmark:
- `sentit`: en els homògrafs (v1, 99 frases amb paraula i candidat
  esperat; v2, 160), el candidat triat és l'esperat. `sentit_model`: el
  mateix, només en col·lisions + irresolubles (on decidix el model).
- exactes, BLEU, chrF, TER i WER (`avlizador.avaluacio`).
- GD i GDV de l'eixida (global, sumant marcadors) en el manual.
- cost: temps dins del model (per frase i per crida), memòria que
  ocupa en carregar-lo (VmRSS) i grandària del fitxer.

El "millor criteri" de cada model es tria per `sentit_model` dels
homògrafs v1 + v2 (desempat: exactes del manual). Com que els criteris
s'ajusten sobre els mateixos homògrafs, també s'informa de cada model amb
el criteri fix del sistema (marge 2, la catalana per defecte).

Ús (des de l'arrel del repositori; en Abaco, `compara_models.sh`):
    python pipeline/03_seleccio_de_model/model_llengua/compara_models.py
    python pipeline/03_seleccio_de_model/model_llengua/compara_models.py --models motor kenlm_val fasttext --limit 20
Eixida: `pipeline/03_seleccio_de_model/resultats/compara_models_<data>.{md,json}`.

Amb `--detall`, cada decisió dels homògrafs classificada (`*_detall.{md,json}`,
amb les puntuacions en brut per a `simula_marges.py`). Amb `--traces`
(11/11/2026), un JSON per model (`*_traces_<model>.json`) amb cada frase que
té paraules ambigües: per a cada candidat, la frase puntuada, lp, prior,
puntuació i la log P de cada token (FLOR: tokens del seu tokenitzador;
KenLM: paraules normalitzades amb l'ordre de l'n-grama trobat). S'obrin amb
`visor_compara_models.html` (uns quants alhora, un per model).

Prior (11/11/2026): log P(candidat sol). KenLM el dona sense <s> ni </s>
(`KenLM.prior`, l'unigrama); abans era log P("<s> colp </s>"), que no seguix
la freqüència, i `lam` no canviava res en KenLM.

Graella completa (20/11/2026, `--graella-completa`): per a cada criteri de
la graella (`--marges`, `--lams`, `--lams-colisio`, `--lams-irresoluble`,
`--desempats`; el desempat només en els `*_c1`), totes les mètriques de
cada benchmark (exactes, BLEU, chrF, TER, WER), els encerts / errors greus
/ sense traduir de cada benchmark d'homògrafs i el GD, GDV i GDC de l'eixida
del manual, en `*_graella.json`. `tria_criteris.py` en tria els millors.
"""

from __future__ import annotations

import argparse
import collections
import functools
import gc
import itertools
import json
import math
import os
import re
import time
from dataclasses import replace
from datetime import datetime
from pathlib import Path

ARREL = Path(__file__).resolve().parents[3]
from avlizador.traductor_cat_val.model_llengua.kenlm import normalitza  # noqa: E402  (la de l'entrenament de KenLM)

from avlizador.avaluacio.avalua import resumeix  # noqa: E402
from avlizador.avaluacio.metriques import calcula_metriques, normalitza_apostrofa  # noqa: E402
from avlizador.traductor_cat_val.model_llengua import CRITERI_KENLM, Criteri, aplica_tries, puntua_punts  # noqa: E402
from avlizador.traductor_cat_val.model_llengua.kenlm import LN10, ModelKenLM  # noqa: E402
from avlizador.traductor_cat_val.model_llengua.punts import TIPUS  # noqa: E402

RESULTATS = ARREL / "pipeline" / "03_seleccio_de_model" / "resultats"
DIR_MODELS = ARREL / "dades" / "macocu"
BENCHMARKS = {
    "homografs": ("Homògrafs v1 + 151 (249)", "homografs/benchmark_sistema_final_cat_val.json"),
    "homografs_v2": ("Homògrafs v2 (144)", "homografs/benchmark_homografs_v2_cat_val.json"),
    "manual": ("Manual BOE + AVL (458)", "manual/benchmark_manual_cat_val.json"),
    # 11/11/2026, per a les regressions (no per defecte; el 151 ja va dins de `homografs`):
    "151": ("Benchmark de 151 (154)", "curat_151/benchmark_corpus.json"),
    "boe_estricte": ("BOE estricte, mostra (2.000)", "boe_dialectal/benchmark_boe_dialectal_estricte.json"),
    "gplsi": ("gplsi CA-VA (1.958; 16 amb cop/cops)", "gplsi/benchmark_gplsi.json"),
}
BENCHMARKS_PER_DEFECTE = ("homografs", "homografs_v2", "manual")
TIPUS_MODEL = ("colisio", "irresoluble")
MODELS = ("motor", "flor", "kenlm_cat", "kenlm_cat30", "kenlm_val", "kenlm_val_net", "kenlm_val_net_dogv",
          "kenlm_val_net_dogv_np", "kenlm_val_tot_np", "kenlm_val_net_dogv_bi", "kenlm_val_net_dogv_c1", "kenlm_lemes", "kenlm_lemes_c1",
          "kenlm_mescla_c1", "kenlm_o6_c1", "kenlm_o7_c1", "kenlm_o8_c1", "kenlm_dogv2_c1", "kenlm_dogv2_avl_c1",
          "kenlm_dogv2_avl_ua_c1", "kenlm_dogv2_sint_c1", "kenlm_dogv2_sint3_c1",
          "kenlm_dogv2_sint_fs_c1", "kenlm_dogv2_sint3_fs_c1", "kenlm_dogv2_sintb3_fs_c1",
          "kenlm_dogv2_sintv2_3_fs_c1", "kenlm_dogv2_sintv12_3_fs_c1", "kenlm_lemes_ref_dogv2_sintv2_3_fs_c1",
          "kenlm_lemes_dogv2", "kenlm_lemes_dogv2_c1", "kenlm_mescla_dogv2_c1",
          "kenlm_lemes_tot_dogv2", "kenlm_lemes_tot_dogv2_c1", "kenlm_mescla_tot_dogv2_c1",
          "kenlm_lemes_ref_dogv2", "kenlm_lemes_ref_dogv2_c1", "kenlm_mescla_ref_dogv2_c1",
          "kenlm_lemes_tot_ref_dogv2", "kenlm_lemes_tot_ref_dogv2_c1", "kenlm_mescla_tot_ref_dogv2_c1",
          "diff", "diff_net", "fasttext")
NOM_LEMES = "valencia_net_dogv_lemes"  # 12/11/2026: lematitza_text.py + entrena_kenlm.sh
# KenLM de lemes de cada clau (12/11/2026 amb el text vell; 20/11/2026 amb el de la 2.0.0).
LEMES_KENLM = {"kenlm_lemes": NOM_LEMES, "kenlm_lemes_c1": NOM_LEMES,
               "kenlm_lemes_dogv2": "valencia_net_dogv2_lemes", "kenlm_lemes_dogv2_c1": "valencia_net_dogv2_lemes",
               "kenlm_lemes_ref_dogv2": "valencia_net_dogv2_lemes",
               "kenlm_lemes_ref_dogv2_c1": "valencia_net_dogv2_lemes"}
# Mescla formes + lemes: (KenLM de formes, KenLM de lemes).
MESCLA_KENLM = {"kenlm_mescla_c1": ("valencia_net_dogv", NOM_LEMES),
                "kenlm_mescla_dogv2_c1": ("valencia_net_dogv2", "valencia_net_dogv2_lemes"),
                "kenlm_mescla_tot_dogv2_c1": ("valencia_net_dogv2", "valencia_net_dogv2_lemes_tot"),
                "kenlm_mescla_ref_dogv2_c1": ("valencia_net_dogv2", "valencia_net_dogv2_lemes"),
                "kenlm_mescla_tot_ref_dogv2_c1": ("valencia_net_dogv2", "valencia_net_dogv2_lemes_tot")}
# 20/11/2026: TOT a lema (`LematitzadorLM(tot=True)`). El text de lemes ja no té les formes
# candidates ("vegades", "anous"), així que el prior ve de la taula de formes del mateix text.
LEMES_TOT_KENLM = {"kenlm_lemes_tot_dogv2": "valencia_net_dogv2_lemes_tot",
                   "kenlm_lemes_tot_dogv2_c1": "valencia_net_dogv2_lemes_tot",
                   "kenlm_lemes_tot_ref_dogv2": "valencia_net_dogv2_lemes_tot",
                   "kenlm_lemes_tot_ref_dogv2_c1": "valencia_net_dogv2_lemes_tot"}
FREQ_LEMES_TOT = "valencia_net_dogv2"
# 16/11/2026: el KenLM del sistema amb un altre ordre (dades/macocu/kenlm/valencia_net_dogv_o<N>.binary;
# la taula de freqüències és la mateixa, perquè el text és el mateix).
ORDRES_KENLM = {"kenlm_o6_c1": 6, "kenlm_o7_c1": 7, "kenlm_o8_c1": 8}
# 16/11/2026: el KenLM del sistema (ordre 5, mateixa poda) amb més text, cadascun amb la seua taula
# de freqüències (`prova_corpus.sh`).
CORPUS_KENLM = {"kenlm_dogv2_c1": "valencia_net_dogv2", "kenlm_dogv2_avl_c1": "valencia_net_dogv2_avl",
                "kenlm_dogv2_avl_ua_c1": "valencia_net_dogv2_avl_ua",
                # 25/11/2026: + les frases sintètiques d'homògrafs (`prova_sintetic.sh`).
                "kenlm_dogv2_sint_c1": "valencia_net_dogv2_sint", "kenlm_dogv2_sint3_c1": "valencia_net_dogv2_sint3"}
# 26/11/2026: els KenLM amb sintètic i la taula de freqüències del sistema (el prior, sense les
# frases sintètiques: amb la seua taula, "gandula" 8 -> 113 i el prior empenyia a traduir-la).
FREQ_SISTEMA_KENLM = {"kenlm_dogv2_sint_fs_c1": "valencia_net_dogv2_sint",
                      "kenlm_dogv2_sint3_fs_c1": "valencia_net_dogv2_sint3",
                      # 26/11/2026: sintètic equilibrat (reeixida adj., manca nom, rentadores,
                      # panotxa "murciana"; sense gandula, fora del lèxic), x3
                      "kenlm_dogv2_sintb3_fs_c1": "valencia_net_dogv2_sintb3",
                      # 01/12/2026: sintètic v2 (Qwen 3.6) x3, i v1 (equilibrat) + v2 x3
                      "kenlm_dogv2_sintv2_3_fs_c1": "valencia_net_dogv2_sintv2_3",
                      "kenlm_dogv2_sintv12_3_fs_c1": "valencia_net_dogv2_sintv12_3"}
FREQ_SISTEMA = "valencia_net_dogv2"
# 01/12/2026: l'opció amb lemes + el sintètic v2 x3 lematitzat, amb la taula de lemes del sistema.
LEMES_FREQ_SISTEMA_KENLM = {"kenlm_lemes_ref_dogv2_sintv2_3_fs_c1": "valencia_net_dogv2_lemes_sintv2_3"}
FREQ_LEMES_SISTEMA = "valencia_net_dogv2_lemes"
# Fitxer de cada KenLM (dades/macocu/kenlm/<nom>_o5.binary i, si n'hi ha, <nom>_freq.json).
# 11/11/2026: `_np` = sense poda; `valencia_tot_np` = net + DOGV + AVL + UA (GD >= 0,8), sense poda.
FITXERS_KENLM = {"kenlm_cat": "macocu_tot", "kenlm_cat30": "macocu_30pc", "kenlm_val": "valencia",
                 "kenlm_val_net": "valencia_net", "kenlm_val_net_dogv": "valencia_net_dogv",
                 "kenlm_val_net_dogv_np": "valencia_net_dogv_np", "kenlm_val_tot_np": "valencia_tot_np"}


# --------------------------------------------------------------------------
# Puntuadors
# --------------------------------------------------------------------------

class KenLM(ModelKenLM):
    """El puntuador KenLM del paquete (`model_llengua/kenlm.py`: log P
    natural de la frase normalitzada i prior de freqüència) amb `signe`:
    `signe=-1` = gana la menys probable (KenLM català). Afig `tokens` per a
    les traces.

    >>> k = KenLM(None, -1.0, freq={"tokens": 100, "freq": {"colp": 1, "vegada": 39}})
    >>> [round(k.prior(w)[0], 3) for w in ("colp", "vegada")]
    [3.912, 0.916]
    """

    def __init__(self, model, signe: float = 1.0, freq: dict | None = None) -> None:
        super().__init__(model, freq)
        self.signe = signe

    def logprob(self, text: str) -> tuple[float, int]:
        lp, n = super().logprob(text)
        return self.signe * lp, n

    def prior(self, paraula: str) -> tuple[float, int]:
        """log P(paraula sola), per a `lam` (11/11/2026; vore
        `ModelKenLM.prior`). Abans era log P("<s> colp </s>"), que no seguix
        la freqüència: `lam` no canviava res."""
        lp, n = super().prior(paraula)
        return self.signe * lp, n

    def tokens(self, text: str, prior: bool = False) -> list[dict]:
        """log P (natural) de cada paraula de la frase normalitzada (i de
        </s>), amb l'ordre de l'n-grama que ha trobat el model (5 = el
        context sencer; 1 = només l'unigrama) i si és desconeguda."""
        frase = normalitza(text)
        paraules = frase.split() + ([] if prior else ["</s>"])
        puntuacions = self.model.full_scores(frase, bos=not prior, eos=not prior)
        return [{"t": w, "lp": round(self.signe * s * LN10, 3), "ngram": n, "oov": bool(oov)}
                for w, (s, n, oov) in zip(paraules, puntuacions)]


def tokens_flor(model, text: str) -> list[dict]:
    """log P de cada token de FLOR (el context P1 davant, com en `logprob`,
    però sense la memòria cau: només per a les traces)."""
    import copy

    cau = model.__dict__.setdefault("_cau_tokens", {})
    if text in cau:
        return cau[text]
    torch = model._torch
    if model.context:
        ids = [model.bos] + model.tok(model.context + " " + text, add_special_tokens=False)["input_ids"]
        inici = len(model._ids_context)
    else:
        ids = [model.bos] + model.tok(text, add_special_tokens=False)["input_ids"]
        inici = 1
    nous = ids[inici:]
    with torch.no_grad():
        if model.context and ids[:inici] == model._ids_context:  # sobre el context ja calculat
            eixida = model.lm(torch.tensor([nous]), past_key_values=copy.deepcopy(model._kv_context),
                              use_cache=True, attention_mask=torch.ones(1, len(ids), dtype=torch.long))
            logits = torch.cat([model._ultim_context[None], eixida.logits[0, :-1].float()])
        else:
            logits = model.lm(torch.tensor([ids])).logits[0, inici - 1:-1].float()
        valors = torch.log_softmax(logits, -1)[torch.arange(len(nous)), torch.tensor(nous)]
    cau[text] = [{"t": model.tok.decode([t]), "lp": round(v, 3)} for t, v in zip(nous, valors.tolist())]
    return cau[text]


def tokens_model(model, text: str, prior: bool = False) -> list[dict] | None:
    """Probabilitat de cada token, si el model la sap donar (FLOR i KenLM;
    fastText i les diferències, no)."""
    if isinstance(model, KenLM):
        return model.tokens(text, prior)
    if isinstance(model, Mescla):
        return model.formes.tokens(text, prior)
    if hasattr(model, "lm") and hasattr(model, "tok"):
        return tokens_flor(model, text)
    return None


class Bidireccional:
    """KenLM en els dos sentits (11/11/2026, camí C2): mitjana de log P de la
    frase d'esquerra a dreta i de la frase al revés amb un KenLM entrenat amb
    el text invertit (cada paraula condicionada per les 4 de la DRETA). Així
    el candidat també es puntua pel que ve després ("tres cops aquest any").
    El prior és el del model d'esquerra a dreta (la freqüència no canvia).

    >>> class M:
    ...     def score(self, frase, bos, eos): return -float(len(frase.split()))
    >>> b = Bidireccional(KenLM(M()), M())
    >>> b.logprob("un colp fort")[1], b.invertix("un colp fort")
    (4, 'fort colp un')
    """

    def __init__(self, ltr: KenLM, rtl) -> None:
        self.ltr, self.rtl = ltr, rtl

    @staticmethod
    def invertix(text: str) -> str:
        return " ".join(reversed(normalitza(text).split()))

    def logprob(self, text: str) -> tuple[float, int]:
        a, n = self.ltr.logprob(text)
        b = self.rtl.score(self.invertix(text), bos=True, eos=True) * LN10
        return (a + b) / 2, n

    def prior(self, paraula: str) -> tuple[float, int]:
        return self.ltr.prior(paraula)


class KenLMLemes(KenLM):
    """KenLM de LEMES (12/11/2026, experiment): la frase es passa a lemes
    amb `LematitzadorLM` (la mateixa funció del text d'entrenament) abans de
    puntuar-la. Els candidats es queden en la seua forma, així que el prior
    (freqüència del candidat) és el de sempre.

    >>> class M:
    ...     def score(self, frase, bos=True, eos=True): return -float(len(frase.split()))
    >>> class Lem:
    ...     def linia(self, text): return "el colp"
    >>> KenLMLemes(M(), Lem()).logprob("Els colps.")[1]
    3

    Amb `referencia=True` (23/11/2026): spaCy lematitzava el context de
    manera distinta segons el candidat ("el sastre cosia bragues" -> "cosir";
    "el sastre cosia calces" -> "cosia"), i les frases candidates ja no es
    podien comparar. Ara `fixa_referencia` (cridat abans de puntuar cada
    frase, amb la traducció del motor) lematitza el context UNA vegada; en
    cada frase candidata, les paraules iguals que en la referència prenen el
    lema de la referència i només les que canvien (el candidat i les que hi
    concorden) es lematitzen dins de la frase candidata:

    >>> class Lem2:
    ...     def tokens_formes(self, text):
    ...         t = text.split()
    ...         return t, [{"cosia": "cosir" if "bragues" in t else "cosia"}.get(w, w) for w in t]
    ...     def linia(self, text): return " ".join(self.tokens_formes(text)[1])
    >>> k = KenLMLemes(M(), Lem2(), referencia=True)
    >>> k.linia("el sastre cosia calces")
    'el sastre cosia calces'
    >>> k.fixa_referencia("el sastre cosia bragues")
    >>> k.linia("el sastre cosia calces"), k.linia("el sastre")
    ('el sastre cosir calces', 'el sastre')
    """

    def __init__(self, model, lematitzador, freq: dict | None = None, referencia: bool = False) -> None:
        super().__init__(model, 1.0, freq)
        self.lem = lematitzador
        self.usa_referencia = referencia
        self._ref = None  # (tokens normalitzats, lemes) de la frase de referència

    def _tokens_formes(self, text: str) -> tuple[list[str], list[str]]:
        """Tokens normalitzats de `text` i la forma que en dona el
        lematitzador (lema o forma conservada), un a un, com `linies`."""
        if hasattr(self.lem, "tokens_formes"):
            return self.lem.tokens_formes(text)
        toks = normalitza(text).split()
        doc = next(iter(self.lem.nlp.pipe([self.lem.Doc(self.lem.nlp.vocab, words=toks)])))
        return toks, [self.lem.forma(t) for t in doc]

    def fixa_referencia(self, text: str) -> None:
        if self.usa_referencia:
            self._ref = self._tokens_formes(text)

    def linia(self, text: str) -> str:
        if self._ref is None:
            return self.lem.linia(text)
        import difflib

        toks, formes = self._tokens_formes(text)
        ref_toks, ref_formes = self._ref
        eixida = list(formes)
        for a, b, n in difflib.SequenceMatcher(None, ref_toks, toks, autojunk=False).get_matching_blocks():
            eixida[b:b + n] = ref_formes[a:a + n]
        return normalitza(" ".join(eixida))

    def logprob(self, text: str) -> tuple[float, int]:
        return super().logprob(self.linia(text))

    def tokens(self, text: str, prior: bool = False) -> list[dict]:
        return super().tokens(text if prior else self.linia(text), prior)


class Mescla:
    """Suma de dos puntuadors (formes + `pes` · lemes): log P de cada un i
    el prior de cada un (12/11/2026).

    >>> class A:
    ...     def logprob(self, t): return (-10.0, 4)
    ...     def prior(self, w): return (-3.0, 1)
    >>> m = Mescla(A(), A(), 0.5)
    >>> m.logprob("x"), m.prior("x")
    ((-15.0, 4), (-4.5, 1))
    """

    def __init__(self, formes, lemes, pes: float = 1.0) -> None:
        self.formes, self.lemes, self.pes = formes, lemes, pes
        self.usa_referencia = getattr(lemes, "usa_referencia", False)

    def fixa_referencia(self, text: str) -> None:
        self.lemes.fixa_referencia(text)

    def logprob(self, text: str) -> tuple[float, int]:
        a, n = self.formes.logprob(text)
        return a + self.pes * self.lemes.logprob(text)[0], n

    def prior(self, paraula: str) -> tuple[float, int]:
        a, n = self.formes.prior(paraula)
        return a + self.pes * self.lemes.prior(paraula)[0], n


class Diferencia:
    """log P_val − log P_cat."""

    def __init__(self, val, cat) -> None:
        self.val, self.cat = KenLM(val), KenLM(cat)

    def logprob(self, text: str) -> tuple[float, int]:
        v, n = self.val.logprob(text)
        return v - self.cat.logprob(text)[0], n


class FastText:
    """logit(val) − logit(cat): la sortida lineal del classificador abans
    del softmax (amb `predict` les probabilitats ixen saturades a 1 i
    1e-5 i dos candidats empatarien)."""

    def __init__(self, model) -> None:
        import numpy as np

        self.np = np
        self.model = model
        etiquetes = list(model.get_labels())
        self.i_val, self.i_cat = etiquetes.index("__label__val"), etiquetes.index("__label__cat")
        # Els logits només es poden traure així amb softmax o one-vs-all
        # (l'autotune pot haver triat una altra pèrdua: llavors, probabilitats).
        self.perdua = str(model.f.getArgs().loss).lower()
        self.logits = "softmax" in self.perdua or "ova" in self.perdua
        if self.logits:
            self.sortida = np.asarray(model.get_output_matrix())

    def logprob(self, text: str) -> tuple[float, int]:
        frase = normalitza(text)
        n = len(frase.split()) + 1
        if self.logits:
            logits = self.sortida @ self.np.asarray(self.model.get_sentence_vector(frase))
            return float(logits[self.i_val] - logits[self.i_cat]), n
        # `f.predict` directe (el `predict` de Python falla amb NumPy 2): (probabilitat, etiqueta)
        resultat = dict((e, p) for p, e in self.model.f.predict(frase + "\n", 2, 0.0, "strict"))
        return (math.log(resultat.get("__label__val", 1e-5)) - math.log(resultat.get("__label__cat", 1e-5)), n)


def memoria_mb() -> float:
    """Memòria resident del procés (Linux: /proc; si no, psutil o 0)."""
    try:
        for linia in Path("/proc/self/status").read_text().splitlines():
            if linia.startswith("VmRSS:"):
                return int(linia.split()[1]) / 1024
    except OSError:
        pass
    try:
        import psutil

        return psutil.Process().memory_info().rss / 2**20
    except ImportError:
        return 0.0


class Carregador:
    """Carrega cada fitxer de model una sola vegada i apunta el temps, la
    memòria que hi afig i la grandària del fitxer."""

    def __init__(self, dir_models: Path, fils: int | None, prior_kenlm: str = "freq") -> None:
        self.dir, self.fils, self.prior_kenlm = dir_models, fils, prior_kenlm
        self.cache: dict[str, object] = {}
        self.cost: dict[str, dict] = {}

    @staticmethod
    def _nom_ordre(nom: str, ordre: int = 5) -> str:
        """Nom del model en la memòria cau i en el cost: `nom` amb l'ordre 5
        (com sempre) i `nom_o<N>` amb un altre."""
        return nom if ordre == 5 else f"{nom}_o{ordre}"

    def _kenlm(self, nom: str, ordre: int = 5):
        clau = self._nom_ordre(nom, ordre)
        if clau not in self.cache:
            import kenlm

            path = self.dir / "kenlm" / f"{nom}_o{ordre}.binary"
            self._mesura(clau, path, lambda: kenlm.Model(str(path)))
        return self.cache[clau]

    def _lematitzador(self, tot: bool = False):
        clau = "_lemes_tot" if tot else "_lemes"
        if clau not in self.cache:
            from avlizador.traductor_cat_val.model_llengua.lemes import LematitzadorLM

            self.cache[clau] = LematitzadorLM(tot=tot)
        return self.cache[clau]

    def _freq(self, nom: str) -> dict | None:
        """Freqüències del text d'entrenament (`<nom>_freq.json`) per al prior."""
        if self.prior_kenlm != "freq":
            return None
        path = self.dir / "kenlm" / f"{nom}_freq.json"
        if not path.exists():
            print(f"  AVÍS: no hi ha {path.name}: el prior serà l'unigrama de KenLM", flush=True)
            return None
        return json.loads(path.read_text(encoding="utf-8"))

    def _mesura(self, nom: str, path: Path | None, carrega) -> None:
        gc.collect()
        m0, t0 = memoria_mb(), time.time()
        self.cache[nom] = carrega()
        self.cost[nom] = {"carrega_s": round(time.time() - t0, 1), "memoria_mb": round(memoria_mb() - m0),
                          "fitxer_mb": round(path.stat().st_size / 2**20) if path and path.exists() else None}

    def puntuador(self, clau: str):
        if clau == "motor":
            return None
        if clau == "flor":
            if "flor" not in self.cache:
                from flor import ModelLlengua  # fora del paquet des de la 2.0.0 (model_llengua/flor.py)

                self._mesura("flor", None, lambda: ModelLlengua(fils=self.fils))
            return self.cache["flor"]
        if clau == "kenlm_val_net_dogv_c1":  # camí C1: el KenLM de la base + classificador de "cop"
            return KenLM(self._kenlm("valencia_net_dogv"), 1.0, self._freq("valencia_net_dogv"))
        if clau in ORDRES_KENLM:  # 16/11/2026: el mateix amb un altre ordre
            return KenLM(self._kenlm("valencia_net_dogv", ORDRES_KENLM[clau]), 1.0, self._freq("valencia_net_dogv"))
        if clau in CORPUS_KENLM:  # 16/11/2026: el mateix amb més text
            return KenLM(self._kenlm(CORPUS_KENLM[clau]), 1.0, self._freq(CORPUS_KENLM[clau]))
        if clau in FREQ_SISTEMA_KENLM:
            return KenLM(self._kenlm(FREQ_SISTEMA_KENLM[clau]), 1.0, self._freq(FREQ_SISTEMA))
        ref = "_ref_" in clau  # 23/11/2026: context lematitzat una vegada (vore KenLMLemes)
        if clau in LEMES_FREQ_SISTEMA_KENLM:
            return KenLMLemes(self._kenlm(LEMES_FREQ_SISTEMA_KENLM[clau]), self._lematitzador(),
                              self._freq(FREQ_LEMES_SISTEMA), referencia=ref)
        if clau in LEMES_KENLM:
            nom = LEMES_KENLM[clau]
            return KenLMLemes(self._kenlm(nom), self._lematitzador(), self._freq(nom), referencia=ref)
        if clau in LEMES_TOT_KENLM:
            return KenLMLemes(self._kenlm(LEMES_TOT_KENLM[clau]), self._lematitzador(tot=True),
                              self._freq(FREQ_LEMES_TOT), referencia=ref)
        if clau in MESCLA_KENLM:
            formes, lemes = MESCLA_KENLM[clau]
            tot = lemes.endswith("_tot")
            return Mescla(KenLM(self._kenlm(formes), 1.0, self._freq(formes)),
                          KenLMLemes(self._kenlm(lemes), self._lematitzador(tot=tot),
                                     self._freq(FREQ_LEMES_TOT if tot else lemes), referencia=ref))
        if clau == "kenlm_val_net_dogv_bi":
            return Bidireccional(KenLM(self._kenlm("valencia_net_dogv"), 1.0, self._freq("valencia_net_dogv")),
                                 self._kenlm("valencia_net_dogv_inv"))
        if clau in FITXERS_KENLM:
            nom = FITXERS_KENLM[clau]
            return KenLM(self._kenlm(nom), -1.0 if clau.startswith("kenlm_cat") else 1.0, self._freq(nom))
        if clau == "diff":
            return Diferencia(self._kenlm("valencia"), self._kenlm("macocu_tot"))
        if clau == "diff_net":
            return Diferencia(self._kenlm("valencia_net"), self._kenlm("macocu_tot"))
        if clau == "fasttext":
            if "fasttext" not in self.cache:
                import fasttext

                path = self.dir / "fasttext" / "autotune.bin"
                self._mesura("fasttext", path, lambda: fasttext.load_model(str(path)))
            return FastText(self.cache["fasttext"])
        raise ValueError(clau)

    def fitxers(self, clau: str) -> list[str]:
        if clau == "kenlm_val_net_dogv_bi":
            return ["valencia_net_dogv", "valencia_net_dogv_inv"]
        if clau == "kenlm_val_net_dogv_c1":
            return ["valencia_net_dogv"]
        if clau in ORDRES_KENLM:
            return [self._nom_ordre("valencia_net_dogv", ORDRES_KENLM[clau])]
        if clau in CORPUS_KENLM:
            return [CORPUS_KENLM[clau]]
        if clau in FREQ_SISTEMA_KENLM:
            return [FREQ_SISTEMA_KENLM[clau]]
        if clau in LEMES_FREQ_SISTEMA_KENLM:
            return [LEMES_FREQ_SISTEMA_KENLM[clau]]
        if clau in LEMES_KENLM:
            return [LEMES_KENLM[clau]]
        if clau in LEMES_TOT_KENLM:
            return [LEMES_TOT_KENLM[clau]]
        if clau in MESCLA_KENLM:
            return list(MESCLA_KENLM[clau])
        if clau in FITXERS_KENLM:
            return [FITXERS_KENLM[clau]]
        return {"flor": ["flor"], "diff": ["valencia", "macocu_tot"], "diff_net": ["valencia_net", "macocu_tot"],
                "fasttext": ["fasttext"]}.get(clau, [])


# --------------------------------------------------------------------------
# Avaluació
# --------------------------------------------------------------------------

def carrega_benchmark(clau: str, limit: int | None) -> list[dict]:
    dades = json.loads((ARREL / "dades" / "benchmarks" / BENCHMARKS[clau][1]).read_text(encoding="utf-8"))
    files = dades["frases"] if isinstance(dades, dict) else dades
    for f in files:  # v1: el tipus va en `categoria` ("homografs_colisio")
        if not f.get("tipus") and str(f.get("categoria", "")).startswith("homografs_"):
            f["tipus"] = f["categoria"].removeprefix("homografs_")
    return files[:limit] if limit else files


class Cronometre:
    """Embolcalla un puntuador i suma el temps que passa dins de `logprob`
    (el cost del model sol: el del motor no és comparable entre passades,
    perquè reaprofita càlculs ja fets)."""

    def __init__(self, model) -> None:
        self.model, self.segons, self.crides = model, 0.0, 0

    def logprob(self, text: str):
        t0 = time.perf_counter()
        try:
            return self.model.logprob(text)
        finally:
            self.segons += time.perf_counter() - t0
            self.crides += 1

    def fixa_referencia(self, text: str) -> None:
        """Lematitzar la referència també és temps del model (23/11/2026).
        Un model sense `fixa_referencia` (el KenLM de formes) no fa res: com que
        `Cronometre` sempre té el mètode, `puntua_punts` el crida per a tots
        (bug del 25/11/2026: el job 3488 va petar amb `kenlm_dogv2_c1`).

        >>> class M:
        ...     def logprob(self, t): return (-1.0, 1)
        >>> Cronometre(M()).fixa_referencia("x")
        """
        fixa = getattr(self.model, "fixa_referencia", None)
        if fixa is None:
            return
        t0 = time.perf_counter()
        try:
            fixa(text)
        finally:
            self.segons += time.perf_counter() - t0

    def __getattr__(self, nom: str):
        """La resta (`prior`...) passa al model. Sense això, `puntua_punts` no
        veia el `prior` de KenLM i usava `logprob` (bug del 11/11/2026: les
        execucions 0931 i 1232 tenen el prior antic).

        >>> class M:
        ...     def logprob(self, t): return (-1.0, 1)
        ...     def prior(self, t): return (-2.0, 1)
        >>> c = Cronometre(M())
        >>> getattr(c, "prior", c.logprob)("x"), hasattr(Cronometre(object()), "prior")
        ((-2.0, 1), False)
        """
        if nom == "model":
            raise AttributeError(nom)
        return getattr(self.model, nom)


def puntua(benchmark: list[dict], model) -> tuple[list, float]:
    """(frase, text del motor, punts puntuats) de cada frase; segons/frase
    (total). Si `model` és un `Cronometre`, hi queda el temps del model."""
    t0 = time.time()
    eixida = []
    for it in benchmark:
        text = normalitza_apostrofa(it["oriental"])
        if model is None:
            from avlizador.traductor_cat_val.model_llengua import tradueix_cat_val_ml

            text_motor, punts = tradueix_cat_val_ml(text)
        else:
            if getattr(model, "usa_referencia", False):  # 23/11/2026: lemes amb el context de la frase del motor
                from avlizador.traductor_cat_val.model_llengua import _motor
                from avlizador.traductor_cat_val.rules import detokenize

                model.fixa_referencia(detokenize(_motor()[0].tradueix_tokens(text)))
            text_motor, punts = puntua_punts(text, model, TIPUS)
        eixida.append((it, text_motor, punts))
    return eixida, (time.time() - t0) / max(len(benchmark), 1)


def afig_sentit(puntuats: dict, model_nb: Path) -> int:
    """Camí C1 (11/11/2026): posa en cada punt (`Punt.sentit`) el candidat
    que tria el classificador de sentit, carregat igual que en el paquet
    (`sentit.carrega_classificador`): el de "cop" (`nb.json`) o, des del
    13/11/2026, el general (`sentit.json`, totes les paraules ambigües). Amb
    `Criteri.desempat`, decidix quan el model guanya per poc."""
    from avlizador.traductor_cat_val.model_llengua.sentit import Lematitzador, carrega_classificador

    classificador = carrega_classificador(model_nb)
    if "genere" in model_nb.stem:
        classificador._lem = Lematitzador(genere=True)
    n = 0
    for files in puntuats.values():
        for _it, _text, punts in files:
            for p in punts:
                if not p.puntuacions:
                    continue
                p.sentit = classificador.candidat(p)
                n += p.sentit is not None
    return n


def punt_avaluat(it: dict, punts: list):
    paraula = (it.get("paraula") or "").lower()
    return next((p for p in punts if paraula and p.paraula.lower() == paraula), None)


@functools.lru_cache(maxsize=None)
def _metriques(hipotesi: str, referencia: str) -> dict:
    """`calcula_metriques` amb memòria (20/11/2026): amb la graella completa,
    la majoria de criteris donen la mateixa traducció en la majoria de frases."""
    return calcula_metriques(hipotesi, referencia)


def avalua(puntuats: list, criteri: Criteri | None) -> dict:
    """Mètriques d'un benchmark amb un criteri (`None` = motor sol)."""
    files, sentit, sentit_model, n_sentit, n_model = [], 0, 0, 0, 0
    for it, text_motor, punts in puntuats:
        hip = text_motor if criteri is None else aplica_tries(text_motor, punts, criteri)
        ref = normalitza_apostrofa(it["occidental"])
        files.append({"id": it["id"], "hipotesi": hip, "error": False, **_metriques(hip, ref)})
        p = punt_avaluat(it, punts)
        if it.get("esperat") and (it.get("tipus") or "") != "control":
            tria = p.motor if (p is not None and criteri is None) else (p.tria if p is not None else None)
            encert = tria == it["esperat"]
            n_sentit += 1
            sentit += encert
            if it.get("tipus") in TIPUS_MODEL:
                n_model += 1
                sentit_model += encert
    r = resumeix(files)
    r.update(sentit=sentit, n_sentit=n_sentit, sentit_model=sentit_model, n_model=n_model)
    r["hipotesis"] = [f["hipotesi"] for f in files]
    return r


CLASSES = ("encert", "traduida_sense_caldre", "sense_traduir", "candidat_erroni")


def classifica(paraula: str, esperat: str, tria: str | None) -> str:
    """Tipus d'encert o d'error d'una decisió (`paraula` = la forma catalana).

    - `traduida_sense_caldre`: calia deixar la catalana i s'ha traduït
      (l'error que es volia evitar el 05/11: "calces" d'època -> "bragues");
    - `sense_traduir`: calia traduir i s'ha quedat la catalana (error lleu);
    - `candidat_erroni`: s'ha traduït, però a l'altra opció ("colp" per "vegada").

    >>> classifica("calces", "calces", "bragues"), classifica("nou", "anou", "nou")
    ('traduida_sense_caldre', 'sense_traduir')
    >>> classifica("cop", "vegada", "colp"), classifica("cop", "colp", "colp")
    ('candidat_erroni', 'encert')
    """
    cat, esperat, tria = paraula.lower(), esperat.lower(), (tria or "").lower()
    if tria == esperat:
        return "encert"
    if esperat == cat:
        return "traduida_sense_caldre"
    if tria == cat or not tria:
        return "sense_traduir"
    return "candidat_erroni"


def forma_que_queda(paraula: str, hipotesi: str) -> str | None:
    """Si la paraula no s'ha detectat com a punt ambigu (20/11/2026: p. ex.
    «recuita», que ja no és homògraf en el lèxic), la tria és la que ha
    quedat en la traducció: la catalana si hi és sencera; si no, None
    (canviada per una altra via).

    >>> forma_que_queda("recuita", "És una pasta recuita."), forma_que_queda("recuita", "És brull.")
    ('recuita', None)
    """
    hi_es = re.search(rf"(?<![\w·]){re.escape(paraula)}(?![\w·])", hipotesi, re.IGNORECASE)
    return paraula if hi_es else None


def detall(puntuats: list, criteri: Criteri | None) -> list[dict]:
    """Cada decisió avaluable (frases amb paraula i candidat esperat) amb el
    seu tipus d'encert o error i qui l'ha presa."""
    files = []
    for it, text_motor, punts in puntuats:
        if not it.get("esperat") or (it.get("tipus") or "") == "control":
            continue
        hip = text_motor if criteri is None else aplica_tries(text_motor, punts, criteri)
        p = punt_avaluat(it, punts)
        tria = (p.motor if criteri is None else p.tria) if p is not None else forma_que_queda(it["paraula"], hip)
        valors, brut = {}, {}
        if p is not None and criteri is not None and p.puntuacions:
            from avlizador.traductor_cat_val.model_llengua import criteri_del_punt, puntuacio

            valors = {c: round(puntuacio(d, criteri_del_punt(p, criteri)), 2) for c, d in p.puntuacions.items()}
            # En brut (10/11/2026), per a simular en local qualsevol marge i lam:
            # puntuació = lp - lam * prior (norma suma).
            brut = {c: {"lp": round(d["lp"], 3), "prior": round(d["prior"], 3), "n": d["n"]}
                    for c, d in p.puntuacions.items()}
        files.append({"id": it["id"], "paraula": it["paraula"], "tipus": it.get("tipus"),
                      "sentit": it.get("sentit"), "esperat": it["esperat"], "tria": tria,
                      "classe": classifica(it["paraula"], it["esperat"], tria),
                      "decidit": "motor" if criteri is None else (p.decidit if p is not None else "no detectada"),
                      "puntuacions": valors, "brut": brut if valors else {},
                      "motor": p.motor if p is not None else None, "candidats": p.candidats if p is not None else [],
                      "sentit_c1": getattr(p, "sentit", None) if p is not None else None,
                      "oriental": it["oriental"], "hipotesi": hip})
    return files


def traces(puntuats: dict, model, criteri: Criteri) -> list[dict]:
    """Traça de cada frase amb paraules ambigües (11/11/2026, per a
    `visor_compara_models.html`): per a cada punt, cada candidat amb la frase
    que ha puntuat el model, lp, prior, puntuació amb `criteri` i la
    probabilitat de cada token (de la frase i del prior), la tria i qui la
    pren. Les decisions són les de `criteri` (el del sistema)."""
    from avlizador.traductor_cat_val.model_llengua import criteri_del_punt, puntuacio, tria

    eixida = []
    for b, files in puntuats.items():
        for it, text_motor, punts in files:
            if not punts:
                continue
            avaluat = punt_avaluat(it, punts)
            registres = []
            for p in punts:
                if not p.puntuacions:
                    triat = tria(p, criteri)
                    registres.append({"paraula": p.paraula, "tipus": p.tipus, "motor": p.motor,
                                      "candidats": list(p.candidats), "tria": triat, "decidit": p.decidit,
                                      "pos": getattr(p, "pos", None), "puntuacions": {}})
                    continue
                triat = tria(p, criteri)
                cands = {}
                for c, d in p.puntuacions.items():
                    cands[c] = {"frase": d.get("frase"), "lp": round(d["lp"], 3), "prior": round(d["prior"], 3),
                                "n": d["n"], "puntuacio": round(puntuacio(d, criteri_del_punt(p, criteri)), 3),
                                "tokens": tokens_model(model, d["frase"]) if d.get("frase") else None,
                                "tokens_prior": tokens_model(model, c.lower(), prior=True)}
                r = {"paraula": p.paraula, "tipus": p.tipus, "motor": p.motor, "candidats": list(p.candidats),
                     "tria": triat, "decidit": p.decidit, "pos": getattr(p, "pos", None), "puntuacions": cands}
                if p is avaluat and it.get("esperat"):
                    r["esperat"] = it["esperat"]
                    r["sentit"] = it.get("sentit")
                    r["classe"] = classifica(p.paraula, it["esperat"], triat)
                registres.append(r)
            eixida.append({"benchmark": b, "id": it["id"], "tipus": it.get("tipus"), "oriental": it["oriental"],
                           "referencia": it.get("occidental"), "motor": text_motor,
                           "hipotesi": aplica_tries(text_motor, punts, criteri), "punts": registres})
    return eixida


def informe_detall(detalls: dict, benchmarks: dict) -> str:
    """detalls[model][criteri][benchmark] = llista de `detall`."""
    md = ["# Desglossament de les decisions per tipus d'error", "",
          "Només les frases amb paraula ambigua i candidat esperat (homògrafs v1 i v2), totes les "
          "decisions (també les que pren spaCy o el motor). `traduïda sense caldre` = l'error greu "
          "(canvia el sentit); `sense traduir` = es queda la catalana; `candidat erroni` = l'altra traducció.", ""]
    for tipus in ("fix", "millor"):
        md += [f"## Criteri {'del sistema' if tipus == 'fix' else 'millor de cada model'}", "",
               "| Model | Criteri | Encerts | Traduïda sense caldre | Sense traduir | Candidat erroni | Decidix el model |",
               "|---|---|---|---|---|---|---|"]
        for model, per_criteri in detalls.items():
            nom, per_bench = per_criteri[tipus]
            files = [f for b in benchmarks if b in per_bench for f in per_bench[b]]
            n = {c: sum(f["classe"] == c for f in files) for c in CLASSES}
            pel_model = sum(f["decidit"] == "model" for f in files)
            md.append(f"| {model} | {nom} | {n['encert']}/{len(files)} | {n['traduida_sense_caldre']} | "
                      f"{n['sense_traduir']} | {n['candidat_erroni']} | {pel_model} |")
        md.append("")
    # Per paraula, amb el criteri del sistema
    models = list(detalls)
    per_paraula: dict = {}
    for model in models:
        for b, files in detalls[model]["fix"][1].items():
            for f in files:
                d = per_paraula.setdefault(f["paraula"].lower(), {"n": 0, **{m: 0 for m in models}})
                d[model] += f["classe"] == "encert"
                if model == models[0]:
                    d["n"] += 1
    md += ["## Encerts per paraula (criteri del sistema)", "",
           "| Paraula | Casos | " + " | ".join(models) + " |", "|---|---|" + "---|" * len(models)]
    for paraula, d in sorted(per_paraula.items(), key=lambda x: -x[1]["n"]):
        md.append(f"| {paraula} | {d['n']} | " + " | ".join(str(d[m]) for m in models) + " |")
    md.append("")
    # Casos on els models no coincidixen (criteri del sistema)
    if len(models) >= 2:
        md += ["## Casos on els models no fan el mateix (criteri del sistema)", "",
               "| Benchmark | Id | Paraula | Sentit | Esperat | " + " | ".join(models) + " | Frase |",
               "|---|---|---|---|---|" + "---|" * len(models) + "---|"]
        for b in benchmarks:
            per_id = {}
            for model in models:
                for f in detalls[model]["fix"][1].get(b, []):
                    per_id.setdefault(f["id"], {})[model] = f
            for id_, fs in per_id.items():
                if len({fs[m]["tria"] for m in models if m in fs}) > 1:
                    f0 = next(iter(fs.values()))
                    celes = [f"{fs[m]['tria']} ({fs[m]['classe'].replace('_', ' ')}, {fs[m]['decidit']})"
                             if m in fs else "—" for m in models]
                    md.append(f"| {b} | {id_} | {f0['paraula']} | {f0.get('sentit') or ''} | {f0['esperat']} | "
                              + " | ".join(celes) + f" | {f0['oriental']} |")
        md.append("")
    return "\n".join(md) + "\n"


@functools.lru_cache(maxsize=None)
def _gd_frase(hipotesi: str) -> tuple[int, int, int]:
    from avlizador.grau_dialectal import calcula_gd

    r = calcula_gd(hipotesi)
    return r["total_occidentals"], r["total_orientals"], r["total_paraules"]


def gd_eixida(hipotesis: list[str]) -> dict:
    """GD, GDV i GDC globals de l'eixida (sumant marcadors i paraules; el
    GDC des del 20/11/2026: 1 - occidentals / paraules)."""
    occ = ori = paraules = 0
    for h in hipotesis:
        a, b, c = _gd_frase(h)
        occ, ori, paraules = occ + a, ori + b, paraules + c
    return {"gd": round(occ / (occ + ori), 4) if occ + ori else None,
            "gdv": round(1 - ori / paraules, 4) if paraules else None,
            "gdc": round(1 - occ / paraules, 4) if paraules else None, "orientals": ori}


def criteris(args) -> list[tuple[str, Criteri]]:
    eixida = []
    for marge, defecte, lam, lam_col, lam_irr, desempat in itertools.product(
            args.marges, args.per_defecte, args.lams, args.lams_colisio or [None],
            getattr(args, "lams_irresoluble", None) or [None], args.desempats or [None]):
        nom = (f"marge={marge:g} defecte={defecte} lam={lam:g}" + (f" lam_col={lam_col:g}" if lam_col is not None else "")
               + (f" lam_irr={lam_irr:g}" if lam_irr is not None else "")
               + (f" desempat={desempat:g}" if desempat is not None else ""))
        eixida.append((nom, Criteri(marge=marge, per_defecte=defecte, lam=lam, lam_colisio=lam_col,
                                    lam_irresoluble=lam_irr, desempat=desempat)))
    return eixida


def sense_desempat(llista: list[tuple[str, Criteri]]) -> list[tuple[str, Criteri]]:
    """Per als models sense classificador (20/11/2026): el desempat no fa
    res, així que es lleva i es queden els criteris distints.

    >>> l = [("a desempat=1", Criteri(desempat=1.0)), ("a desempat=2", Criteri(desempat=2.0))]
    >>> [n for n, _ in sense_desempat(l)]
    ['a']
    """
    vist, eixida = set(), []
    for nom, c in llista:
        c2 = Criteri(**{**c.__dict__, "desempat": None})
        if c2 not in vist:
            vist.add(c2)
            eixida.append((nom.split(" desempat=")[0], c2))
    return eixida


def fila_graella(nom: str, criteri: Criteri, r: dict, puntuats: dict, fix: bool) -> dict:
    """Una fila de la graella completa: paràmetres, mètriques de cada
    benchmark, classes de les decisions dels homògrafs i GD del manual."""
    fila = {"criteri": nom, "fix": fix,
            **{k: getattr(criteri, k) for k in ("marge", "per_defecte", "lam", "lam_colisio",
                                                "lam_irresoluble", "desempat")}}
    for b, v in r.items():
        fila[b] = {k: v[k] for k in ("n_frases", "exactes", "bleu_mitja", "chrf_mitja", "ter_corpus",
                                     "wer_corpus", "sentit_model", "n_model")}
        if b.startswith("homografs"):
            fila[b]["classes"] = dict(collections.Counter(f["classe"] for f in detall(puntuats[b], criteri)))
        if b == "manual":
            fila[b] |= gd_eixida(v["hipotesis"])
    return fila


def criteri_fix(clau: str) -> Criteri:
    """El criteri del sistema per a cada model: el de KenLM (amb el
    classificador) per als `*_c1`; des del 23/11/2026, el mateix sense
    desempat per a la resta de KenLM (abans `Criteri()`, i les files "sol"
    dels KenLM de lemes del 20/11 no tenien el marge ni les λ del sistema);
    `Criteri()` (marge 2, la catalana per defecte, λ 0,5) per a FLOR i la
    resta.

    >>> criteri_fix("kenlm_lemes_dogv2") == replace(CRITERI_KENLM, desempat=None), criteri_fix("flor") == Criteri()
    (True, True)
    """
    if clau.endswith("_c1"):
        return CRITERI_KENLM
    if clau.startswith("kenlm_"):
        return replace(CRITERI_KENLM, desempat=None)
    return Criteri()


def num(x, dec: int = 2) -> str:
    return "—" if x is None else f"{x:.{dec}f}".replace(".", ",")


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--models", nargs="+", default=list(MODELS), choices=MODELS)
    p.add_argument("--benchmarks", nargs="+", default=list(BENCHMARKS_PER_DEFECTE), choices=list(BENCHMARKS))
    p.add_argument("--marges", nargs="+", type=float, default=[0, 0.5, 1, 2, 3, 5, 8, 12])
    p.add_argument("--per-defecte", nargs="+", default=["catala", "motor"], choices=["catala", "motor"])
    p.add_argument("--lams", nargs="+", type=float, default=[0.0, 0.5])
    p.add_argument("--lams-colisio", nargs="+", type=float, default=None,
                   help="λ propi de les col·lisions (cop); sense l'opció, el mateix de --lams")
    p.add_argument("--lams-irresoluble", nargs="+", type=float, default=None,
                   help="λ propi dels homògrafs irresolubles; sense l'opció, el mateix de --lams")
    p.add_argument("--graella-completa", action="store_true",
                   help="totes les mètriques i els errors greus de cada criteri en *_graella.json (20/11/2026)")
    p.add_argument("--desempats", nargs="+", type=float, default=None,
                   help="camí C1: si el model guanya una col·lisió per menys d'això, decidix el classificador "
                        "de sentit (només els models *_c1)")
    p.add_argument("--model-sentit", type=Path,
                   default=ARREL / "dades" / "macocu" / "kenlm" / "sentit_cop" / "nb.json",
                   help="classificador de sentit de sentit_cop.py")
    p.add_argument("--etiqueta", default="", help="s'afig al nom dels fitxers d'eixida (16/11/2026: "
                   "distingir execucions del mateix minut, p. ex. el classificador)")
    p.add_argument("--prior-kenlm", choices=["freq", "unigrama"], default="freq",
                   help="prior de KenLM: freqüència del text d'entrenament (<nom>_freq.json) o l'unigrama de KenLM")
    p.add_argument("--dir-models", type=Path, default=DIR_MODELS)
    p.add_argument("--fils", type=int, default=None, help="fils de torch per a FLOR")
    p.add_argument("--limit", type=int, default=None, help="només les N primeres frases de cada benchmark (proves)")
    p.add_argument("--detall", nargs="*", default=None, choices=MODELS,
                   help="models dels quals es guarda cada decisió (sense valors: tots els de --models)")
    p.add_argument("--traces", nargs="*", default=None, choices=MODELS,
                   help="models dels quals es guarda la traça (probabilitat de cada token de cada frase "
                        "candidata, per a visor_compara_models.html; sense valors: tots els de --models)")
    args = p.parse_args(argv)
    sufix = (f"{datetime.now():%Y%m%d_%H%M}" + (f"_limit{args.limit}" if args.limit else "")
             + (f"_{args.etiqueta}" if args.etiqueta else ""))
    RESULTATS.mkdir(parents=True, exist_ok=True)

    benchmarks = {b: carrega_benchmark(b, args.limit) for b in args.benchmarks}
    carregador = Carregador(args.dir_models, args.fils, args.prior_kenlm)
    llista = criteris(args)
    fix = Criteri()  # el criteri del sistema: marge 2, la catalana per defecte, lam 0,5
    resultat: dict = {"data": datetime.now().isoformat(timespec="minutes"), "limit": args.limit,
                      "model_sentit": str(args.model_sentit),
                      "criteri_fix": {"marge": fix.marge, "per_defecte": fix.per_defecte, "lam": fix.lam},
                      "models": {}}
    # Calfa el motor i spaCy abans de cronometrar res (si no, la primera
    # frase del primer benchmark porta la càrrega d'spaCy i dels diccionaris).
    puntua([{"id": "_", "oriental": "Un cop acabada la reunió, marxem.", "occidental": ""}], None)

    detalls: dict = {}
    graella: dict = {}
    for clau in args.models:
        print(f"\n=== {clau} ===", flush=True)
        model = carregador.puntuador(clau)
        if clau == "fasttext":
            resultat["fasttext_puntuacio"] = (f"logits (pèrdua {model.perdua})" if model.logits
                                              else f"probabilitats (pèrdua {model.perdua})")
            print(f"  fastText: {resultat['fasttext_puntuacio']}", flush=True)
        puntuats, segons, model_ms, crides = {}, {}, {}, {}
        for b, files in benchmarks.items():
            crono = Cronometre(model) if model is not None else None
            puntuats[b], segons[b] = puntua(files, crono)
            model_ms[b] = round(crono.segons / len(files) * 1000, 2) if crono else 0.0
            crides[b] = crono.crides if crono else 0
            print(f"  {b}: {segons[b] * 1000:.1f} ms/frase en total, {model_ms[b]} ms/frase del model "
                  f"({crides[b]} crides)", flush=True)

        if clau.endswith("_c1"):
            n = afig_sentit(puntuats, args.model_sentit)
            print(f"  classificador de sentit: {n} punts ({args.model_sentit.name})", flush=True)
        fix = criteri_fix(clau)
        files_criteris = ([("motor sol", None)] if clau == "motor"
                          else llista if clau.endswith("_c1") else sense_desempat(llista))
        taula = []
        for nom, criteri in files_criteris:
            r = {b: avalua(puntuats[b], criteri) for b in benchmarks}
            taula.append((nom, criteri, r))

        def clau_ordre(fila):
            r = fila[2]
            return (sum(r[b]["sentit_model"] for b in r if b.startswith("homografs")),
                    r.get("manual", {}).get("exactes", 0))

        millor = max(taula, key=clau_ordre)
        amb_fix = next((f for f in taula if f[1] == fix), None)
        fila_fix = amb_fix or (millor if clau == "motor" else None)
        if fila_fix is None:  # el criteri fix no era en la graella: es calcula a banda
            nom_fix = "sistema KenLM (CRITERI_KENLM)" if fix == CRITERI_KENLM else "fix"
            fila_fix = (nom_fix, fix, {b: avalua(puntuats[b], fix) for b in benchmarks})

        if args.graella_completa and clau != "motor":
            t0 = time.time()
            graella[clau] = [fila_graella(nom, c, r, puntuats, c == fila_fix[1]) for nom, c, r in taula]
            if not any(f["fix"] for f in graella[clau]):
                graella[clau].append(fila_graella(fila_fix[0], fila_fix[1], fila_fix[2], puntuats, True))
            print(f"  graella completa: {len(graella[clau])} criteris ({time.time() - t0:.0f} s)", flush=True)

        def descriu(fila):
            nom, _, r = fila
            d = {"criteri": nom}
            for b, v in r.items():
                d[b] = {k: v[k] for k in ("n_frases", "exactes", "bleu_mitja", "chrf_mitja", "ter_corpus",
                                          "wer_corpus", "sentit", "n_sentit", "sentit_model", "n_model")}
                if b == "manual":
                    d[b] |= gd_eixida(v["hipotesis"])
            return d

        cost = {"ms_frase": {b: round(segons[b] * 1000, 1) for b in benchmarks},
                "ms_frase_model": model_ms,
                "ms_crida": {b: round(model_ms[b] * len(benchmarks[b]) / crides[b], 3) if crides[b] else 0.0
                             for b in benchmarks},
                "fitxers": {f: carregador.cost.get(f) for f in carregador.fitxers(clau)}}
        resultat["models"][clau] = {
            "millor": descriu(millor), "fix": descriu(fila_fix), "cost": cost,
            "criteri_fix": {"marge": fix.marge, "per_defecte": fix.per_defecte, "lam": fix.lam,
                            "lam_colisio": fix.lam_colisio, "lam_irresoluble": fix.lam_irresoluble,
                            "desempat": fix.desempat},
            "graella": [{"criteri": nom, **{b: {k: v[k] for k in ("exactes", "sentit_model", "chrf_mitja")}
                                            for b, v in r.items()}} for nom, _, r in taula],
        }
        print(f"  millor: {millor[0]} -> " + ", ".join(
            f"{b}: sentit {millor[2][b]['sentit_model']}/{millor[2][b]['n_model']}, exactes {millor[2][b]['exactes']}"
            for b in benchmarks), flush=True)
        if args.detall is not None and (not args.detall or clau in args.detall):
            detalls[clau] = {
                "fix": (fila_fix[0], {b: detall(puntuats[b], fila_fix[1]) for b in benchmarks if b.startswith("homografs")}),
                "millor": (millor[0], {b: detall(puntuats[b], millor[1]) for b in benchmarks if b.startswith("homografs")}),
            }
        if model is not None and args.traces is not None and (not args.traces or clau in args.traces):
            t0 = time.time()
            fitxer = RESULTATS / f"compara_models_{sufix}_traces_{clau}.json"
            fitxer.write_text(json.dumps({"model": clau, "data": resultat["data"],
                                          "criteri": {"marge": fix.marge, "per_defecte": fix.per_defecte,
                                                      "lam": fix.lam, "lam_colisio": fix.lam_colisio,
                                                      "lam_irresoluble": fix.lam_irresoluble,
                                                      "desempat": fix.desempat},
                                          "frases": traces(puntuats, model, fix)}, ensure_ascii=False, indent=1),
                              encoding="utf-8")
            print(f"  traces -> {fitxer.name} ({time.time() - t0:.0f} s)", flush=True)
        del puntuats, taula
        gc.collect()

    (RESULTATS / f"compara_models_{sufix}.json").write_text(json.dumps(resultat, ensure_ascii=False, indent=1),
                                                          encoding="utf-8")
    (RESULTATS / f"compara_models_{sufix}.md").write_text(informe(resultat, benchmarks), encoding="utf-8")
    if graella:
        (RESULTATS / f"compara_models_{sufix}_graella.json").write_text(
            json.dumps({"data": resultat["data"], "benchmarks": list(benchmarks), "models": graella},
                       ensure_ascii=False), encoding="utf-8")
        print(f"-> {RESULTATS / f'compara_models_{sufix}_graella.json'}")
    if detalls:
        (RESULTATS / f"compara_models_{sufix}_detall.json").write_text(
            json.dumps(detalls, ensure_ascii=False, indent=1), encoding="utf-8")
        (RESULTATS / f"compara_models_{sufix}_detall.md").write_text(informe_detall(detalls, benchmarks),
                                                                     encoding="utf-8")
        print(f"-> {RESULTATS / f'compara_models_{sufix}_detall.md'}")
    print(f"\n-> {RESULTATS / f'compara_models_{sufix}.md'}")


def informe(resultat: dict, benchmarks: dict) -> str:
    md = [f"# Comparació de models per a les paraules ambigües ({resultat['data']})", ""]
    if resultat["limit"]:
        md += [f"**Prova amb només {resultat['limit']} frases per benchmark.**", ""]
    md += ["`sentit` = candidat esperat en col·lisions + irresolubles (on decidix el model); "
           "TER/WER, com més baix millor. El cost és el temps dins del model.", ""]
    for tipus, titol in (("fix", "Amb el criteri del sistema (marge 2, la catalana per defecte; "
                                 "els *_c1, CRITERI_KENLM)"),
                         ("millor", "Amb el millor criteri de cada model (triat sobre els homògrafs)")):
        md += [f"## {titol}", ""]
        cap = ["Model", "Criteri"]
        for b in benchmarks:
            cap += [f"{b}: sentit", f"{b}: exactes", f"{b}: chrF"]
        cap += ["manual: TER", "manual: WER", "manual: GD", "manual: GDV"]
        md += ["| " + " | ".join(cap) + " |", "|" + "---|" * len(cap)]
        for clau, m in resultat["models"].items():
            d = m[tipus]
            fila = [clau, d["criteri"]]
            for b in benchmarks:
                v = d[b]
                fila += [f"{v['sentit_model']}/{v['n_model']}" if v["n_model"] else "—",
                         f"{v['exactes']}/{v['n_frases']}", num(v["chrf_mitja"])]
            v = d.get("manual", {})
            fila += [num(v.get("ter_corpus")), num(v.get("wer_corpus")), num(v.get("gd"), 4), num(v.get("gdv"), 4)]
            md.append("| " + " | ".join(fila) + " |")
        md.append("")
    md += ["## Cost en CPU", "",
           "Temps dins del model (no el del motor), per frase en el manual i en els homògrafs v2 (on totes "
           "porten paraula ambigua), i per crida (una frase candidata).", "",
           "| Model | ms/frase (manual) | ms/frase (v2) | ms/crida | Memòria (MB) | Fitxer (MB) | Càrrega (s) |",
           "|---|---|---|---|---|---|---|"]
    for clau, m in resultat["models"].items():
        fitxers = [c for c in m["cost"]["fitxers"].values() if c]
        memoria = sum(c["memoria_mb"] for c in fitxers) if fitxers else 0
        fitxer = sum(c["fitxer_mb"] or 0 for c in fitxers) if fitxers else 0
        carrega = sum(c["carrega_s"] for c in fitxers) if fitxers else 0
        ms = m["cost"]["ms_frase_model"]
        crida = max(m["cost"]["ms_crida"].values(), default=0.0)
        md.append(f"| {clau} | {num(ms.get('manual'), 2)} | {num(ms.get('homografs_v2'), 2)} | {num(crida, 3)} | "
                  f"{memoria} | {fitxer or '—'} | {num(carrega, 1)} |")
    md += ["", "Memòria: la que afig cada fitxer de model en carregar-lo (VmRSS), sumant tots els que "
           "necessita el model (`diff` = valencià + català). `motor` no carrega cap model."]
    if any("fasttext" in m["cost"]["fitxers"] for m in resultat["models"].values()):
        md += ["", f"fastText puntua amb {resultat.get('fasttext_puntuacio', 'logits')}."]
    return "\n".join(md) + "\n"


if __name__ == "__main__":
    main()
