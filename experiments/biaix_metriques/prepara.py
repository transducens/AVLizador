"""prepara.py -- Prepara la mostra de l'experiment del biaix de les mètriques.

Llig el corpus AINA ca-en amb la traducció d'OPUS-MT
(`dades/aina_opus/aina_ca_en_train_opus.parquet`, columnes `en`, `ca`,
`ca_OPUS`), aplica els filtres de la hoja de ruta
(`documentacio/hoja_de_ruta_biaix_metriques.md`, secció 3), passa la
referència i la traducció per AVLizador i en tria una mostra a l'atzar.

Filtres, en este ordre (cada frase es compta en el primer que no passa):

1. `neteja`: caràcters trencats (U+FFFD), `ca` = `ca_OPUS`, anglés repetit
   (es queda la primera) o menys de 5 paraules en `ca` o `ca_OPUS`.
2. `ambigua`: `ca` o `ca_OPUS` té una paraula que AVLizador decidix amb el
   model de llengua (`punts.carrega_punts()`) o d'una entrada del lèxic amb
   `homonimia_lexica`, `colision_homonima` o `cambio_genero`.
3. `no_catala_pur`: GD de `ca` o `ca_OPUS` > 0 (algun marcador valencià).
4. `sense_canvi`: AVLizador no canvia res en `ca` o en `ca_OPUS`.
5. `valencia_no_pur`: GD de `va_ref` o `va_OPUS` < 1 (queda algun marcador
   català).

Mostra (27/11/2026, decisió de l'usuari): meitat i meitat, N/2 frases amb
exactament 1 canvi en la referència i 1 en OPUS (estrat `un`) i N/2 amb 2 o
més en les dues (estrat `varis`); vore `estrat()`.
`--nomes-mostra` la torna a traure de `valides.jsonl`.

Segona tanda (30/11/2026): 1.000 frases més, distintes de les ja triades,
amb el mateix disseny (500 `un` + 500 `varis`) i una altra llavor:
    python experiments/biaix_metriques/prepara.py --nomes-mostra --llavor 20261130 \
        --exclou dades/biaix_metriques/mostra_1000.jsonl dades/biaix_metriques/mostra_1000_atzar_v1.jsonl \
        --nom mostra_1000_b

Com que les frases amb paraules ambigües es lleven abans, el model de
llengua no intervé i es tradueix amb el motor sol
(`translate_cat_val_motor`); es comprova a banda en caimán que el sistema
complet dona el mateix.

Eixida (`dades/biaix_metriques/`, fora de git):
- `valides.jsonl`: totes les frases que passen els filtres.
- `mostra_<N>.jsonl`: la mostra a l'atzar.
- `embut.json`: quantes frases queden en cada pas i quines paraules
  ambigües han llevat més frases.

Ús (des de l'arrel del repositori):
    python experiments/biaix_metriques/prepara.py            # tot el corpus
    python experiments/biaix_metriques/prepara.py --limit 3000
"""
from __future__ import annotations

import argparse
import collections
import difflib
import json
import random
import re
import sys
import time
import warnings
from datetime import datetime
from multiprocessing import Pool
from pathlib import Path

ARREL = Path(__file__).resolve().parents[2]
PARQUET = ARREL / "dades" / "aina_opus" / "aina_ca_en_train_opus.parquet"
EIXIDA = ARREL / "dades" / "biaix_metriques"
LLAVOR = 20261127
MIN_PARAULES = 5
PROBLEMES_EXCLOSOS = ("homonimia_lexica", "colision_homonima", "cambio_genero")

_PARAULA = re.compile(r"[\w·]+", re.UNICODE)
_TOKEN = re.compile(r"[\w·]+|[^\w\s]", re.UNICODE)


def paraules(text: str) -> list[str]:
    """Paraules en minúscules, sense apòstrofs ni guions.

    >>> paraules("L'anou és col·legi, fer-ho.")
    ['l', 'anou', 'és', 'col·legi', 'fer', 'ho']
    """
    return [w.lower() for w in _PARAULA.findall(text)]


def canvis(abans: str, despres: str) -> list[list[str]]:
    """Trossos que canvien d'un text a l'altre, per paraules.

    >>> canvis("Aquesta és la raó i sigui alt.", "Esta és la raó i siga alt.")
    [['Aquesta', 'Esta'], ['sigui', 'siga']]
    """
    a, b = _TOKEN.findall(abans), _TOKEN.findall(despres)
    eix = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(a=a, b=b, autojunk=False).get_opcodes():
        if op != "equal":
            eix.append([" ".join(a[i1:i2]), " ".join(b[j1:j2])])
    return eix


def formes_excloses() -> dict[str, str]:
    """`{forma catalana: motiu}` de les paraules que lleven una frase."""
    from avlizador.traductor_cat_val.model_llengua.punts import carrega_punts
    from avlizador.traductor_cat_val.rules import te_problema

    lexic = json.loads((ARREL / "src" / "avlizador" / "traductor_cat_val" / "data" / "lexic_general.json")
                       .read_text(encoding="utf-8"))
    formes = {f: "model_llengua" for f in carrega_punts()}
    for e in lexic:
        for problema in PROBLEMES_EXCLOSOS:
            if te_problema(e, problema):
                for f in (e.get("forma_problematica"), e.get("catalan")):
                    f = (f or "").strip().lower()
                    if f and " " not in f:
                        formes.setdefault(f, problema)
    return formes


_FORMES: dict[str, str] | None = None


def _inicia():
    global _FORMES
    warnings.filterwarnings("ignore")
    _FORMES = formes_excloses()


def processa(fila: dict) -> dict:
    """Passa una frase pels filtres 2-5 (la neteja es fa abans, en el procés
    principal). Torna la fila amb `motiu` (None si passa)."""
    from avlizador.grau_dialectal.gd import calcula_gd
    from avlizador.traductor_cat_val import translate_cat_val_motor

    ambigues = sorted({w for w in paraules(fila["ca"]) + paraules(fila["ca_OPUS"]) if w in _FORMES})
    if ambigues:
        return {**fila, "motiu": "ambigua", "ambigues": ambigues}
    gd_ca, gd_opus = (calcula_gd(fila[c], dialecte="cat")["gd"] for c in ("ca", "ca_OPUS"))
    if gd_ca > 0 or gd_opus > 0:
        return {**fila, "motiu": "no_catala_pur"}
    va_ref, va_opus = translate_cat_val_motor(fila["ca"]), translate_cat_val_motor(fila["ca_OPUS"])
    if va_ref == fila["ca"] or va_opus == fila["ca_OPUS"]:
        return {**fila, "motiu": "sense_canvi"}
    gd_va_ref, gd_va_opus = (calcula_gd(t, dialecte="val")["gd"] for t in (va_ref, va_opus))
    if gd_va_ref < 1 or gd_va_opus < 1:
        return {**fila, "motiu": "valencia_no_pur", "va_ref": va_ref, "va_OPUS": va_opus}
    c_ref, c_opus = canvis(fila["ca"], va_ref), canvis(fila["ca_OPUS"], va_opus)
    return {**fila, "motiu": None, "va_ref": va_ref, "va_OPUS": va_opus,
            "canvis_ref": c_ref, "canvis_OPUS": c_opus,
            "n_canvis_ref": len(c_ref), "n_canvis_OPUS": len(c_opus)}


def estrat(f: dict) -> str | None:
    """`un` = exactament 1 canvi en la referència i 1 en OPUS; `varis` = 2 o
    més en les dues; la resta (p. ex. 1 i 3) no entra en la mostra (decisió
    de l'usuari, 27/11/2026: meitat i meitat).

    >>> estrat({"n_canvis_ref": 1, "n_canvis_OPUS": 1}), estrat({"n_canvis_ref": 2, "n_canvis_OPUS": 3})
    ('un', 'varis')
    >>> estrat({"n_canvis_ref": 1, "n_canvis_OPUS": 2}) is None
    True
    """
    r, o = f["n_canvis_ref"], f["n_canvis_OPUS"]
    if r == 1 and o == 1:
        return "un"
    if r >= 2 and o >= 2:
        return "varis"
    return None


def tria_mostra(valides: list[dict], n: int, llavor: int = LLAVOR) -> list[dict]:
    """n/2 frases a l'atzar de cada estrat (llavor fixa), ordenades per id."""
    atzar = random.Random(llavor)
    mostra = []
    for nom in ("un", "varis"):
        grup = [f for f in valides if estrat(f) == nom]
        atzar.shuffle(grup)
        mostra += [{**f, "estrat": nom} for f in grup[: n // 2]]
    return sorted(mostra, key=lambda f: f["id"])


def nomes_mostra(n: int, llavor: int = LLAVOR, exclou: list[Path] = (), nom: str | None = None) -> int:
    """Torna a traure la mostra de `valides.jsonl` sense processar el corpus.

    `exclou`: mostres anteriors; les seues frases (per id i per text anglés)
    no poden tornar a eixir (segona tanda, 30/11/2026)."""
    valides = [json.loads(l) for l in (EIXIDA / "valides.jsonl").read_text(encoding="utf-8").splitlines() if l]
    ids, ens = set(), set()
    for fitxer in exclou:
        for l in Path(fitxer).read_text(encoding="utf-8").splitlines():
            if l.strip():
                d = json.loads(l)
                ids.add(d["id"])
                ens.add(d["en"])
    disponibles = [f for f in valides if f["id"] not in ids and f["en"] not in ens]
    mostra = tria_mostra(disponibles, n, llavor)
    nom = nom or f"mostra_{n}"
    with (EIXIDA / f"{nom}.jsonl").open("w", encoding="utf-8") as fo:
        for d in mostra:
            fo.write(json.dumps(d, ensure_ascii=False) + "\n")
    info = {"data": datetime.now().isoformat(timespec="seconds"), "llavor": llavor, "valides": len(valides),
            "exclou": [Path(f).name for f in exclou], "frases_excloses": len(valides) - len(disponibles),
            "per_estrat_en_valides": dict(collections.Counter(estrat(f) for f in disponibles)),
            "per_estrat_en_mostra": dict(collections.Counter(f["estrat"] for f in mostra))}
    (EIXIDA / f"{nom}_info.json").write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(info, ensure_ascii=False))
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--limit", type=int, help="Només les N primeres files (proves).")
    ap.add_argument("--mostra", type=int, default=1000)
    ap.add_argument("--processos", type=int, default=6)
    ap.add_argument("--nomes-mostra", action="store_true",
                    help="Només torna a traure la mostra de valides.jsonl (no processa el corpus).")
    ap.add_argument("--llavor", type=int, default=LLAVOR, help="Llavor de la mostra (amb --nomes-mostra).")
    ap.add_argument("--exclou", type=Path, nargs="*", default=[],
                    help="Mostres anteriors: les seues frases no entren (amb --nomes-mostra).")
    ap.add_argument("--nom", help="Nom de la mostra sense .jsonl (amb --nomes-mostra; per defecte mostra_<N>).")
    args = ap.parse_args(argv)
    if args.nomes_mostra:
        return nomes_mostra(args.mostra, args.llavor, args.exclou, args.nom)

    import pandas as pd

    t0 = time.time()
    df = pd.read_parquet(PARQUET)
    if args.limit:
        df = df.head(args.limit)
    embut = collections.Counter(total=len(df))
    vistos, files = set(), []
    for idx, r in df.iterrows():
        en, ca, opus = str(r["en"]).strip(), str(r["ca"]).strip(), str(r["ca_OPUS"]).strip()
        if ("�" in en + ca + opus or ca == opus or en in vistos
                or len(ca.split()) < MIN_PARAULES or len(opus.split()) < MIN_PARAULES):
            embut["neteja"] += 1
        else:
            files.append({"id": f"AINA-{idx:06d}", "en": en, "ca": ca, "ca_OPUS": opus})
        vistos.add(en)
    print(f"{len(df)} files, {len(files)} després de la neteja ({time.time() - t0:.0f} s)", flush=True)

    resultats = []
    with Pool(args.processos, initializer=_inicia) as pool:
        for i, res in enumerate(pool.imap(processa, files, chunksize=50), 1):
            resultats.append(res)
            if i % 5000 == 0:
                print(f"  {i}/{len(files)} ({time.time() - t0:.0f} s)", flush=True)

    per_forma = collections.Counter()
    valides = []
    for res in resultats:
        if res["motiu"]:
            embut[res["motiu"]] += 1
            per_forma.update(res.get("ambigues", []))
        else:
            valides.append({k: v for k, v in res.items() if k != "motiu"})
    embut["valides"] = len(valides)

    EIXIDA.mkdir(parents=True, exist_ok=True)
    mostra = tria_mostra(valides, args.mostra)
    sufix = f"_limit{args.limit}" if args.limit else ""
    for nom, dades in ((f"valides{sufix}.jsonl", valides), (f"mostra_{args.mostra}{sufix}.jsonl", mostra)):
        with (EIXIDA / nom).open("w", encoding="utf-8") as f:
            for d in dades:
                f.write(json.dumps(d, ensure_ascii=False) + "\n")
    info = {
        "data": datetime.now().isoformat(timespec="seconds"), "corpus": str(PARQUET.relative_to(ARREL)),
        "limit": args.limit, "llavor": LLAVOR, "mostra": len(mostra),
        "embut": {k: embut[k] for k in ("total", "neteja", "ambigua", "no_catala_pur", "sense_canvi",
                                        "valencia_no_pur", "valides")},
        "formes_excloses": len(formes_excloses()),
        "formes_que_mes_lleven": per_forma.most_common(40),
        "canvis_mostra": {
            "ref": dict(sorted(collections.Counter(min(f["n_canvis_ref"], 6) for f in mostra).items())),
            "OPUS": dict(sorted(collections.Counter(min(f["n_canvis_OPUS"], 6) for f in mostra).items())),
        },
        "segons": round(time.time() - t0),
    }
    (EIXIDA / f"embut{sufix}.json").write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(info["embut"], ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
