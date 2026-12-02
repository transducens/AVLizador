# Apertium (`apertium-cat`)

Dades d'Apertium que usa l'etiquetador del traductor
(`src/avlizador/traductor_cat_val/rules/apertium.py`). En el repositori
des del 02/12/2026; abans es clonaven i compilaven a banda.

## Què hi ha

`apertium-cat/` és una còpia de
[`apertium/apertium-cat`](https://github.com/apertium/apertium-cat) en el
commit `e2df914ce5d40df83887ea2e29e963ff6f8ef894` (05/02/2024), sense
cap canvi: les fonts (diccionari `apertium-cat.cat.metadix`, gramàtica de
restriccions `apertium-cat.cat.rlx`, model del desambiguador `cat.prob`,
corpus d'entrenament...), més dos fitxers compilats que el traductor
necessita i que les fonts no porten:

| Fitxer | Què és | Compilat amb |
|---|---|---|
| `cat.automorf.bin` | analitzador morfològic (`lt-proc`) | lttoolbox 3.8.3 |
| `cat.rlx.bin` | gramàtica de restriccions (`cg-proc`) | cg3 1.7.0 |
| `cat.prob` | desambiguador estadístic (`apertium-tagger`) | ve de les fonts |

El `.gitignore` d'`apertium-cat` ignora els fitxers de compilació; els dos
`.bin` d'abans es van afegir amb `git add -f`.

**Llicència:** GPL 2.0 (`apertium-cat/COPYING`; autors en
`apertium-cat/AUTHORS`).

**En el paquet:** el traductor no llig d'ací, sinó de la còpia dels tres
fitxers de la taula que hi ha dins del paquet de Python
(`src/avlizador/traductor_cat_val/data/apertium/`), perquè funcione també
amb una instal·lació no editable. La còpia la fa `scripts/sync_data.py`,
com la del lèxic (`--check` diu si està al dia). `AVLIZADOR_APERTIUM_DIR`
dona una altra carpeta.

## Eines

Les eines d'Apertium no són ací (són programes en C++): `lt-proc`
(lttoolbox), `cg-proc` (cg3) i `apertium-tagger` (apertium). Vegeu el
README del repositori, secció "Etiquetador". Si les eines instal·lades no
llegixen els fitxers compilats (una altra versió), el traductor ho detecta
en arrancar i etiqueta amb spaCy, amb un avís.

## Recompilar o actualitzar

Per a recompilar (per exemple, amb unes altres versions de les eines), cal
`apertium-all-dev` i `cg3`:

```bash
cd apertium/apertium-cat
./autogen.sh && make
```

Això regenera, entre altres, `cat.automorf.bin` i `cat.rlx.bin` (la resta
de fitxers de compilació els ignora el `.gitignore`). Després, des de
l'arrel del repositori, `python scripts/sync_data.py` els copia al paquet.

Per a passar a un altre commit d'`apertium-cat`: substituir el contingut
d'`apertium-cat/` per les fonts d'eixe commit (sense `.git`), recompilar,
afegir els dos `.bin` amb `git add -f`, `python scripts/sync_data.py`,
actualitzar el commit d'este README i tornar a passar els benchmarks
(`documentacio/resultats_apertium_etiquetador.md`).
