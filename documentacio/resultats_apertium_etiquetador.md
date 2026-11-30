# Apertium como etiquetador morfológico: resultados (30/11/2026)

Rama `apertium-etiquetador`. Apertium (`apertium-cat`, commit `e2df914`:
`lt-proc | cg-proc | apertium-tagger`) sustituye a spaCy (`ca_core_news_md`)
en el etiquetado del motor: POS, morfología y lema (`pos_tagger.etiqueta`,
`es_participi`, `es_pronom_personal`) y el género de una palabra suelta
(`genere_de`). spaCy se mantiene para el parser de dependencias
(`concordanca_genere_sn.py`) y para los lemas del KenLM de lemas y del
clasificador de sentido, que se entrenaron con lemas de spaCy.
`AVLIZADOR_ETIQUETADOR=spacy` vuelve al etiquetador anterior.

Misma configuración en las dos ejecuciones: `avlizador avalua --motor`
con los 9 benchmarks por defecto más los dos de género
(`dades/benchmark_manual/benchmark_genero*.json`). Ninguna frase dio error.
"Mejoran"/"empeoran": frases que pasan de fallo a acierto exacto o al revés.

| Benchmark | Sistema | Exactas spaCy | Exactas Apertium | Δ | BLEU Δ | chrF++ Δ | TER Δ | Mejoran | Empeoran |
|---|---|---|---|---|---|---|---|---|---|
| manual | KenLM | 232/458 (50,70 %) | 229/458 (50,00 %) | -3 | -0.12 | -0.06 | +0.04 | 0 | 3 |
| manual | Motor | 218/458 (47,60 %) | 215/458 (46,90 %) | -3 | -0.12 | -0.05 | +0.04 | 0 | 3 |
| manual_boe | KenLM | 35/246 (14,20 %) | 35/246 (14,20 %) | +0 | -0.05 | -0.02 | +0.03 | 0 | 0 |
| manual_boe | Motor | 35/246 (14,20 %) | 35/246 (14,20 %) | +0 | -0.05 | -0.02 | +0.02 | 0 | 0 |
| manual_avl | KenLM | 197/212 (92,90 %) | 194/212 (91,50 %) | -3 | -0.17 | -0.09 | +0.06 | 0 | 3 |
| manual_avl | Motor | 183/212 (86,30 %) | 180/212 (84,90 %) | -3 | -0.18 | -0.08 | +0.06 | 0 | 3 |
| 151 | KenLM | 144/154 (93,50 %) | 145/154 (94,20 %) | +1 | +0.09 | +0.03 | -0.03 | 1 | 0 |
| 151 | Motor | 142/154 (92,20 %) | 143/154 (92,90 %) | +1 | +0.09 | +0.03 | -0.02 | 1 | 0 |
| homografs | KenLM | 227/253 (89,70 %) | 228/253 (90,10 %) | +1 | +0.05 | +0.02 | -0.02 | 1 | 0 |
| homografs | Motor | 181/253 (71,50 %) | 182/253 (71,90 %) | +1 | +0.05 | +0.02 | -0.02 | 1 | 0 |
| homografs_v2 | KenLM | 112/160 (70,00 %) | 109/160 (68,10 %) | -3 | -0.53 | -0.34 | +0.33 | 0 | 3 |
| homografs_v2 | Motor | 81/160 (50,60 %) | 82/160 (51,20 %) | +1 | +0.38 | +0.21 | -0.09 | 4 | 3 |
| boe_estricte | KenLM | 1894/2000 (94,70 %) | 1895/2000 (94,80 %) | +1 | +0.04 | +0.01 | +0.00 | 8 | 7 |
| boe_estricte | Motor | 1800/2000 (90,00 %) | 1801/2000 (90,00 %) | +1 | +0.04 | +0.01 | -0.01 | 8 | 7 |
| boe_ampli | KenLM | 1217/2000 (60,90 %) | 1219/2000 (61,00 %) | +2 | +0.00 | +0.01 | -0.01 | 2 | 0 |
| boe_ampli | Motor | 1201/2000 (60,10 %) | 1203/2000 (60,20 %) | +2 | +0.01 | +0.00 | -0.01 | 2 | 0 |
| gplsi | KenLM | 1550/1958 (79,20 %) | 1553/1958 (79,30 %) | +3 | +0.03 | +0.00 | -0.01 | 4 | 1 |
| gplsi | Motor | 1533/1958 (78,30 %) | 1536/1958 (78,40 %) | +3 | +0.03 | +0.00 | -0.01 | 4 | 1 |
| benchmark_genero | KenLM | 109/119 (91,60 %) | 108/119 (90,80 %) | -1 | -0.15 | -0.15 | +0.20 | 0 | 1 |
| benchmark_genero | Motor | 105/119 (88,20 %) | 104/119 (87,40 %) | -1 | -0.15 | -0.15 | +0.19 | 0 | 1 |
| benchmark_genero_complex | KenLM | 62/113 (54,90 %) | 62/113 (54,90 %) | +0 | +0.00 | +0.00 | +0.00 | 0 | 0 |
| benchmark_genero_complex | Motor | 61/113 (54,00 %) | 61/113 (54,00 %) | +0 | +0.00 | +0.00 | +0.00 | 0 | 0 |

## Qué cambia

**Mejora** (Apertium acierta donde spaCy fallaba):
- Verbos en mayúscula al inicio de frase, que spaCy tomaba por nombre
  propio: *Resulti → Resulte*, *Declari → Declare*, *Millori → Millore*,
  *DISPOSO → DISPOSE*, *Posseeixi → Posseïsca*.
- Participios adjetivales: *les informacions ofertes → oferides* (RC107,
  antes falso negativo aceptado).
- Incoativos con el lema correcto: *repercuteix → repercutix*, *destruïx*.
- Género de palabras que spaCy no sabía: *el blat de moro → la dacsa*,
  *el préssec → la bresquilla* (diccionario de Apertium).

**Empeora** (errores del desambiguador de `apertium-cat`, no del adaptador;
se reproducen igual con el modo `cat-tagger` sin modificar):
- Infinitivo tras *per* etiquetado como nombre (*per ser*, *per esmorzar*,
  *per regular*): no se aplica *per → per a*. Es la causa más repetida.
- Categoría errónea en homógrafos: *Aquesta deu* → NUM, *iniciatives
  reeixides* → NOUN, *recull* → nombre.
- Lema erróneo: *pareix* → *parir* (spaCy: *parèixer*), y sale *parix*.
- Participios: todos los que no van tras *haver* pasan a ADJ (convención
  UD de spaCy); *espais closos* ya no se traduce a *tancats*.

## Etiquetado (4.416 frases de manual, gplsi y BOE estricto)

| | spaCy | Apertium |
|---|---|---|
| Tiempo | 19,7 s | 17,9 s |
| Palabras sin etiqueta | 0 % | 0,48 % (desconocidas) |
| POS igual a spaCy | — | 90,3 % |
| Género igual (si los dos lo dan) | — | 99,1 % |

## Siguiente paso posible

Las regresiones vienen del desambiguador. Se pueden corregir con reglas CG
propias antes del `cat.rlx` (fase 6 de `hoja_de_ruta_apertium.md`), por
ejemplo "infinitivo tras *per*/*a*/*de* → verbo".
