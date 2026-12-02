# Apertium como etiquetador morfológico: resultados (01/12/2026)

Rama `apertium-etiquetador`, sobre `main` (`ffcfd27`, KenLM de la revisión `1aee462`). Apertium (`apertium-cat`,
commit `e2df914`) sustituye a spaCy (`ca_core_news_md`) en el etiquetado del motor:
análisis (`lt-proc`) y desambiguación (`cg-proc` + `apertium-tagger`), que dan POS,
morfología y lema a `pos_tagger.etiqueta`, `es_participi` y `es_pronom_personal`. El
género de una palabra suelta (`genere_de`) sale solo del análisis, sin desambiguar.
spaCy se mantiene para el parser de dependencias (`concordanca_genere_sn.py`,
`pos_tagger.dependencia`) y para los lemas del KenLM de lemas y del clasificador de
sentido (entrenados con lemas de spaCy). `AVLIZADOR_ETIQUETADOR=spacy` vuelve al
etiquetador anterior; sin Apertium instalado, también (con un aviso).

La capa que decide los homógrafos con la etiqueta antes del modelo se llama ahora
`punts.decisio_etiqueta` (antes `decisio_spacy`); los campos `Criteri.etiqueta_*`
(antes `spacy_*`) y `decidit = "etiqueta"` (antes `"spacy"`), igual.

`apertium-tagger` se lanza para cada frase: abierto en modo `-z`, su HMM guardaba
estado entre frases y la misma frase se etiquetaba distinto según lo analizado antes
("Aquesta deu": NUM o NOUN).

Misma configuración para los dos etiquetadores: `avlizador avalua --motor` con los 9
benchmarks por defecto más los dos de género (`benchmark_genero*.json`). Ninguna
frase dio error. "Mejoran / empeoran": frases que pasan de fallo a acierto exacto o
al revés.
### Motor + KenLM + sentido

| Benchmark | Exactas spaCy | Exactas Apertium | Δ | Mejoran / empeoran | BLEU spaCy → Apertium | chrF++ spaCy → Apertium | TER spaCy → Apertium ↓ |
|---|---|---|---|---|---|---|---|
| Manual BOE+AVL (458) | 232 (50,7 %) | 230 (50,2 %) | -2 | 0 / 2 | 90,98 → 90,91 | 95,92 → 95,88 | 5,59 → 5,61 |
| Manual BOE (246) | 35 (14,2 %) | 35 (14,2 %) | +0 | 0 / 0 | 83,98 → 83,96 | 92,82 → 92,80 | 9,22 → 9,24 |
| Manual AVL (212) | 197 (92,9 %) | 195 (92,0 %) | -2 | 0 / 2 | 99,10 → 98,98 | 99,53 → 99,46 | 0,41 → 0,45 |
| 151 curado (154) | 145 (94,2 %) | 146 (94,8 %) | +1 | 1 / 0 | 99,38 → 99,46 | 99,67 → 99,70 | 0,27 → 0,25 |
| 151 + homógrafos (235) | 223 (94,9 %) | 224 (95,3 %) | +1 | 1 / 0 | 98,95 → 99,01 | 99,51 → 99,53 | 0,30 → 0,28 |
| Homógrafos v2 (128) | 116 (90,6 %) | 114 (89,1 %) | -2 | 0 / 2 | 95,90 → 95,38 | 98,08 → 97,83 | 1,43 → 1,63 |
| BOE estricto (2.000) | 1894 (94,7 %) | 1895 (94,8 %) | +1 | 8 / 7 | 99,08 → 99,12 | 99,60 → 99,61 | 0,29 → 0,29 |
| BOE amplio (2.000) | 1217 (60,9 %) | 1219 (61,0 %) | +2 | 2 / 0 | 88,44 → 88,44 | 94,84 → 94,84 | 3,63 → 3,62 |
| gplsi (1.958) | 1551 (79,2 %) | 1553 (79,3 %) | +2 | 3 / 1 | 93,60 → 93,61 | 96,87 → 96,87 | 2,77 → 2,76 |
| Género (119) | 108 (90,8 %) | 108 (90,8 %) | +0 | 0 / 0 | 96,67 → 96,67 | 97,86 → 97,86 | 2,65 → 2,65 |
| Género complejo (113) | 62 (54,9 %) | 62 (54,9 %) | +0 | 0 / 0 | 84,43 → 84,43 | 93,71 → 93,71 | 6,90 → 6,90 |

### Motor solo

| Benchmark | Exactas spaCy | Exactas Apertium | Δ | Mejoran / empeoran | BLEU spaCy → Apertium | chrF++ spaCy → Apertium | TER spaCy → Apertium ↓ |
|---|---|---|---|---|---|---|---|
| Manual BOE+AVL (458) | 218 (47,6 %) | 216 (47,2 %) | -2 | 0 / 2 | 90,47 → 90,40 | 95,64 → 95,60 | 5,91 → 5,93 |
| Manual BOE (246) | 35 (14,2 %) | 35 (14,2 %) | +0 | 0 / 0 | 83,69 → 83,66 | 92,64 → 92,63 | 9,49 → 9,50 |
| Manual AVL (212) | 183 (86,3 %) | 181 (85,4 %) | -2 | 0 / 2 | 98,34 → 98,22 | 99,11 → 99,05 | 0,82 → 0,86 |
| 151 curado (154) | 142 (92,2 %) | 143 (92,9 %) | +1 | 1 / 0 | 99,15 → 99,24 | 99,60 → 99,63 | 0,41 → 0,39 |
| 151 + homógrafos (235) | 172 (73,2 %) | 173 (73,6 %) | +1 | 1 / 0 | 91,48 → 91,53 | 95,43 → 95,45 | 1,64 → 1,62 |
| Homógrafos v2 (128) | 67 (52,3 %) | 69 (53,9 %) | +2 | 4 / 2 | 82,65 → 83,28 | 92,04 → 92,47 | 6,53 → 6,22 |
| BOE estricto (2.000) | 1800 (90,0 %) | 1801 (90,0 %) | +1 | 8 / 7 | 98,04 → 98,08 | 99,22 → 99,23 | 0,76 → 0,75 |
| BOE amplio (2.000) | 1201 (60,1 %) | 1203 (60,2 %) | +2 | 2 / 0 | 88,14 → 88,15 | 94,74 → 94,74 | 3,80 → 3,79 |
| gplsi (1.958) | 1534 (78,3 %) | 1536 (78,4 %) | +2 | 3 / 1 | 93,29 → 93,30 | 96,78 → 96,77 | 2,89 → 2,88 |
| Género (119) | 105 (88,2 %) | 105 (88,2 %) | +0 | 0 / 0 | 95,93 → 95,93 | 97,42 → 97,42 | 3,24 → 3,24 |
| Género complejo (113) | 61 (54,0 %) | 61 (54,0 %) | +0 | 0 / 0 | 83,69 → 83,69 | 92,97 → 92,97 | 7,43 → 7,43 |

Total sin solapamientos (manual = manual_boe + manual_avl; homografs incluye 151):
6.786 frases. Motor + KenLM: 5.201 → 5.203 (+2). Motor solo: 4.963 → 4.969 (+6).

## Coste

1.000 frases del BOE estricto, una a una, después de cargar los modelos:

| | spaCy | Apertium |
|---|---|---|
| Etiquetado por frase (media / mediana) | 4,6 / 3,9 ms | 12,9 / 12,8 ms |
| Traducción completa por frase (motor + KenLM) | 3,6 / 2,9 ms | 14,8 / 13,3 ms |
| Evaluación completa (14.000 traducciones) | 80 s | 271 s |
| Memoria del proceso | ~1.010 MB | ~1.010 MB |

Unos 8 ms por frase son de arrancar `apertium-tagger` (vore arriba); el resto,
`lt-proc` + `cg-proc` y la lectura en Python.

## Qué cambia con KenLM (14 frases mejoran, 12 empeoran)

**Mejora:**
- Verbos en mayúscula al inicio de frase o apartado, que spaCy tomaba por nombre
  propio: *Resulti → Resulte*, *Declari → Declare*, *Millori → Millore*,
  *Posseeixi → Posseïsca*, *Desenvolupar → Desenrotllar*, *DISPOSO → DISPOSE* (×2).
- Participios: *ofertes → oferides* (RC107 y un BOE).
- Accidentales (5): *per* + infinitivo sin *a*, porque Apertium toma el infinitivo
  por un nombre y la referencia no lleva *a*.

**Empeora** (errores del desambiguador de `apertium-cat`):
- Infinitivo tras *per* tomado como nombre: no se pone *per a* (5, entre ellos
  *per esmorzar*, HG2-002).
- *recull* como nombre (×2), *Hagi* tras letra de apartado como nombre propio (×2),
  *reeixides* como nombre (HG2-155: la capa de etiquetas decide sin KenLM), *estat*
  como participio de *ser* (*sigut*).
- *espais closos*: Apertium ve el participio (correcto) y el léxico no traduce un
  nombre que hace de participio; con spaCy se traducía a *tancats* de rebote.
