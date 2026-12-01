"""Corpus sintètic d'homògrafs amb un model obert (01/12/2026).

Substituix el corpus de `dades/sintetic_homografs/` (generat amb Claude, rama
`kenlm-sintetic`), que de moment no es fa servir. Les frases ixen de les
fitxes de sentits (`dades/sintetic_homografs_obert/fitxes_sentits/`): el
model escriu NOMÉS la frase catalana amb el sentit demanat, una segona
passada del model diu de quin sentit és (sense saber quin s'havia demanat) i
el valencià el fa AVLizador, posant a la paraula ambigua la forma del sentit.

Passos (cada un llig l'eixida de l'anterior i es pot tornar a llançar: el
que ja està fet no es repetix):

  genera    el model escriu frases catalanes -> brut/<grup>.jsonl
  filtra    regles de format (una aparició, 8-30 paraules, cap altra paraula
            ambigua, repetides, benchmarks...) -> filtrades/<grup>.jsonl
  verifica  el model tria el sentit de cada frase entre tots els del grup
            -> verificades/<grup>.jsonl (camp `sentit_vist`)
  valencia  AVLizador (motor + candidat forçat) -> corpus/<grup>.jsonl

`genera`, `filtra` i `verifica` només usen la biblioteca estàndard (van a
Abaco amb el python3 del sistema i un Ollama propi; vore `genera.sh`).
`valencia` necessita el paquet `avlizador` amb spaCy.

Exemple (prova de 20 frases per grup, en local amb Ollama):

    python genera.py genera --grups nou cop --brutes 20 --model qwen3.6:35b-a3b
    python genera.py filtra
    python genera.py verifica --model qwen3.6:35b-a3b
    python genera.py valencia
"""

from __future__ import annotations

import argparse
import hashlib
import json
import random
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.request
from collections import Counter
from pathlib import Path

# La rel del repositori (fora del repositori, com a Abaco, les rutes es passen
# amb --fitxes, --dades i --benchmarks).
ARREL = next((p for p in Path(__file__).resolve().parents if (p / "dades").is_dir() and (p / "src").is_dir()),
             Path.cwd())
DADES = ARREL / "dades" / "sintetic_homografs_obert"
FITXES = DADES / "fitxes_sentits"
# Els benchmarks d'avaluació: cap frase sintètica s'hi ha d'assemblar.
BENCHMARKS = [ARREL / "dades" / "benchmarks" / d for d in ("homografs", "manual", "curat_151")]

# Paraules ambigües que no són de cap fitxa però que no han d'aparéixer en
# cap frase: l'altra traducció de "cop" i "gandula" (fora del lèxic des del
# 26/11/2026, però en els benchmarks).
PROHIBIDES_EXTRA = {"colp", "colps", "vegada", "vegades", "gandula", "gandules"}

REGISTRES = [
    "notícia de diari", "text administratiu o oficial", "conversa entre amics", "narració literària",
    "recepta o consell de cuina", "crònica esportiva", "divulgació científica", "text d'història",
    "missatge personal", "guia de viatge o de natura", "anunci o publicitat", "entrevista",
    "text escolar", "opinió o columna", "instruccions o manual",
]

PROMPT_GENERA = """You write example sentences in standard Central Catalan (the standard of Barcelona: "aquest", verbs in "-eix", present subjunctive in "-i", "avui", "aquí", "nen", "sortir", "tenir", "meva/seva", "servei").

Target word: «{forma}» ({nombre}).
Meaning that EVERY sentence must use: {glossa_ca}
(Spanish: {glossa_es}. English: {glossa_en}. Category: {categoria}.)

The same word has other meanings. Do NOT use any of these:
{altres}

Typical contexts for the required meaning (vary them, do not always use the same): {contextos}
Do not use: {evitar}{instruccio}
Example with the required meaning (do not copy it, do not reuse its words): {exemple}

Write {k} different sentences. Rules:
1. Each sentence contains the exact form «{forma}» exactly once.
2. Each sentence has between 8 and 30 words, is complete and ends with a full stop.
3. The context makes the required meaning clear to a reader who knows nothing else, without always using the same clues.
4. Mix these registers: {registres}. Vary the position of the word (beginning, middle, end) and what goes before it (article, "un/una", demonstrative, possessive, number, adjective, nothing).
5. Never use these words: {prohibides}. Do not write the numbers nine or ten in letters.
6. No names of real people, no brands, no sentences about the word itself or its meaning.
7. Grammatical agreement must be correct.

Answer with only a JSON array of {k} strings."""

PROMPT_VERIFICA = """Catalan sentence: {frase}

What does the word «{paraula}» mean in this sentence?
{opcions}

Answer with only the letter of the right option."""


def empremta(text: str) -> str:
    return hashlib.md5(text.encode("utf-8")).hexdigest()[:8]


# --- Fitxes ---------------------------------------------------------------

def carrega_fitxes(directori: Path) -> dict[str, dict]:
    return {f.stem: json.loads(f.read_text(encoding="utf-8")) for f in sorted(directori.glob("*.json"))}


def prohibides(fitxes: dict[str, dict], forma: str) -> set[str]:
    """Totes les formes ambigües menys la de la frase.

    >>> f = {"nou": {"formes_cat": {"nou": "sg", "nous": "pl"}}, "deu": {"formes_cat": {"deu": "sg"}}}
    >>> sorted(prohibides(f, "nou"))[:3]
    ['colp', 'colps', 'deu']
    >>> "nous" in prohibides(f, "nou"), "nou" in prohibides(f, "nou")
    (True, False)
    """
    totes = {fm for fitxa in fitxes.values() for fm in fitxa["formes_cat"]} | PROHIBIDES_EXTRA
    return totes - {forma}


def sentits_generables(fitxa: dict) -> list[dict]:
    return [s for s in fitxa["sentits"] if s.get("generar", True) and s.get("pes", 0) > 0]


# --- Ollama ---------------------------------------------------------------

def xat(url: str, model: str, prompt: str, temperatura: float, llavor: int, max_tokens: int,
        pensa: bool = False, intents: int = 4) -> str:
    cos = {"model": model, "stream": False, "think": pensa,
           "messages": [{"role": "user", "content": prompt}],
           "options": {"temperature": temperatura, "top_p": 0.95, "seed": llavor,
                       "num_predict": max_tokens, "num_ctx": 4096}}
    for intent in range(intents):
        try:
            req = urllib.request.Request(f"{url}/api/chat", data=json.dumps(cos).encode("utf-8"),
                                         headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=900) as r:
                return json.loads(r.read().decode("utf-8"))["message"]["content"]
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            if intent == intents - 1:
                raise
            print(f"  error d'Ollama ({e}); reintent {intent + 1}", file=sys.stderr)
            time.sleep(10 * (intent + 1))
    raise RuntimeError("inabastable")


def llig_llista(text: str) -> list[str]:
    """La llista JSON de la resposta (o, si no ho és, una frase per línia).

    >>> llig_llista('Ací van: ["Una frase.", "Una altra."] fi')
    ['Una frase.', 'Una altra.']
    >>> llig_llista('1. Primera frase.\\n2) Segona frase.')
    ['Primera frase.', 'Segona frase.']
    """
    inici, fi = text.find("["), text.rfind("]")
    if 0 <= inici < fi:
        try:
            dades = json.loads(text[inici:fi + 1])
            if isinstance(dades, list):
                return [str(x).strip() for x in dades if str(x).strip()]
        except json.JSONDecodeError:
            pass
    linies = [re.sub(r'^\s*(?:\d+[.)]|[-*•])\s*', "", l).strip().strip('"') for l in text.splitlines()]
    return [l for l in linies if l]


def llig_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]


def afig_jsonl(path: Path, files: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        for fila in files:
            f.write(json.dumps(fila, ensure_ascii=False) + "\n")


# --- genera ---------------------------------------------------------------

def objectius(fitxa: dict, brutes: int) -> list[tuple[dict, str, int]]:
    """(sentit, forma, nombre de frases brutes) per a un grup.

    >>> fitxa = {"sentits": [{"pes": 0.5, "formes": {"nou": "anou", "nous": "anous"}},
    ...                      {"pes": 0.5, "formes": {"nou": "nou"}}, {"pes": 0, "formes": {"nou": "nou"}}]}
    >>> [(s["formes"][f], f, n) for s, f, n in objectius(fitxa, 40)]
    [('anou', 'nou', 10), ('anous', 'nous', 10), ('nou', 'nou', 20)]
    """
    eixida = []
    for sentit in sentits_generables(fitxa):
        formes = list(sentit["formes"])
        total = round(brutes * sentit["pes"])
        for i, forma in enumerate(formes):
            eixida.append((sentit, forma, total // len(formes) + (1 if i < total % len(formes) else 0)))
    return eixida


def prompt_genera(fitxa: dict, sentit: dict, forma: str, k: int, prohib: set[str], rnd: random.Random) -> str:
    altres = [s for s in fitxa["sentits"] if s["id"] != sentit["id"] and forma in s["formes"]]
    exemples = [e["ca"] for e in sentit.get("exemples", [])]
    return PROMPT_GENERA.format(
        forma=forma, nombre="plural" if fitxa["formes_cat"][forma] == "pl" else "singular",
        glossa_ca=sentit["glossa_ca"], glossa_es=sentit["glossa_es"], glossa_en=sentit["glossa_en"],
        categoria=sentit["categoria"],
        altres="\n".join(f"- {s['glossa_ca']} (Spanish: {s['glossa_es']})" for s in altres) or "- (none)",
        contextos="; ".join(sentit.get("contextos", [])),
        evitar="; ".join(sentit.get("evitar", [])) or "(nothing else)",
        instruccio=f"\nImportant: {sentit['instruccio']}" if sentit.get("instruccio") else "",
        exemple=rnd.choice(exemples) if exemples else "(none)",
        k=k, registres=", ".join(rnd.sample(REGISTRES, 3)),
        prohibides=", ".join(sorted(prohib)),
    )


def cmd_genera(args) -> None:
    fitxes = carrega_fitxes(args.fitxes)
    for grup in args.grups or list(fitxes):
        fitxa = fitxes[grup]
        eixida = args.dades / "brut" / f"{grup}.jsonl"
        fetes = Counter((f["sentit"], f["forma"]) for f in llig_jsonl(eixida))
        crides = Counter((f["sentit"], f["forma"], f["crida"]) for f in llig_jsonl(eixida))
        for sentit, forma, objectiu in objectius(fitxa, args.brutes):
            crida = len({c for (s, fm, c) in crides if s == sentit["id"] and fm == forma})
            buides = 0
            while fetes[(sentit["id"], forma)] < objectiu:
                llavor_text = f"{args.llavor}|{grup}|{sentit['id']}|{forma}|{crida}"
                rnd = random.Random(llavor_text)
                prompt = prompt_genera(fitxa, sentit, forma, args.k, prohibides(fitxes, forma), rnd)
                t0 = time.time()
                resposta = xat(args.ollama_url, args.model, prompt, args.temperatura,
                               int(empremta(llavor_text), 16), 2000)
                frases = llig_llista(resposta)
                files = [{"id": f"{sentit['id']}|{forma}|c{crida}|{i}", "grup": grup, "sentit": sentit["id"],
                          "forma": forma, "crida": crida, "frase": fr, "model": args.model,
                          "temperatura": args.temperatura, "prompt": empremta(PROMPT_GENERA)}
                         for i, fr in enumerate(frases)]
                afig_jsonl(eixida, files)
                fetes[(sentit["id"], forma)] += len(files)
                print(f"{grup} {sentit['id']} {forma} crida {crida}: {len(files)} frases "
                      f"({time.time() - t0:.1f} s; {fetes[(sentit['id'], forma)]}/{objectiu})", flush=True)
                crida += 1
                buides = 0 if files else buides + 1
                if buides >= 3:  # el model no torna res aprofitable
                    print(f"  ATENCIÓ: {sentit['id']} {forma} sense frases, es deixa", file=sys.stderr)
                    break


# --- filtra ---------------------------------------------------------------

_PARAULA = r"[\w·]+"


def normalitza(text: str) -> str:
    t = unicodedata.normalize("NFC", text).lower().replace("’", "'")
    return re.sub(r"\s+", " ", t).strip()


def paraules(text: str) -> list[str]:
    """Paraules en minúscula, amb l'apòstrof separat ("l'anou" -> "anou").

    >>> paraules("L'esquirol amaga la nou, i d'altres col·leccions.")
    ['esquirol', 'amaga', 'la', 'nou', 'i', 'altres', 'col·leccions']
    """
    return [re.sub(r"^[a-z]'", "", p) for p in re.findall(r"[\w·']+", normalitza(text))
            if re.sub(r"^[a-z]'", "", p).strip("'")]


def jaccard(a: set, b: set) -> float:
    return len(a & b) / len(a | b) if a | b else 0.0


_METALINGUISTIC = re.compile(r"\b(paraula|significa|vol dir|accepci[óo])\b")


def motiu_descart(frase: str, forma: str, prohib: set[str]) -> str | None:
    """Per què no val una frase (None si val).

    >>> p = {"deu", "nous"}
    >>> motiu_descart("Ha trencat la nou amb un martell de fusta molt pesat.", "nou", p) is None
    True
    >>> motiu_descart("La nou i una altra nou van caure de l'arbre del pati ahir.", "nou", p)
    'aparicions: 2'
    >>> motiu_descart("Va menjar nou nous de l'arbre del pati abans de sopar.", "nou", p)
    'prohibida: nous'
    >>> motiu_descart("Una nou.", "nou", p)
    'llargària: 2'
    """
    ps = paraules(frase)
    n = ps.count(forma)
    if n != 1:
        return f"aparicions: {n}"
    if not 8 <= len(frase.split()) <= 30:
        return f"llargària: {len(frase.split())}"
    if not frase.rstrip().endswith((".", "!", "?")):
        return "sense punt final"
    for p in ps:
        if p in prohib:
            return f"prohibida: {p}"
    if _METALINGUISTIC.search(normalitza(frase)):
        return "metalingüística"
    return None


def frases_benchmarks(directoris: list[Path]) -> list[set]:
    """Conjunts de paraules del costat català dels benchmarks."""
    eixida = []
    for f in (f for d in directoris if d.exists() for f in d.rglob("*.json")):
        try:
            dades = json.loads(f.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError):
            continue
        files = dades if isinstance(dades, list) else next((v for v in dades.values() if isinstance(v, list)), [])
        for fila in files:
            if isinstance(fila, dict):
                for camp in ("oriental", "catala", "text"):
                    if isinstance(fila.get(camp), str):
                        eixida.append(set(paraules(fila[camp])))
    return eixida


def cmd_filtra(args) -> None:
    fitxes = carrega_fitxes(args.fitxes)
    bench = frases_benchmarks(args.benchmarks)
    print(f"Benchmarks: {len(bench)} frases")
    estad = {}
    for grup in args.grups or list(fitxes):
        brutes = llig_jsonl(args.dades / "brut" / f"{grup}.jsonl")
        bones, motius, vistes = [], Counter(), []
        for fila in brutes:
            motiu = motiu_descart(fila["frase"], fila["forma"], prohibides(fitxes, fila["forma"]))
            conj = set(paraules(fila["frase"]))
            if motiu is None and any(jaccard(conj, v) >= args.jaccard for v in vistes):
                motiu = "quasi repetida"
            if motiu is None and any(jaccard(conj, b) >= args.jaccard for b in bench):
                motiu = "massa semblant a un benchmark"
            if motiu is None:
                vistes.append(conj)
                bones.append(fila)
            else:
                motius[motiu.split(":")[0]] += 1
        path = args.dades / "filtrades" / f"{grup}.jsonl"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("".join(json.dumps(f, ensure_ascii=False) + "\n" for f in bones), encoding="utf-8")
        estad[grup] = {"brutes": len(brutes), "filtrades": len(bones), "descarts": dict(motius)}
        print(f"{grup}: {len(bones)}/{len(brutes)} {dict(motius)}")
    # S'actualitza (no es reescriu): a Abaco cada tasca filtra un sol grup.
    path_estad = args.dades / "estadistiques_filtra.json"
    anteriors = json.loads(path_estad.read_text(encoding="utf-8")) if path_estad.exists() else {}
    path_estad.write_text(json.dumps({**anteriors, **estad}, ensure_ascii=False, indent=2), encoding="utf-8")


# --- verifica -------------------------------------------------------------

def opcions_verifica(fitxa: dict, forma: str, rnd: random.Random) -> list[dict]:
    """Tots els sentits del grup que tenen esta forma, en ordre aleatori."""
    sentits = [s for s in fitxa["sentits"] if forma in s["formes"]]
    rnd.shuffle(sentits)
    return sentits


def pregunta_sentit(args, fitxa: dict, fila: dict, pensa: bool) -> tuple[str | None, str]:
    """El sentit que veu el model en la frase (None: cap o sense resposta)."""
    rnd = random.Random(f"{args.llavor}|{fila['id']}")
    sentits = opcions_verifica(fitxa, fila["forma"], rnd)
    lletres = "ABCDEFG"[:len(sentits) + 1]
    opcions = "\n".join(f"{l}. {s['glossa_ca']} (Spanish: {s['glossa_es']})" for l, s in zip(lletres, sentits))
    opcions += f"\n{lletres[-1]}. None of these, or it is not clear."
    prompt = PROMPT_VERIFICA.format(frase=fila["frase"], paraula=fila["forma"], opcions=opcions)
    resposta = xat(args.ollama_url, args.model, prompt, 0.0, 0, 8000 if pensa else 20, pensa).strip()
    m = re.search(r"\b([A-G])\b", resposta[-20:] if pensa else resposta)
    lletra = m.group(1) if m else ""
    vist = sentits[lletres.index(lletra)]["id"] if lletra and lletra in lletres[:-1] else None
    return vist, resposta[:200]


def sentit_final(fila: dict) -> str | None:
    """El que diu la verificació: la resposta amb raonament si n'hi ha."""
    return fila["sentit_vist_pensa"] if "sentit_vist_pensa" in fila else fila.get("sentit_vist")


def cmd_verifica(args) -> None:
    """Primer, sense raonament, totes les frases; després, amb raonament,
    només les que no coincidixen amb el sentit demanat (01/12/2026: el
    raonament costa 1.300-3.900 tokens per frase; sense, el model s'equivoca
    en les paraules rares: 'reeixida' nom, 'calces' = bragues, 'un cop' +
    participi)."""
    fitxes = carrega_fitxes(args.fitxes)
    for grup in args.grups or list(fitxes):
        fitxa = fitxes[grup]
        eixida = args.dades / "verificades" / f"{grup}.jsonl"
        fetes = {f["id"] for f in llig_jsonl(eixida)}
        pendents = [f for f in llig_jsonl(args.dades / "filtrades" / f"{grup}.jsonl") if f["id"] not in fetes]
        sense_verificar = {s["id"] for s in fitxa["sentits"] if s.get("verificar") is False}
        for n, fila in enumerate(pendents, 1):
            if fila["sentit"] in sense_verificar:
                # Sentits que cap model obert coneix (calces = bragues, reeixida
                # nom; 01/12/2026): no es verifiquen, es revisa una mostra a mà.
                afig_jsonl(eixida, [{**fila, "sentit_vist": fila["sentit"], "sense_verificar": True}])
                continue
            vist, resposta = pregunta_sentit(args, fitxa, fila, False)
            afig_jsonl(eixida, [{**fila, "sentit_vist": vist, "resposta_verifica": resposta,
                                 "model_verifica": args.model, "prompt_verifica": empremta(PROMPT_VERIFICA)}])
            if n % 50 == 0 or n == len(pendents):
                print(f"{grup}: {n}/{len(pendents)} verificades sense raonament", flush=True)
        if args.sense_pensa:
            continue
        files = llig_jsonl(eixida)
        dubtoses = [i for i, f in enumerate(files) if f["sentit_vist"] != f["sentit"] and "sentit_vist_pensa" not in f]
        for n, i in enumerate(dubtoses, 1):
            vist, resposta = pregunta_sentit(args, fitxa, files[i], True)
            files[i] = {**files[i], "sentit_vist_pensa": vist, "resposta_verifica_pensa": resposta}
            if n % 10 == 0 or n == len(dubtoses):
                eixida.write_text("".join(json.dumps(f, ensure_ascii=False) + "\n" for f in files), encoding="utf-8")
                print(f"{grup}: {n}/{len(dubtoses)} dubtoses amb raonament", flush=True)
        final = Counter(sentit_final(f) == f["sentit"] for f in files)
        print(f"{grup}: {final[True]}/{len(files)} coincidixen al final", flush=True)


# --- valencia -------------------------------------------------------------

def cmd_valencia(args) -> None:
    from avlizador.traductor_cat_val.model_llengua import _motor
    from avlizador.traductor_cat_val.rules import separa_prefix_elidit
    from avlizador.traductor_cat_val.model_llengua.punts import (TIPUS, aplica_candidat, base_neutra, detecta,
                                                               detokenize)

    motor, punts = _motor()
    fitxes = carrega_fitxes(args.fitxes)
    estad = {}
    for grup in args.grups or list(fitxes):
        fitxa = fitxes[grup]
        sentits = {s["id"]: s for s in fitxa["sentits"]}
        adj_tradueix = any(s["categoria"] == "adj" and s["tradueix"] for s in fitxa["sentits"])
        files, motius = [], Counter()
        comptador = Counter()
        for fila in llig_jsonl(args.dades / "verificades" / f"{grup}.jsonl"):
            if sentit_final(fila) != fila["sentit"]:
                motius["verificació"] += 1
                continue
            tokens = motor.tradueix_tokens(fila["frase"])
            trobats = detecta(tokens, punts, TIPUS)
            if len(trobats) != 1 or trobats[0].paraula.lower() != fila["forma"]:
                motius[f"punts detectats: {len(trobats)}" if len(trobats) != 1 else "un altre punt"] += 1
                continue
            sentit = sentits[fila["sentit"]]
            candidat = sentit["formes"][fila["forma"]]
            punt = trobats[0]
            # Comprovacions amb spaCy (01/12/2026): el generador escriu de
            # vegades l'altra categoria ("ha estat una reeixida" demanat com a
            # adjectiu) o el gènere equivocat ("el nou" com a fruit), i el
            # verificador no ho veu.
            abans = next((t for t in reversed(tokens[:punt.index]) if not t.surface.isspace()), None)
            despres = next((t for t in tokens[punt.index + 1:] if not t.surface.isspace()), None)
            det_abans = bool(punt.prefix) or (abans is not None and abans.pos == "DET")
            # "el nou director"; però no "cop d'estat" ("d'estat" és un sol token NOUN)
            anteposat = (despres is not None and despres.pos in ("NOUN", "PROPN")
                         and separa_prefix_elidit(despres.surface) is None)
            if sentit["categoria"] == "adj" and det_abans and not anteposat:
                motius["adjectiu darrere de determinant"] += 1
                continue
            # "la reeixida presentació" és l'adjectiu, que es tradueix. Només als grups amb un
            # adjectiu que es tradueix (reeixida): spaCy dona NOUN a molts adjectius posposats
            # ("deu subterrània", "nous picades") i es perdrien frases bones.
            if sentit["categoria"] == "n" and anteposat and adj_tradueix:
                motius["nom davant d'un altre nom"] += 1
                continue
            genere_det = {"Masc": "m", "Fem": "f"}.get(punt.genere_det, "")
            if sentit["categoria"] == "n" and genere_det and genere_det != sentit.get("genere_cat", genere_det):
                motius["determinant d'un altre gènere"] += 1
                continue
            valencia = detokenize(aplica_candidat(base_neutra(motor, fila["frase"], [punt]), punt, candidat))
            classe = "tradueix" if sentit["tradueix"] else "es_queda"
            comptador[classe] += 1
            files.append({"id": f"{grup.upper()}-{'T' if sentit['tradueix'] else 'Q'}-{comptador[classe]:04d}",
                          "grup": grup, "classe": classe, "sentit": fila["sentit"], "forma_cat": fila["forma"],
                          "forma_val": candidat, "catala": fila["frase"], "valencia": valencia,
                          "model": fila["model"], "id_brut": fila["id"],
                          "verificada": not fila.get("sense_verificar", False)})
        path = args.dades / "corpus" / f"{grup}.jsonl"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("".join(json.dumps(f, ensure_ascii=False) + "\n" for f in files), encoding="utf-8")
        estad[grup] = {"corpus": len(files), "per_sentit": dict(Counter(f["sentit"] for f in files)),
                       "descarts": dict(motius)}
        print(f"{grup}: {len(files)} {dict(Counter(f['sentit'] for f in files))} descarts {dict(motius)}")
    (args.dades / "estadistiques_valencia.json").write_text(json.dumps(estad, ensure_ascii=False, indent=2),
                                                           encoding="utf-8")


# --- main -----------------------------------------------------------------

def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="ordre", required=True)
    for nom in ("genera", "filtra", "verifica", "valencia"):
        p = sub.add_parser(nom)
        p.add_argument("--fitxes", type=Path, default=FITXES)
        p.add_argument("--dades", type=Path, default=DADES, help="carpeta d'eixida (brut/, filtrades/...)")
        p.add_argument("--grups", nargs="*", help="per defecte, tots")
        p.add_argument("--llavor", default="20261201")
        if nom in ("genera", "verifica"):
            p.add_argument("--model", default="qwen3.6:35b-a3b")
            p.add_argument("--ollama-url", default="http://127.0.0.1:11434")
        if nom == "genera":
            p.add_argument("--brutes", type=int, default=200, help="frases brutes per grup (es repartixen per pes)")
            p.add_argument("--k", type=int, default=10, help="frases per crida")
            p.add_argument("--temperatura", type=float, default=0.9)
        if nom == "verifica":
            p.add_argument("--sense-pensa", action="store_true",
                           help="no repetir amb raonament les que no coincidixen")
        if nom == "filtra":
            p.add_argument("--benchmarks", type=Path, nargs="*", default=BENCHMARKS)
            p.add_argument("--jaccard", type=float, default=0.7)
    args = ap.parse_args(argv)
    {"genera": cmd_genera, "filtra": cmd_filtra, "verifica": cmd_verifica, "valencia": cmd_valencia}[args.ordre](args)
    return 0


if __name__ == "__main__":
    sys.exit(main())
