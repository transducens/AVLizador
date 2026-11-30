# Verbos incoativos: del diccionario de Apertium al léxico (30/11/2026)

## Qué se ha hecho

Los verbos incoativos ("serveix" → "servix") se traducían en catalán →
valenciano con una regla (`rules/cat_val/incoatius.py`: spaCy propone,
el diccionario valida). Ahora están en el diccionario de conjugaciones
(`dades/lexic/conjugaciones_general.json`) y la regla de catalán →
valenciano se ha quitado del motor.

- **Por qué faltaban.** La AVL admite las dos formas en valenciano
  ("serveix" y "servix"), así que el proveedor no las trata como par
  dialectal. Su diccionario trae de cada incoativo 13 formas (servisc,
  servisca, servira…), pero no las 4 en "-ix": presente p2 sg, p3 sg y
  p3 pl, e imperativo p2 sg.
- **De dónde salen.** De la expansión de `apertium-cat` (`lt-expand`),
  que marca las formas valencianas con `v:verbs_ix` (servix) y
  `v:verbs_val` (servisc, servisca, servira).
- **Lista de referencia.** Una lista de 362 incoativos hecha por el
  equipo.

## Cobertura del léxico

Formas que difieren entre catalán central y valenciano: 17 por verbo.

| | Antes | Después |
|---|---|---|
| Lista del equipo (362): verbos en el léxico | 325 | 334 |
| Lista del equipo (362): formas | 68,6 % | 92,1 % |
| Lista del equipo que también está en Apertium (332): formas | 74,3 % | 100 % (salvo 4 de "parir", excluidas a propósito) |
| Incoativos de Apertium (499): formas | 72,7 % | 97,0 % |
| Formas distintas de las de Apertium | 11 | 0 |

Lo que falta son 28 verbos de la lista que tampoco están en Apertium
(abonir, adolorir, amollir, bandir, bleir, botir…).

## Cambios en `conjugaciones_general.json`

- **1.505 filas nuevas `INCOATIU_*`.** Siguen el formato del proveedor:
  una fila por pareja catalán/valenciano, con todas sus lecturas en
  `morfologia` ("serveix" → "servix" lleva presente p3 sg e imperativo
  p2 sg).
  - Las 4 formas en "-ix" de 467 verbos.
  - El paradigma entero de 9 verbos de la lista que no estaban: abellir,
    ablanir, afeblir, apetir, deslluir, encongir, envair, patir,
    retorquir.
  - El imperfecto de subjuntivo de "sofrir" (sofrira…), que Apertium solo
    reconoce al analizar.
- **Formas regulares donde Apertium no genera la suya.** En oferir,
  imprimir, reimprimir, enfollir, espaordir y preexistir se puso la
  forma regular: central "-eix" → valenciana "-ix" ("imprimeix" →
  "imprimix").
- **Choques con el proveedor.** `verbos_diferentes_conjugados.json`
  traduce sofrir → patir, apetir → abellir y afeblir → debilitar. Las 26
  filas nuevas que chocan llevan `canonica: false` y
  `problema: "colision"`, igual que ya se hizo con LIMPIO_864, así que
  sigue ganando el proveedor ("sofreix" → "pateix").
- **Verbos con dos formas valencianas.** En vestir, desvestir, revestir,
  investir, reinvestir, envestir, transvestir y arrodonir se eligió la
  forma en "-ix" ("vestix", no "vist"), la misma que ya usaba el léxico
  en la primera persona ("vestisc").
- **Formas excluidas.** "pareix", "pareixes" y "pareixen" de "parir"
  también son formas de "parèixer" y convertían "pareix que…" en "parix
  que…". Ningún otro verbo en -èixer choca con las formas nuevas.
- **Correcciones.**
  - Diéresis en desconstruir y extruir: "desconstruisc" pasa a
    "desconstruïsc", como en "construir" (18 filas).
  - El campo `verbo` "reeestablir" pasa a "reestablir" (13 filas).
  - Se rellenó la `morfologia` vacía de 126 filas de incoativos (solo
    sirve para detectar homógrafos; no cambia ninguna traducción).
- **Duplicados.** Se quitaron 113 filas `LIMPIO_*` que repetían una fila
  del proveedor en verbos incoativos sin marcas propias, y se limpiaron
  lecturas repetidas dentro de una misma fila (abastir, percudir). En
  los verbos incoativos no queda ningún duplicado. En el resto del
  fichero quedan 700 duplicados antiguos del mismo tipo, sin tocar.
- **Sin tocar.** "engolir" (el léxico y Apertium dicen los dos "engul")
  y "consentir" (los dos lo conjugan sin "-eix", aunque está en la lista
  del equipo).

## Evaluación

### Catalán → valenciano, sistema completo (KenLM), en caiman

`avlizador avalua --motor`, tres pasadas sobre el mismo código. Frases
exactas con el sistema completo (Motor + KenLM + sentit):

| Benchmark | 1. Antes | 2. Léxico nuevo | 3. Léxico nuevo, sin `cat_val/incoatius.py` |
|---|---|---|---|
| manual (458) | 232 | 232 | 232 |
| 151 (154) | 144 | 144 | 144 |
| homografs_v2 (128) | 100 | 100 | 100 |
| gplsi (1.958) | 1.550 | 1.551 | 1.551 |
| boe_estricte (2.000) | 1.894 | 1.894 | 1.894 |

El motor solo da lo mismo: +1 en gplsi y el resto igual.

- **El léxico nuevo no empeora nada.** En el manual el BLEU baja 0,02
  sin que cambie ninguna frase exacta: "persisteix" → "persistix", que
  la referencia del BOE deja en "-eix" y que la AVL acepta.
- **Las pasadas 2 y 3 son idénticas en todas las métricas.** La regla ya
  no aporta nada y se quitó del motor.

### Valenciano → catalán, motor (esta dirección no usa KenLM)

- **Léxico nuevo, con la regla.** gplsi pasa de 1.451 a 1.532 frases
  exactas: 87 mejoran y ninguna empeora. Son sobre todo plurales en
  "-ixen" que la regla no cubría.
- **Sin la regla `val_cat/incoatius.py`:** se pierde.

| Benchmark | Con la regla | Sin la regla |
|---|---|---|
| gplsi | 1.532 | 1.502 |
| boe_estricte | 1.034 | 1.026 |
| manual | 176 | 175 |
| 151 | 103 | 103 |

  El diccionario de conjugaciones solo se aplica en esta dirección si
  spaCy etiqueta la palabra como verbo, y spaCy (entrenado en catalán
  central) no reconoce "establix" ni "requerix" como verbos. La regla
  funciona por sufijo y no depende de eso. **Se mantiene.**

## Riesgos conocidos

- **"unix" en minúscula usado como nombre** pasa a "uneix" en valenciano
  → catalán. "Unix" con mayúscula se respeta. Se deja así porque "unix"
  como verbo (de "unir") es mucho más frecuente.
- **El proveedor escribe "-eix" en el valenciano de los verbos que
  sustituye** ("sofreix" → "pateix", "apeteix" → "abelleix"). La AVL lo
  acepta, pero no es coherente con el resto del léxico.

## Pendiente

- **Los 28 verbos de la lista que no están en Apertium:** buscar otra
  fuente o escribirlos a mano.
- **Decidir "engolir" y "consentir".**
- **Informar a Apertium** de las formas que reconoce al analizar pero no
  genera (imprimir, sofrir, oferir).
- **Informar al proveedor** de las formas "-ix" que faltan, de la errata
  "reeestablir" y de la diéresis de desconstruir y extruir.
- **Los 700 duplicados antiguos** `LIMPIO_*` del resto del fichero.

## Ficheros del estudio

Viven fuera del repositorio, en la carpeta `incoatius_apertium/` junto al
clon:

- **La comparación con Apertium y la cobertura:** `1_` a
  `6_incoatius_*`, de `scripts/incoatius.py` y `run_incoatius.sh`.
- **Todas las formas de los 477 incoativos tal como quedan en el
  léxico:** `7_lexic_incoatius.tsv`. Tiene el mismo formato que
  `1_incoatius_comparacio.tsv`, más las columnas `origen`
  (lexic / afegit / corregit) e `id`.
- **El script que generó las filas:** `scripts/afegeix_lexic.py`. Es de
  un solo uso: aplicado otra vez sobre el léxico ya cambiado, duplicaría
  filas.
- **La prueba en el clúster:** `scripts/prova_incoatius.sh`.
