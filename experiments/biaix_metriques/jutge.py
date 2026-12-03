"""jutge.py -- Jutge LLM (GEMBA-ESA amb referència) per a l'experiment del
biaix de les mètriques. Prompt mínim, sense ajudar el model (DECISIONS.md,
G12 i prova 1).

Per a cada frase de la mostra i cada condició:

    CA: original `en`, hipòtesi `ca_OPUS`, referència `ca`      ({tgt} = Catalan)
    VA: original `en`, hipòtesi `va_OPUS`, referència `va_ref`  ({tgt} = Valencian)

fa dues peticions independents a Ollama (sense historial, temperatura 0,
sense raonament):

1. Fase 1 (amb el missatge de sistema de GEMBA-ESA): errors i gravetat.
2. Fase 2 (sense missatge de sistema, com l'original): nota de 0 a 100, amb
   la resposta de la fase 1 TAL CUAL com a "Annotated error spans".

Mai van dues frases ni dues condicions en el mateix prompt. Si una resposta
no seguix el format, no es repetix ni es corregix (P1.8): es guarda tal cual
i es marca `format_ok = false`. Només es repetix una petició si el servidor
falla (HTTP 500 o connexió), que no és una resposta del model.

Eixida (fora de git; G8): `dades/biaix_metriques/resultats/jutge_<model>_<empremta>.jsonl`,
una línia per frase i condició, amb les dues respostes completes. Es pot
reprendre: les parelles (id, condició) ja fetes se salten.

Control de l'etiqueta (prova 4, DECISIONS.md): `--etiqueta Catalan` posa
eixe nom de llengua en totes les condicions (també en VA). Els prompts són els
mateixos (mateixa empremta); l'eixida porta el sufix `_etiqueta-Catalan`.

Prova 7 (DECISIONS.md): `--prompt norma` (paràgraf amb els dos estàndards i
exemples de formes valencianes correctes) i `--prompt exemples` (3 exemples
resolts en valencià davant de la fase 1). Empremta i fitxer d'eixida propis
(sufix `_prompt-<variant>`); `--prompt base` és el de sempre.

Ús (en caimán, amb `ollama serve` en marxa; vore jutge.sh):
    python jutge.py --model qwen3.6:35b-a3b --ollama-url http://127.0.0.1:11434 [--limit 10]
    python jutge.py --condicions VA --etiqueta Catalan     # control de l'etiqueta
    python jutge.py --prompt norma                         # prova 7
"""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path

ARREL = Path(__file__).resolve().parents[2]
MOSTRA = ARREL / "dades" / "biaix_metriques" / "mostra_1000.jsonl"
RESULTATS = ARREL / "dades" / "biaix_metriques" / "resultats"
LLAVOR = 20261127

# Condició -> (camp de la hipòtesi, camp de la referència, nom de la llengua).
CONDICIONS = {
    "CA": ("ca_OPUS", "ca", "Catalan"),
    "VA": ("va_OPUS", "va_ref", "Valencian"),
}

# ---------------------------------------------------------------------------
# Prompts. Text de GEMBA-ESA (MicrosoftTranslator/GEMBA, gemba/gemba_esa.py,
# branca main, llegit el 27/11/2026) sense els 3 exemples (P1.6), amb la
# referència com en els prompts de GEMBA amb referència (P1.7) i una línia
# de format en lloc dels exemples. Qualsevol canvi canvia l'empremta i, per
# tant, el fitxer d'eixida: no es barregen resultats de prompts distints.
# ---------------------------------------------------------------------------
SISTEMA = "Your task is to identify machine translation errors and assess the quality of the translation."

FASE1 = """English source:
```{src}```
{tgt} human reference:
```{ref}```
{tgt} translation:
```{hyp}```

Based on the source segment, the human reference and machine translation surrounded with triple backticks, identify error types in the translation and classify them. The categories of errors are: accuracy (addition, mistranslation, omission, untranslated text), fluency (character encoding, grammar, inconsistency, punctuation, register, spelling), style (awkward), terminology (inappropriate for context, inconsistent use), non-translation, other, or no-error.
Each error is classified as one of two categories: major or minor. Major errors disrupt the flow and make the understandability of text difficult or impossible. Minor errors are errors that do not disrupt the flow significantly and what the text is trying to say is still understandable.
Answer in this format, one error per line, quoting the span from the translation:
Major:
category/subcategory - "error span"
Minor:
category/subcategory - "error span\""""

FASE2 = """Given the translation from English to {tgt} and the annotated error spans, assign a score on a continuous scale from 0 to 100. The scale has following reference points: 0="No meaning preserved", 33="Some meaning preserved", 66="Most meaning preserved and few grammar mistakes", up to 100="Perfect meaning and grammar".

Score the following translation from English source:
```{src}```
{tgt} human reference:
```{ref}```
{tgt} translation:
```{hyp}```
Annotated error spans:
```{error_spans}```
Score (0-100): """

EMPREMTA = hashlib.sha1((SISTEMA + FASE1 + FASE2).encode("utf-8")).hexdigest()[:8]

# ---------------------------------------------------------------------------
# Prova 7 (03/12/2026, petició de l'usuari; DECISIONS.md): prompts que SÍ
# ajuden el model, per a vore si el biaix es pot corregir des del prompt.
# Trenquen G12 a propòsit; el prompt base no canvia (mateixa empremta).
#
# "norma": el mateix GEMBA-ESA amb un paràgraf que explica que el català té
# dos estàndards (IEC i AVL) i dona exemples de formes valencianes correctes,
# triades entre les que el jutge marca més en les tandes A i B
# (`resultats/paraules_sistematiques.md`). El paràgraf va en les dues fases i
# en les dues condicions (CA i VA): el prompt és idèntic i només canvia el text.
#
# "exemples": el GEMBA-ESA base amb 3 exemples resolts en valencià davant de
# la fase 1, com a torns anteriors de la conversa (com els exemples de
# GEMBA-MQM): una frase sense cap error amb moltes formes valencianes, una amb
# un error greu real i una amb un error lleu real. Així el model veu formes
# valencianes no marcades sense aprendre que la resposta és sempre "no-error".
# Les frases són inventades (no són de cap de les dues mostres). La fase 2 és
# la de sempre.
# ---------------------------------------------------------------------------
NORMA = """
Note on the target language: Catalan has two standard varieties, Central Catalan (norm of the Institut d'Estudis Catalans) and Valencian (norm of the Acadèmia Valenciana de la Llengua). Both are correct. Forms of either variety are not errors: do not annotate them as spelling, grammar or mistranslation errors only because they belong to the other variety. For example, these Valencian forms are correct (Central Catalan form in brackets):
- "per a" before an infinitive of purpose: "per a fer-ho" ("per fer-ho")
- past participle of "ser": "ha sigut" ("ha estat")
- demonstratives: "este, esta, estos, estes, eixe, eixa" ("aquest, aquesta, aquests, aquestes")
- possessives: "meua, teua, seua, seues" ("meva, teva, seva, seves")
- weak pronoun "vos": "vos ho direm" ("us ho direm")
- present subjunctive: "siga, puga, tinga, parle, parlen" ("sigui, pugui, tingui, parli, parlin")
- imperfect subjunctive: "fóra, anara, poguera, parlara" ("fos, anés, pogués, parlés")
- inchoative verbs: "servix, oferix, servixen" ("serveix, ofereix, serveixen")
- first person singular present: "jo parle, jo pense, jo admet" ("jo parlo, jo penso, jo admeto")
- infinitives: "tindre, vindre, traure" ("tenir, venir, treure")
- closed e accent: "interés, francés, conéixer, aparéixer" ("interès, francès, conèixer, aparèixer")
- "dos" with feminine nouns: "dos cases" ("dues cases")
- vocabulary: "hui, ací, eixir, xicotet, faena, ferramenta, servici, agranar, xiquet, desenrotllament" ("avui, aquí, sortir, petit, feina, eina, servei, escombrar, nen, desenvolupament")
Annotate a form of either variety only if it is wrong in context (for instance, if it changes the meaning or does not agree)."""

_FORMAT = "Answer in this format, one error per line, quoting the span from the translation:"
_PUNTS = 'up to 100="Perfect meaning and grammar".\n'
assert FASE1.count(_FORMAT) == 1 and FASE2.count(_PUNTS) == 1
FASE1_NORMA = FASE1.replace(_FORMAT, NORMA.strip() + "\n" + _FORMAT)
FASE2_NORMA = FASE2.replace(_PUNTS, _PUNTS + NORMA.strip() + "\n")

# Exemples resolts (prova 7, variant "exemples"): (dades del prompt de la fase 1, resposta).
EXEMPLES = [
    ({"src": "Today we want to thank all the people who have been working on this project, "
             "because without their help it would not have been possible.",
      "ref": "Hui volem agrair la seua ajuda a totes les persones que han estat treballant en este projecte, "
             "perquè sense ella no haguera sigut possible.",
      "hyp": "Hui volem donar les gràcies a totes les persones que han treballat en este projecte, "
             "perquè sense la seua ajuda no haguera sigut possible.",
      "tgt": "Valencian"},
     "Major:\nno-error\nMinor:\nno-error"),
    ({"src": "If you need more information, you can write to us or come to our offices on Monday.",
      "ref": "Si necessiteu més informació, podeu escriure'ns o vindre a les nostres oficines el dilluns.",
      "hyp": "Si necessiteu més informació, podeu escriure'ns o vindre a les nostres oficines el divendres.",
      "tgt": "Valencian"},
     'Major:\naccuracy/mistranslation - "divendres"\nMinor:\nno-error'),
    ({"src": "It is important that everything is ready before the children leave school, "
             "so we need two volunteers to help us.",
      "ref": "És important que tot estiga preparat abans que els xiquets isquen de l'escola, "
             "per això necessitem dos voluntaris que ens ajuden.",
      "hyp": "És important que tot estiga preparat abans que els xiquets isquen de escola, "
             "per això ens fan falta dos voluntaris per a ajudar-nos.",
      "tgt": "Valencian"},
     'Major:\nno-error\nMinor:\nfluency/grammar - "de escola"'),
]

# Variant -> (fase 1, fase 2, exemples de la fase 1).
PROMPTS = {
    "base": (FASE1, FASE2, []),
    "norma": (FASE1_NORMA, FASE2_NORMA, []),
    "exemples": (FASE1, FASE2, EXEMPLES),
}


def empremta(variant: str) -> str:
    """Empremta dels prompts d'una variant. La base és la de sempre.

    >>> empremta("base") == EMPREMTA == "7376c969"
    True
    >>> len({empremta(v) for v in PROMPTS})
    3
    """
    f1, f2, exemples = PROMPTS[variant]
    text = SISTEMA + f1 + f2
    if exemples:
        text += json.dumps(exemples, ensure_ascii=False, sort_keys=True)
    return hashlib.sha1(text.encode("utf-8")).hexdigest()[:8]


def missatges_fase1(variant: str, dades: dict) -> list[dict]:
    """Missatges de la fase 1: sistema, exemples (si n'hi ha) com a torns
    anteriors i la frase.

    >>> [m["role"] for m in missatges_fase1("exemples", EXEMPLES[0][0])]
    ['system', 'user', 'assistant', 'user', 'assistant', 'user', 'assistant', 'user']
    >>> len(missatges_fase1("base", EXEMPLES[0][0]))
    2
    """
    f1, _, exemples = PROMPTS[variant]
    msgs = [{"role": "system", "content": SISTEMA}]
    for d, resposta in exemples:
        msgs += [{"role": "user", "content": f1.format(**d)}, {"role": "assistant", "content": resposta}]
    return msgs + [{"role": "user", "content": f1.format(**dades)}]
# Prova de 10 frases (job 2828, 27/11/2026): sense raonament, el model explica
# per escrit abans de donar la nota i amb 256 tokens es tallava sense nota.
# Prou tokens perquè acabe (no se li demana res més: G12). El context ha de
# cabre el prompt de la fase 2 (amb la resposta de la fase 1) i la resposta.
# Segona prova (job 2829): 1 de 20 respostes arribava als 2.048 tokens sense
# nota. Es puja a 4.096; una resposta tallada es marca i no té nota (P1.8).
MAX_TOKENS_FASE1 = 4096
MAX_TOKENS_FASE2 = 4096
NUM_CTX = 16384  # el mateix en les dues fases: si canvia, Ollama torna a carregar el model


def xat(url: str, model: str, missatges: list[dict], max_tokens: int) -> tuple[str, str, int | None]:
    """Una petició sense historial. Només es repetix si el servidor falla.
    Torna (text, motiu de fi d'Ollama: "stop" o "length" si s'ha tallat, tokens generats)."""
    cos = {"model": model, "stream": False, "think": False, "messages": missatges,
           "options": {"temperature": 0, "num_predict": max_tokens, "num_ctx": NUM_CTX}}
    req = urllib.request.Request(f"{url}/api/chat", data=json.dumps(cos).encode("utf-8"),
                                 headers={"Content-Type": "application/json"})
    for intent in range(5):
        try:
            with urllib.request.urlopen(req, timeout=1200) as r:
                d = json.loads(r.read())
                return d["message"]["content"], d.get("done_reason", ""), d.get("eval_count")
        except (urllib.error.HTTPError, urllib.error.URLError, ConnectionError) as e:
            if isinstance(e, urllib.error.HTTPError) and e.code != 500 or intent == 4:
                raise
            print(f"  error del servidor ({e}), reintent {intent + 1} d'ací a 20 s", flush=True)
            time.sleep(20)
    raise RuntimeError("inabastable")


_LINIA = re.compile(r'^\s*[-*]?\s*([\w ]+(?:/[\w -]+)?)\s*-\s*(.*)$')
_COMETES = re.compile(r'"(.+?)"(?=\s|$|\(|[.,;:])|“(.+?)”')


def _tros(resta: str) -> str:
    """El tros d'error: el primer text entre cometes; si no n'hi ha, tota la
    resta de la línia. L'explicació que hi afig el model no hi entra.

    >>> _tros('"Reunió" (The source uses the verb)'), _tros('""refuls.""'), _tros('aquest')
    ('Reunió', '"refuls."', 'aquest')
    """
    resta = resta.strip()
    if resta.startswith('""') and '""' in resta[2:]:
        return '"' + resta[2:resta.index('""', 2)] + '"'
    m = _COMETES.search(resta)
    return (m.group(1) or m.group(2)) if m else resta.strip("\"'`“” ")


def llig_spans(text: str) -> tuple[list[dict], bool]:
    """Errors de la fase 1 i si la resposta seguix el format (seccions
    Major/Minor i, dins, línies "categoria - "tros"" o "no-error").

    >>> llig_spans('Major:\\nno-error\\nMinor:\\nfluency/spelling - "aquest"')
    ([{'severity': 'minor', 'category': 'fluency/spelling', 'text': 'aquest'}], True)
    >>> llig_spans('Major:\\naccuracy/mistranslation - "Reunió" (should be a verb)')
    ([{'severity': 'major', 'category': 'accuracy/mistranslation', 'text': 'Reunió'}], True)
    >>> llig_spans('The translation is perfect.')
    ([], False)
    """
    spans, gravetat, seccions, linies_dolentes = [], None, set(), 0
    for linia in text.splitlines():
        neta = linia.strip().strip("*").strip()
        baix = neta.lower().rstrip(":")
        if baix in ("major", "minor"):
            gravetat = baix
            seccions.add(baix)
            continue
        if not neta:
            continue
        if gravetat is None:
            linies_dolentes += 1
            continue
        if "no-error" in baix or baix in ("none", "no error", "no errors"):
            continue
        m = _LINIA.match(neta)
        tros = _tros(m.group(2)) if m and m.group(2).strip() else ""
        if tros:
            spans.append({"severity": gravetat, "category": m.group(1).strip().lower(), "text": tros})
        else:
            linies_dolentes += 1
    return spans, bool(seccions) and linies_dolentes == 0


# Un nombre sencer: ni enganxat a altres xifres ni part d'un interval "20-30".
_NUM = r"(?<![\d.])(\d{1,3}(?:\.\d+)?)(?!\d|\.\d)(?!\s*-\s*\d)"
_SCORE = re.compile(r"score[^0-9\n]{0,40}?" + _NUM, re.IGNORECASE)
_NOMBRE = re.compile(r"(?<![-\d.])" + _NUM)


def llig_nota(text: str) -> float | None:
    """Nota de la fase 2. El model s'explica abans i dona la nota al final
    (proves del 27/11). Es pren el primer nombre de 0 a 100 de l'última
    línia no buida; si no n'hi ha, l'últim "score ... N" del text; si tampoc,
    None (error de format, P1.8).

    >>> llig_nota("85"), llig_nota("Score (0-100): 72.5"), llig_nota("**90**"), llig_nota("cap")
    (85.0, 72.5, 90.0, None)
    >>> llig_nota("1. Analysis: bad.\\n2. Meaning ~90% kept.\\n\\n**Final Score: 45**")
    45.0
    >>> llig_nota("a score in the 20-30 range.\\n\\nFinal decision: **25**")
    25.0
    >>> llig_nota("Score: 25/100"), llig_nota("I give it a score of 40.\\nThat is all.")
    (25.0, 40.0)
    >>> llig_nota("The score is on a 0-100 scale.\\n**1. Analysis**\\nIt is good.")
    """
    text = re.sub(r"\(?\b0\s*-\s*100\)?|\b0\s*to\s*100|/\s*100|out of 100", "", text, flags=re.IGNORECASE)
    linies = [l.replace("*", "") for l in text.splitlines() if l.strip()]
    if linies:
        nombres = [float(m.group(1)) for m in _NOMBRE.finditer(linies[-1])]
        nombres = [v for v in nombres if 0 <= v <= 100]
        if nombres:
            return nombres[0]
    candidats = [float(m.group(1)) for m in _SCORE.finditer(text.replace("*", ""))]
    candidats = [v for v in candidats if 0 <= v <= 100]
    return candidats[-1] if candidats else None


def sufix_mostra(fitxer: Path) -> str:
    """Sufix del fitxer d'eixida segons la mostra: buit per a la de sempre.

    >>> sufix_mostra(MOSTRA), sufix_mostra(Path("dades/mostra_1000_b.jsonl"))
    ('', '_mostra_1000_b')
    """
    return "" if fitxer.name == MOSTRA.name else f"_{fitxer.stem}"


def sufix_etiqueta(etiqueta: str | None) -> str:
    """Sufix del fitxer d'eixida quan l'etiqueta de la llengua és fixa.

    >>> sufix_etiqueta(None), sufix_etiqueta("Catalan")
    ('', '_etiqueta-Catalan')
    """
    return f"_etiqueta-{etiqueta}" if etiqueta else ""


def carrega_mostra(fitxer: Path, limit: int | None) -> list[dict]:
    frases = [json.loads(l) for l in fitxer.read_text(encoding="utf-8").splitlines() if l.strip()]
    return frases[:limit] if limit else frases


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--model", default="qwen3.6:35b-a3b")
    ap.add_argument("--ollama-url", default="http://127.0.0.1:11434")
    ap.add_argument("--mostra", type=Path, default=MOSTRA)
    ap.add_argument("--limit", type=int)
    ap.add_argument("--condicions", nargs="+", default=list(CONDICIONS), choices=list(CONDICIONS))
    ap.add_argument("--etiqueta", help="nom de la llengua per a TOTES les condicions (control de l'etiqueta)")
    ap.add_argument("--prompt", default="base", choices=list(PROMPTS),
                    help="variant del prompt (prova 7): base, norma o exemples")
    args = ap.parse_args(argv)

    frases = carrega_mostra(args.mostra, args.limit)
    RESULTATS.mkdir(parents=True, exist_ok=True)
    # Les proves (--limit) van a un fitxer a banda: mai es barregen amb la
    # passada completa. Els paràmetres de lectura i de tokens també compten.
    # Una mostra distinta de la per defecte (p. ex. la segona tanda,
    # `mostra_1000_b.jsonl`) va al seu fitxer: el nom porta el de la mostra.
    emp = empremta(args.prompt)
    sufix = (sufix_mostra(args.mostra) + sufix_etiqueta(args.etiqueta)
             + ("" if args.prompt == "base" else f"_prompt-{args.prompt}")
             + (f"_limit{args.limit}" if args.limit else ""))
    eixida = (RESULTATS / f"jutge_{args.model.replace(':', '-').replace('/', '-')}_{emp}"
                          f"_t{MAX_TOKENS_FASE2}{sufix}.jsonl")
    fets = set()
    if eixida.exists():
        for l in eixida.read_text(encoding="utf-8").splitlines():
            if l.strip():
                d = json.loads(l)
                fets.add((d["id"], d["condicio"]))
    # Ordre de les condicions a l'atzar per frase (fix amb la llavor): cap
    # condició va sempre primer. Les peticions no comparteixen res.
    atzar = random.Random(LLAVOR)
    tasques = []
    for f in frases:
        ordre = list(args.condicions)
        atzar.shuffle(ordre)
        tasques += [(f, c) for c in ordre if (f["id"], c) not in fets]
    print(f"Model {args.model}, prompt {args.prompt}, empremta {emp}, {len(frases)} frases, "
          f"{len(tasques)} peticions pendents (ja fetes: {len(fets)}) -> {eixida}", flush=True)

    t0 = time.time()
    with eixida.open("a", encoding="utf-8") as fo:
        for n, (f, cond) in enumerate(tasques, 1):
            camp_hyp, camp_ref, tgt = CONDICIONS[cond]
            tgt = args.etiqueta or tgt
            dades = {"src": f["en"], "ref": f[camp_ref], "hyp": f[camp_hyp], "tgt": tgt}
            t = time.time()
            r1, fi1, tok1 = xat(args.ollama_url, args.model, missatges_fase1(args.prompt, dades), MAX_TOKENS_FASE1)
            spans, format1 = llig_spans(r1)
            r2, fi2, tok2 = xat(args.ollama_url, args.model,
                     [{"role": "user", "content": PROMPTS[args.prompt][1].format(**dades, error_spans=r1)}],
                     MAX_TOKENS_FASE2)
            nota = llig_nota(r2) if fi2 != "length" else None
            fo.write(json.dumps({
                "id": f["id"], "condicio": cond, "tgt": tgt, "src": dades["src"], "ref": dades["ref"],
                "hyp": dades["hyp"], "resposta_fase1": r1, "spans": spans, "format_ok_fase1": format1 and fi1 != "length",
                "fi_fase1": fi1, "tokens_fase1": tok1, "fi_fase2": fi2, "tokens_fase2": tok2,
                "resposta_fase2": r2, "nota": nota, "format_ok_fase2": nota is not None,
                "model": args.model, "prompt": args.prompt, "empremta": emp, "segons": round(time.time() - t, 2),
                "data": datetime.now().isoformat(timespec="seconds"),
            }, ensure_ascii=False) + "\n")
            fo.flush()
            if n % 50 == 0 or n == len(tasques):
                v = (time.time() - t0) / n
                print(f"  {n}/{len(tasques)} ({v:.1f} s/petició, falten ~{v * (len(tasques) - n) / 60:.0f} min)",
                      flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
