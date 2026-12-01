# Apertium como etiquetador morfológico: resultados (01/12/2026)

Rama `apertium-etiquetador`. Apertium (`apertium-cat`, commit `e2df914`) sustituye a
spaCy (`ca_core_news_md`) en el etiquetado del motor: análisis (`lt-proc`) y
desambiguación (`cg-proc` + `apertium-tagger`), que dan POS, morfología y lema a
`pos_tagger.etiqueta`, `es_participi` y `es_pronom_personal`. El género de una
palabra suelta (`genere_de`) sale solo del análisis, sin desambiguar. spaCy se
mantiene para el parser de dependencias (`concordanca_genere_sn.py`) y para los
lemas del KenLM de lemas y del clasificador de sentido (entrenados con lemas de
spaCy). `AVLIZADOR_ETIQUETADOR=spacy` vuelve al etiquetador anterior.

Corrección del 01/12/2026: con `apertium-tagger` abierto en modo `-z`, el HMM
guardaba estado entre frases y la misma frase se etiquetaba distinto según lo
analizado antes ("Aquesta deu": NUM o NOUN). Ahora el tagger se lanza por frase;
los resultados ya no dependen del orden (homógrafos v2 da lo mismo solo que
dentro de la ejecución completa). Los números del 30/11 no valen.

Misma configuración para los dos etiquetadores: `avlizador avalua --motor` con
los 9 benchmarks por defecto más los dos de género
(`dades/benchmark_manual/benchmark_genero*.json`). Ninguna frase dio error.
"Mejoran / empeoran": frases que pasan de fallo a acierto exacto o al revés.

### Motor + KenLM + sentido

| Benchmark | Exactas spaCy | Exactas Apertium | Δ | Mejoran / empeoran | BLEU spaCy → Apertium | chrF++ spaCy → Apertium | TER spaCy → Apertium ↓ |
|---|---|---|---|---|---|---|---|
| Manual BOE+AVL (458) | 232 (50,7 %) | 229 (50,0 %) | -3 | 0 / 3 | 91,00 → 90,88 | 95,93 → 95,87 | 5,58 → 5,62 |
| Manual BOE (246) | 35 (14,2 %) | 35 (14,2 %) | +0 | 0 / 0 | 84,01 → 83,96 | 92,82 → 92,80 | 9,21 → 9,24 |
| Manual AVL (212) | 197 (92,9 %) | 194 (91,5 %) | -3 | 0 / 3 | 99,10 → 98,93 | 99,53 → 99,44 | 0,41 → 0,47 |
| 151 curado (154) | 144 (93,5 %) | 145 (94,2 %) | +1 | 1 / 0 | 99,28 → 99,37 | 99,60 → 99,63 | 0,30 → 0,27 |
| 151 + homógrafos (253) | 227 (89,7 %) | 228 (90,1 %) | +1 | 1 / 0 | 97,05 → 97,10 | 98,45 → 98,47 | 0,58 → 0,56 |
| Homógrafos v2 (160) | 112 (70,0 %) | 110 (68,8 %) | -2 | 0 / 2 | 88,28 → 87,87 | 93,84 → 93,64 | 4,24 → 4,41 |
| BOE estricto (2.000) | 1894 (94,7 %) | 1895 (94,8 %) | +1 | 8 / 7 | 99,08 → 99,12 | 99,60 → 99,61 | 0,29 → 0,29 |
| BOE amplio (2.000) | 1217 (60,9 %) | 1219 (61,0 %) | +2 | 2 / 0 | 88,43 → 88,43 | 94,83 → 94,84 | 3,63 → 3,62 |
| gplsi (1.958) | 1550 (79,2 %) | 1553 (79,3 %) | +3 | 4 / 1 | 93,59 → 93,62 | 96,88 → 96,88 | 2,77 → 2,76 |
| Género (119) | 109 (91,6 %) | 109 (91,6 %) | +0 | 0 / 0 | 96,95 → 96,95 | 97,99 → 97,99 | 2,45 → 2,45 |
| Género complejo (113) | 62 (54,9 %) | 62 (54,9 %) | +0 | 0 / 0 | 84,43 → 84,43 | 93,71 → 93,71 | 6,90 → 6,90 |

### Motor solo

| Benchmark | Exactas spaCy | Exactas Apertium | Δ | Mejoran / empeoran | BLEU spaCy → Apertium | chrF++ spaCy → Apertium | TER spaCy → Apertium ↓ |
|---|---|---|---|---|---|---|---|
| Manual BOE+AVL (458) | 218 (47,6 %) | 215 (46,9 %) | -3 | 0 / 3 | 90,49 → 90,37 | 95,64 → 95,59 | 5,90 → 5,94 |
| Manual BOE (246) | 35 (14,2 %) | 35 (14,2 %) | +0 | 0 / 0 | 83,71 → 83,66 | 92,65 → 92,63 | 9,48 → 9,50 |
| Manual AVL (212) | 183 (86,3 %) | 180 (84,9 %) | -3 | 0 / 3 | 98,34 → 98,16 | 99,11 → 99,03 | 0,82 → 0,88 |
| 151 curado (154) | 142 (92,2 %) | 143 (92,9 %) | +1 | 1 / 0 | 99,15 → 99,24 | 99,60 → 99,63 | 0,41 → 0,39 |
| 151 + homógrafos (253) | 181 (71,5 %) | 182 (71,9 %) | +1 | 1 / 0 | 90,82 → 90,87 | 94,94 → 94,96 | 1,77 → 1,75 |
| Homógrafos v2 (160) | 81 (50,6 %) | 83 (51,9 %) | +2 | 4 / 2 | 81,51 → 82,01 | 90,91 → 91,26 | 6,82 → 6,57 |
| BOE estricto (2.000) | 1800 (90,0 %) | 1801 (90,0 %) | +1 | 8 / 7 | 98,04 → 98,08 | 99,22 → 99,23 | 0,76 → 0,75 |
| BOE amplio (2.000) | 1201 (60,1 %) | 1203 (60,2 %) | +2 | 2 / 0 | 88,13 → 88,14 | 94,73 → 94,73 | 3,81 → 3,80 |
| gplsi (1.958) | 1533 (78,3 %) | 1536 (78,4 %) | +3 | 4 / 1 | 93,27 → 93,30 | 96,77 → 96,77 | 2,89 → 2,88 |
| Género (119) | 105 (88,2 %) | 105 (88,2 %) | +0 | 0 / 0 | 95,93 → 95,93 | 97,42 → 97,42 | 3,24 → 3,24 |
| Género complejo (113) | 61 (54,0 %) | 61 (54,0 %) | +0 | 0 / 0 | 83,69 → 83,69 | 92,97 → 92,97 | 7,43 → 7,43 |

Total sin solapamientos (manual = manual_boe + manual_avl; homografs incluye
151): 7.061 frases. Motor + KenLM: 5.403 → 5.405 (+2). Motor solo: 5.180 →
5.186 (+6).

## Qué cambia (19 frases mejoran, 13 empeoran)

**Mejora:**
- Verbos en mayúscula al inicio de frase o apartado, que spaCy tomaba por nombre
  propio: *Resulti → Resulte*, *Declari → Declare*, *Millori → Millore*,
  *Posseeixi → Posseïsca*, *Desenvolupar → Desenrotllar*, *DISPOSO → DISPOSE* (×2).
- Verbos que spaCy tomaba por nombre: *repercuteix → repercutix*, *Places-km
  ofertes → oferides*.
- Participios: *les informacions ofertes → oferides* (RC107).
- Homógrafos (solo motor solo; con KenLM ya salían bien): *d'una deu natural →
  brollador*, *reeixides* (HG2-154/158/160).
- Accidentales (5): *per ser* / *per circular* sin *a*, porque Apertium toma el
  infinitivo por un nombre y la referencia no lleva *a*. Dos son errores
  conocidos de la regla C2 (*es caracteritzen per ser*, causal *Per ser un
  ascendent*).

**Empeora** (errores del desambiguador de `apertium-cat`):
- Infinitivo tras *per* tomado como nombre: no se pone *per a* (5: *per ser* ×3,
  *per regular*, *per esmorzar*).
- *recull* como nombre (×2), *Hagi* tras letra de apartado como nombre propio
  (×2), *reeixides* como nombre (HG2-155), *estat* como participio de *ser*
  (*al seu estat → sigut*).
- Lema: *pareix* → *parir* (sale *parix*).
- *espais closos*: Apertium ve el participio (correcto) y el léxico no traduce un
  nombre que hace de participio; con spaCy se traducía a *tancats* de rebote.
