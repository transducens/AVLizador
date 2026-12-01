"""
sintetic.py -- Prepara per a Hugging Face el corpus sintètic d'homògrafs v2
(01/12/2026, `dades/sintetic_homografs_obert/`), el text sintètic que porta el
KenLM d'AVLizador a partir de la versió amb «sintètic v2», en
`dades/hf_benchmarks/sintetic/` (fora de git). El puja l'usuari:

    hf upload transducens/avlizador-synthetic-homographs-ca-va dades/hf_benchmarks/sintetic . --repo-type dataset

No és un benchmark: són dades d'entrenament. Porta les frases (català generat
per Qwen 3.6 35B-A3B, valencià fet per AVLizador), les fitxes de sentits, els
prompts de generació i de verificació i el mètode. Llicència CC BY 4.0
(dades generades per nosaltres, criteri del grup del 17/11/2026).

El sintètic v1 (25/11/2026, `dades/sintetic_homografs/`, escrit amb Claude) no
hi va: el model publicat només porta el v2 (decisió de l'usuari, 01/12/2026).

Ús (des de l'arrel del repositori):
    python scripts/hf_benchmarks/sintetic.py
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comu import (  # noqa: E402
    ARREL, AUTORS, GITHUB, LLICENCIES, ORG_PER_DEFECTE, autoria, banner, cita, escriu_jsonl, escriu_notice,
    prepara_desti, text_llicencia,
)

sys.path.insert(0, str(ARREL / "pipeline" / "03_seleccio_de_model" / "model_llengua" / "sintetic_obert"))
import genera  # noqa: E402

LLICENCIA = "cc-by-4.0"
DADES = ARREL / "dades" / "sintetic_homografs_obert"
MODEL_KENLM = "transducens/avlizador-kenlm-va"
MODEL_GENERADOR = "Qwen 3.6 35B-A3B (`qwen3.6:35b-a3b` in Ollama, Q4_K_M)"


def files() -> list[dict]:
    """Les frases del corpus, amb els noms de camp dels altres datasets."""
    fitxes = genera.carrega_fitxes(DADES / "fitxes_sentits")
    eixida = []
    for f in sorted((DADES / "corpus").glob("*.jsonl")):
        sentits = {s["id"]: s for s in fitxes[f.stem]["sentits"]}
        for linia in f.read_text(encoding="utf-8").splitlines():
            x = json.loads(linia)
            s = sentits[x["sentit"]]
            eixida.append({
                "id": x["id"], "oriental": x["catala"], "occidental": x["valencia"],
                "word": x["forma_cat"], "valencian_word": x["forma_val"],
                "sense": x["sentit"], "sense_gloss": s["glossa_en"], "category": s["categoria"],
                "label": "translate" if x["classe"] == "tradueix" else "keep",
                "verified": x.get("verificada", True),
            })
    return eixida


def _taula(fs: list[dict]) -> str:
    grups = defaultdict(Counter)
    for f in fs:
        grups[f["sense"].split(".")[0]][(f["sense"], f["sense_gloss"], f["label"])] += 1
    linies = ["| Group | Sense | Meaning | In Valencian | Sentences | Verified |", "|---|---|---|---|---|---|"]
    verif = Counter(f["sense"] for f in fs if f["verified"])
    formes = defaultdict(set)
    for f in fs:
        if f["label"] == "translate":
            formes[f["sense"]].add(f["valencian_word"])
    for g in sorted(grups):
        for (sentit, glossa, label), n in sorted(grups[g].items()):
            val = ("*" + "*, *".join(sorted(formes[sentit])) + "*") if label == "translate" else "kept"
            linies.append(f"| *{g}* | `{sentit}` | {glossa} | {val} | {n} | {verif[sentit]} |")
    return "\n".join(linies)


def fitxa(fs: list[dict], repo: str, estad: dict) -> str:
    n, n_verif = len(fs), sum(f["verified"] for f in fs)
    brutes = sum(v["brutes"] for v in estad.values())
    filtrades = sum(v["filtrades"] for v in estad.values())
    ex = next(f for f in fs if f["word"] == "nou" and f["label"] == "translate")
    nom, insignia, _, _ = LLICENCIES[LLICENCIA]
    titol = "AVLizador synthetic homograph sentences"
    return f"""---
pretty_name: {titol} (Catalan → Valencian)
language:
  - ca
license: {LLICENCIA}
task_categories:
  - text-generation
  - translation
tags:
  - catalan
  - valencian
  - dialect
  - dialectal-adaptation
  - synthetic
  - word-sense
size_categories:
  - 1K<n<10K
configs:
  - config_name: default
    data_files:
      - split: train
        path: data/train.jsonl
---
<p align="center">
  <img src="https://huggingface.co/datasets/{repo}/resolve/main/assets/banner.png" alt="{titol}" width="100%">
</p>

<p align="center">
  <a href="{GITHUB}"><img alt="Made for AVLizador" src="https://img.shields.io/badge/made%20for-AVLizador-1f6f8b?logo=github"></a>
  <img alt="Language" src="https://img.shields.io/badge/ca%20%E2%86%92%20ca--valencia-e8a33d">
  <img alt="License" src="https://img.shields.io/badge/license-{insignia}-13294b">
  <img alt="Synthetic" src="https://img.shields.io/badge/data-synthetic-8a5a9e">
  <img alt="Sentences" src="https://img.shields.io/badge/sentences-{n:,}-555">
</p>

# {titol}: Catalan → Valencian

**{n:,} synthetic sentence pairs** (Catalan / Valencian) for the **ambiguous
words** of Catalan → Valencian adaptation: Catalan words that have a
Valencian equivalent in only some of their senses (*nou* "nut" → *anou*, but
*nou* "new" or "nine" stays; *cop* "blow" → *colp*, "time" → *vegada*). Real
Valencian text has very few examples of some senses (*panolla*, *fartada*,
*llavadora*, *bragues*), so these sentences were **generated** to give the
language model that decides these words some context for every sense.

**This is training data, not a test set.** It is part of the training text
of AVLizador's Valencian KenLM model ([`{MODEL_KENLM}`](https://huggingface.co/{MODEL_KENLM})).

{autoria()}

## How it was made

1. **Sense cards** (`senses/`): for each of the 9 groups (17 Catalan forms),
   every reading of the word, including those the lexicon does not list
   (the verbs *deure* and *mancar*), with a short gloss in Catalan, Spanish
   and English, typical contexts, agreement notes and a hand-written example.
   Checked against the *Diccionari Normatiu Valencià* (AVL).
2. **Generation** ({brutes:,} raw sentences): an open-weights model,
   **{MODEL_GENERADOR}**, wrote **only the Catalan sentence**, 10 at a time,
   for one sense and one form, from the card (prompt in
   `prompts/generation.txt`; temperature 0.9, top-p 0.95). Each call asked
   for three different registers chosen at random.
3. **Filtering** ({filtrades:,} kept): 8-30 words; the target form exactly
   once; no other ambiguous word of the set; no metalinguistic sentences; no
   near-duplicates (word Jaccard ≥ 0.7) among themselves or with AVLizador's
   evaluation sets (homographs, manual benchmark, 151 sentences).
4. **Sense verification**: the same model chose the sense of each sentence
   among all the senses of its group, without knowing which one had been
   requested (`prompts/verification.txt`); sentences where it disagreed were
   asked again with reasoning, and only matching ones were kept. Neither
   Qwen 3.6 nor Gemma 3 12B recognise two senses (*calces* = "knickers",
   *reeixida* = "success" as a noun): those {n - n_verif} sentences were
   **not verified** (`verified: false`).
5. **Valencian side**: AVLizador's rule engine adapted each sentence and the
   form of the requested sense was placed at the ambiguous word, with the
   article and adjectives agreeing (*un cop* → *una vegada*,
   *la deu freda* → *el brollador fred*). Sentences where spaCy showed the
   wrong category or gender (an adjective right after a determiner, a noun
   with a determiner of the other gender) were dropped.

Final set: **{n:,} sentences**, {n_verif:,} verified. The weights of the
senses are in the cards (`pes`); for *reeixida* the noun was lowered to 0.3
after a test on real text.

| Catalan (generated) | Valencian (AVLizador) | Word → sense |
|---|---|---|
| {ex["oriental"]} | {ex["occidental"]} | *{ex["word"]}* → `{ex["sense"]}` |

## Fields

| Field | Description |
|---|---|
| `id` | `<GROUP>-T-NNNN` (sense that is translated) or `<GROUP>-Q-NNNN` (sense that is kept) |
| `oriental` | Catalan sentence (generated) |
| `occidental` | Valencian sentence (AVLizador) |
| `word` | The ambiguous Catalan form |
| `valencian_word` | The form in the Valencian sentence |
| `sense` | Sense id from the cards (`senses/<group>.json`) |
| `sense_gloss` | Short English gloss of the sense |
| `category` | Grammatical category of the sense (`n`, `adj`, `v`, `num`) |
| `label` | `translate` (the Valencian form differs) or `keep` |
| `verified` | Whether the sense was confirmed by the verification step |

## Senses

{_taula(fs)}

## How AVLizador uses it

The Valencian sentences, normalised and **repeated three times** (KenLM's
pruning drops n-grams seen only once), are appended to the training text of
the 5-gram KenLM model; the frequency table used as a prior stays the one
from the real text. Results are in the model card.

## Limitations

- **Synthetic Catalan**: the generator writes fluent but not perfect
  Catalan: some typos, a few Spanish-influenced forms and some forced
  sentences. They were not corrected by hand.
- **The Valencian side is automatic**: it is AVLizador's output, not a human
  translation, and it follows AVLizador's lexicon (*anou*, *colp*,
  *bragues*, *llavadora*…).
- **Unverified senses**: *calces* = "knickers" and *reeixida* as a noun.
- **Not independent of AVLizador's homograph benchmark**: no sentence is
  close to it, but common collocations repeat (*calces de cotó*, *manca de
  pluja*): about 13 % of the sentences share a three-word context around
  the ambiguous word with some benchmark sentence. Do not use it to
  evaluate.
- **Generator licence**: the Catalan sentences are outputs of {MODEL_GENERADOR};
  check its licence terms if you reuse them outside this dataset.

An earlier synthetic set (v1, 820 sentences, written with Claude) is in the
GitHub repository (`dades/sintetic_homografs/`); it is **not** part of this
dataset nor of the published model.

## License

{text_llicencia(LLICENCIA)}

{cita("avlizador_synthetic_homographs_2026", f"{titol}: synthetic Catalan-Valencian sentences for ambiguous words", repo)}"""


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--repo", default=f"{ORG_PER_DEFECTE}/avlizador-synthetic-homographs-ca-va",
                   help="org/nom del dataset")
    args = p.parse_args(argv)
    desti = prepara_desti("sintetic")
    fs = files()
    escriu_jsonl(desti / "data" / "train.jsonl", fs)
    shutil.copytree(DADES / "fitxes_sentits", desti / "senses")
    (desti / "prompts").mkdir()
    (desti / "prompts" / "generation.txt").write_text(genera.PROMPT_GENERA + "\n", encoding="utf-8")
    (desti / "prompts" / "verification.txt").write_text(genera.PROMPT_VERIFICA + "\n", encoding="utf-8")
    estad = json.loads((DADES / "estadistiques_filtra.json").read_text(encoding="utf-8"))
    (desti / "README.md").write_text(fitxa(fs, args.repo, estad), encoding="utf-8")
    escriu_notice(desti, "AVLizador synthetic homograph sentences (Catalan -> Valencian)", None,
                  altres=[f"The Catalan sentences were generated with {MODEL_GENERADOR.replace('`', '')};",
                          "the Valencian sentences were produced by AVLizador."],
                  llicencia=LLICENCIA)
    banner(desti / "assets" / "banner.png", "AVLizador synthetic homographs",
           "Synthetic training sentences · ambiguous words, Catalan → Valencian",
           "una  nou  ·  un  cop", "una  anou  ·  un  colp")
    print(f"sintetic: {len(fs)} frases -> {desti} ({args.repo})")


if __name__ == "__main__":
    main()
