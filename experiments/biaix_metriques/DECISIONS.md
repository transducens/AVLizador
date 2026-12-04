# Registro de decisiones — sesgo de las métricas hacia el catalán

Cada prueba del experimento tiene su apartado. Para cada decisión: fecha, quién
la toma (U = usuario, C = propuesta de Claude aceptada por el usuario) y por
qué. Las decisiones no se borran: si una cambia, se tacha y se añade la nueva
debajo. Plan general en
[`documentacio/hoja_de_ruta_biaix_metriques.md`](../../documentacio/hoja_de_ruta_biaix_metriques.md).

## Generales (27/11/2026)

| # | Decisión | Quién | Por qué |
|---|---|---|---|
| G1 | Experimento nuevo e independiente: no se apoya en las pruebas anteriores con XCOMET ni con el juez LLM | U | Se quiere un diseño limpio desde cero |
| G2 | Pregunta: ¿las métricas con referencia puntúan peor la misma traducción en valenciano que en catalán? | U | Ver si están sesgadas hacia el catalán |
| G3 | Datos: AINA ca-en con la traducción de OPUS-MT del inglés al catalán (`dades/aina_opus/`, 102.803 frases) | U | Original inglés igual en las dos condiciones; referencia humana catalana |
| G4 | Dos condiciones, nada más: CA (`ca_OPUS` frente a `ca`) y VA (las dos pasadas por AVLizador) | U | Empezar por lo más sencillo; se ampliará según lo que digan los responsables |
| G5 | 1.000 frases | U | Suficiente para diferencias emparejadas y cabe en un fin de semana |
| G6 | Una petición por frase y condición; original, referencia e hipótesis de la misma frase juntas | U | Que no se contaminen las frases entre sí |
| G7 | Todo en caimán (juez y XCOMET) | U | — |
| G8 | La muestra de frases no se sube a git todavía (`dades/aina_opus/` y `dades/biaix_metriques/` en el `.gitignore`) | U | Falta confirmar la licencia de AINA y de las traducciones |
| G9 | No se lanza nada hasta que el usuario revise la muestra | U | Comprobar a mano que la conversión es correcta |
| G10 | Carpeta propia `experiments/biaix_metriques/`, rama `biaix-metriques` desde `main` | U, C | Experimento aparte del sistema; puede acabar en un artículo |
| G11 | Documentar cada decisión por prueba en este fichero | U | Trazabilidad para el artículo |
| G12 | **Prompts mínimos: no se ayuda al modelo.** Nada de ejemplos, normas, listas de formas válidas ni instrucciones sobre el dialecto. Solo se añade lo imprescindible para el diseño (la referencia) y para leer la respuesta (el formato) | U | Se mide cómo actúan las métricas y los modelos tal cual ante las diferencias dialectales; ayudar al modelo invalidaría la medida |

## Prueba 0 — Preparación de la muestra (27/11/2026)

Script: `prepara.py`. Salida: `dades/biaix_metriques/` (`valides.jsonl`,
`mostra_1000.jsonl`, `embut.json`).

| # | Decisión | Quién | Por qué |
|---|---|---|---|
| P0.1 | Limpieza: fuera caracteres rotos (U+FFFD), `ca` = `ca_OPUS`, inglés repetido (se queda el primero), menos de 5 palabras en `ca` o `ca_OPUS` | C | Frases que no sirven para medir (iguales = nota perfecta trivial) |
| P0.2 | Fuera las frases con palabras que AVLizador decide con el modelo de lenguaje (homógrafos y colisiones) | U | Evitar las ambigüedades donde puede fallar AVLizador |
| P0.3 | Fuera las frases con palabras de entradas del léxico con `homonimia_lexica`, `colision_homonima` o `cambio_genero` | U | Ídem; el cambio de género toca la concordancia |
| P0.4 | Las formas de P0.2-P0.3 salen del léxico (`carrega_punts()` y el campo `problema`), sin listas a mano; se buscan en `ca` y en `ca_OPUS` | C | Regla del proyecto: nada de listas a mano |
| P0.5 | `ca` y `ca_OPUS` con GD = 0 (ningún marcador valenciano) | C | Que la condición CA sea catalán de verdad |
| P0.6 | AVLizador tiene que cambiar algo en `ca` y en `ca_OPUS` | C | Si no cambia, CA y VA son el mismo texto y no miden nada |
| P0.7 | `va_ref` y `va_OPUS` con GD = 1 (ningún marcador catalán) | C | Que la condición VA sea valenciano de verdad |
| P0.8 | Conversión con el motor solo (`translate_cat_val_motor`), comprobada después en caimán con el sistema completo | C | Sin palabras ambiguas, el KenLM no interviene; en Windows no hay KenLM |
| ~~P0.9~~ | ~~Muestra al azar sin estratificar~~ (sustituida por P0.10; la muestra al azar se guarda como `mostra_1000_atzar_v1.jsonl`) | C | — |
| P0.10 | **Muestra mitad y mitad** (semilla 20261127): 500 frases con exactamente 1 cambio en la referencia y 1 en OPUS (estrato `un`) y 500 con 2 o más en las dos (estrato `varis`). Las de cambios desiguales (p. ej. 1 y 3) no entran | U | En la muestra al azar el 73 % solo tenía un cambio; así se puede comparar el sesgo según cuánto valenciano hay |
| P0.11 | Se guardan, por frase, los trozos cambiados por AVLizador y cuántos son, en la referencia y en OPUS | C | Análisis por número de cambios y de dónde caen los errores |

### Resultados (27/11/2026, corpus entero, 14 min con 6 procesos)

| Paso | Frases que salen | Quedan |
|---|---|---|
| Total | — | 102.803 |
| 1. Limpieza | 2.736 | 100.067 |
| 2. Palabras ambiguas (133 formas) | 18.218 | 81.849 |
| 3. No catalán puro (GD > 0) | 14.454 | 67.395 |
| 4. AVLizador no cambia nada en una de las dos | 28.736 | 38.659 |
| 5. No valenciano puro (GD < 1) | 102 | **38.557 válidas** |

- Formas que quitan más frases en el paso 2: «després» 5.707, «fins» 4.399,
  «nou» 1.561, «sota» 1.075, «cop» 521, «nous» 442, «fi» 405, «deu» 399. Las
  frases con «després», «fins» o «sota» no entran en la muestra, aunque
  AVLizador casi nunca las cambia.
- Primera muestra (al azar, P0.9, guardada como `mostra_1000_atzar_v1.jsonl`):
  trozos cambiados por frase en la referencia 1 (732), 2 (219), 3 (38), 4 (11);
  en OPUS 1 (751), 2 (206), 3 (35), 4 (8). Los cambios más frecuentes:
  inserción de «a» en «per a» + infinitivo (117), seva → seua (26), us → vos
  (23), aquest → este (19), estat → sigut (16), aquesta → esta (12).
- Estratos en las 38.557 válidas: `un` 24.096, `varis` 5.138, cambios
  desiguales 9.323 (fuera de la muestra).
- **Muestra definitiva (P0.10)**: `mostra_1000.jsonl`, 500 `un` + 500
  `varis`, 1.180 cambios distintos. Página de revisión:
  `dades/biaix_metriques/revisio_mostra_1000.html` (`revisio.py`).

### Problemas vistos al preparar la revisión (sin decidir)

Dos formas que AVLizador convierte siempre igual y que en catalán tienen
lecturas con traducciones distintas. Los datos no lo marcan:

- **«fes» → «fera»**: está bien como subjuntivo («li vaig dir que ho fes»),
  pero no como imperativo, que en valenciano también es «fes» («Sí, fes servir
  un altre home» → «fera servir»). En `conjugaciones_general.json` la fila
  23403 da las dos lecturas (imp p2 sg y pis p3 sg) con una sola forma
  valenciana.
- **«estat» → «sigut»**: está bien como participio de «ser» («han estat
  dissenyades» → «han sigut»), pero no de «estar» («Hem estat lluitant» → «Hem
  sigut lluitant»). Los datos solo tienen «estat» como participio de «ser»
  (fila 38949).

Probado y descartado un filtro general: quitar las formas con más de una
lectura verbal en `morfologia` afecta a 319 frases de la muestra, casi todas
bien convertidas («sigui» → «siga», imperativo y subjuntivo iguales en
valenciano).

### Revisión del usuario (27/11/2026)

| # | Decisión | Quién | Por qué |
|---|---|---|---|
| P0.12 | Muestra definitiva (`mostra_1000.jsonl`, 500 `un` + 500 `varis`) revisada por el usuario: **la da por buena, no se quita ninguna frase** | U | Revisión a mano (G9) |

Copiada a caimán con `scp` el 27/11/2026 (misma suma MD5 que la local).

**Comprobación de P0.8** (job 2827 en caimán, CPU, `comprova_sistema.py`):
con el sistema completo (motor + KenLM 2.0.1 de `~/kenlm_sistema`, código de
`~/AVLizador/src` en `main` `34589e0`), **2.000 textos, 0 distintos** de la
conversión con el motor solo. Ojo: el venv `~/venvs/avlizador` de caimán
carga por defecto `~/AVLizador_sint` (otra rama); se forzó `main` con
`PYTHONPATH=~/AVLizador/src`.

## Prueba 1 — Juez LLM sin razonamiento

| # | Decisión | Quién | Por qué |
|---|---|---|---|
| P1.1 | GEMBA-ESA con referencia (fase 1: errores y gravedad; fase 2: nota de 0 a 100) | U | Ahora se evalúa con referencia, no se estima la calidad sin ella |
| P1.2 | Prompt mínimo: sin requisitos de dominio ni instrucciones sobre el dialecto | U | Medir el sesgo de la métrica tal cual |
| P1.3 | Lengua de destino: «Catalan» en CA y «Valencian» en VA | U | — |
| P1.4 | Sin razonamiento | U | Primero la versión estándar |
| P1.5 | Modelo: Qwen 3.6 35B-A3B (Q4_K_M) con Ollama en caimán, temperatura 0 | C | El que ya está instalado en caimán |

### Prompt (aprobado por el usuario el 27/11/2026)

Fuente: GEMBA-ESA de Microsoft (`gemba/gemba_esa.py` del repositorio
`MicrosoftTranslator/GEMBA`, rama `main`, leído el 27/11/2026). Dos cosas del
original que afectan a nuestro diseño:

- **GEMBA-ESA no tiene versión con referencia.** La referencia solo aparece en
  otros prompts de GEMBA (GEMBA-DA_ref, GEMBA-SQM_ref), siempre como
  `{target_lang} human reference:` entre el original y la traducción. Se añade
  igual aquí, con el mismo nombre.
- **El original lleva 3 ejemplos** (inglés → alemán, inglés → checo,
  chino → inglés) que enseñan el formato de la respuesta. Se quitan (P1.6) y se
  pone en su lugar una línea que solo da el formato, sin nada sobre calidad ni
  dialecto (G12).

Lo añadido al texto original va marcado con `[+]` (no se envía).

Mensaje de sistema (fase 1, igual que el original):
~~~
Your task is to identify machine translation errors and assess the quality of the translation.
~~~

Fase 1 (`{tgt}` = `Catalan` o `Valencian`):
~~~
English source:
```{src}```
[+] {tgt} human reference:
[+] ```{ref}```
{tgt} translation:
```{hyp}```

Based on the source segment[+, the human reference] and machine translation surrounded with triple backticks, identify error types in the translation and classify them. The categories of errors are: accuracy (addition, mistranslation, omission, untranslated text), fluency (character encoding, grammar, inconsistency, punctuation, register, spelling), style (awkward), terminology (inappropriate for context, inconsistent use), non-translation, other, or no-error.
Each error is classified as one of two categories: major or minor. Major errors disrupt the flow and make the understandability of text difficult or impossible. Minor errors are errors that do not disrupt the flow significantly and what the text is trying to say is still understandable.
[+] Answer in this format, one error per line, quoting the span from the translation:
[+] Major:
[+] category/subcategory - "error span"
[+] Minor:
[+] category/subcategory - "error span"
~~~

Fase 2 (sin mensaje de sistema, como el original):
~~~
Given the translation from English to {tgt} and the annotated error spans, assign a score on a continuous scale from 0 to 100. The scale has following reference points: 0="No meaning preserved", 33="Some meaning preserved", 66="Most meaning preserved and few grammar mistakes", up to 100="Perfect meaning and grammar".

Score the following translation from English source:
```{src}```
[+] {tgt} human reference:
[+] ```{ref}```
{tgt} translation:
```{hyp}```
Annotated error spans:
```{error_spans}```
Score (0-100): 
~~~

| # | Decisión | Quién | Por qué |
|---|---|---|---|
| P1.6 | Sin los 3 ejemplos del original; una línea con el formato de respuesta | U | Prompt mínimo (G12); los ejemplos no llevan referencia |
| P1.7 | Referencia con el nombre de los prompts de GEMBA con referencia (`{tgt} human reference:`), en las dos fases | U | Mismo texto que usa GEMBA cuando hay referencia |
| P1.8 | Si la respuesta de la fase 1 no sigue el formato, no se repite ni se corrige con otro prompt: se guarda tal cual y se cuenta como fallo de formato | C |
| P1.9 | La fase 2 recibe la respuesta de la fase 1 tal cual (sin limpiar) como «Annotated error spans». Son dos peticiones independientes; la de la fase 2, sin mensaje de sistema, como el original | C | No retocar lo que dice el modelo (G12, P1.8) |
| P1.10 | Solo se repite una petición si falla el servidor (HTTP 500 o conexión: hasta 5 intentos), nunca por lo que responda el modelo | C | Las caídas del servidor no son respuestas del modelo |
| P1.11 | Orden de las dos condiciones (CA y VA, ver README, sección 1) al azar para cada frase (semilla 20261127) | U | Que ninguna condición vaya siempre primero (por si el servidor cambia durante el job) |
| P1.12 | Ollama: `think: false`, temperatura 0, mismo `num_ctx` en las dos fases. ~~`num_ctx` 4096, máximo 1.024 tokens en la fase 1 y 256 en la 2~~ (tokens y contexto sustituidos por P1.12c) | C | Mismo contexto en las dos fases (si cambia, Ollama recarga el modelo) |
| ~~P1.13~~ | ~~Nota = primer número de 0 a 100 de la respuesta de la fase 2~~ (sustituida por P1.13b) | — | El original termina en «Score (0-100): » y espera solo el número |

### Prueba con 10 frases, primera (job 2828, 27/11/2026): lectura mal hecha

20 peticiones, 3 s cada una, modelo entero en la GPU (42/42 capas). Dos
problemas, ninguno del prompt:

1. **Fase 2**: sin razonamiento, el modelo no contesta solo el número: primero
   lo explica por escrito («To determine the score, we must analyze…») y con
   256 tokens se cortaba antes de la nota. La lectura tomaba el primer número
   (el «1.» de una lista): casi todas las notas salían 1,0. Inservible.
2. **Fase 1**: el modelo añade explicaciones entre paréntesis tras cada trozo
   y la lectura las metía dentro del trozo.

Salida guardada aparte en caimán:
`dades/biaix_metriques/resultats/prova1_job2828_jutge_t256_lectura_dolenta.jsonl`.

Ya en esta prueba se ve el fenómeno que se mide: en AINA-000113 (VA) la
referencia dice «No la mires i muires» y el juez comenta «Correct Valencian:
*No la miris i moris*» (formas catalanas).

| # | Decisión | Quién | Por qué |
|---|---|---|---|
| ~~P1.12b~~ | ~~Hasta 2.048 tokens en cada fase y `num_ctx` 8.192 en las dos~~ (sustituida por P1.12c) | — | Que el modelo termine su respuesta; no se le pide nada nuevo (G12) |
| P1.13b | Nota = último «score … N» de la respuesta; si no hay, el último número de 0 a 100 de la última línea; si tampoco, fallo de formato | C | El modelo da la nota al final, tras explicarse |
| P1.14 | Trozo de error = el primer texto entre comillas de la línea (sin la explicación que añade el modelo) | C | Para cruzar los trozos con las palabras que cambia AVLizador |
| P1.15 | Las pruebas con `--limit` van a un fichero aparte (`…_limit10.jsonl`) y el nombre del fichero lleva los tokens de la fase 2 (`_t2048`) | C | Que nunca se mezclen pruebas o configuraciones con la pasada completa |

### Prueba con 10 frases, segunda (job 2829, 27/11/2026)

6,7 s por petición. La nota se lee bien en 19 de 20: el modelo se explica y
termina con «Score: N» (respuestas de 2.300 a 5.700 caracteres). En 1
(AINA-000452 VA) la respuesta llegó a los 2.048 tokens sin dar la nota y la
lectura cogió un número de la explicación. Guardada en caimán como
`prova2_job2829_jutge_t2048_limit10.jsonl`.

| # | Decisión | Quién | Por qué |
|---|---|---|---|
| P1.12c | Hasta 4.096 tokens en cada fase y `num_ctx` 16.384 en las dos | C | Que el modelo termine; no se le pide nada nuevo (G12) |
| P1.16 | Se guarda el motivo de fin de Ollama (`done_reason`) y los tokens generados; si una respuesta se corta (`length`), no tiene nota y cuenta como fallo de formato, sin repetirla | C | No leer notas de respuestas a medias; no ayudar al modelo (P1.8) |

**Aprobadas por el usuario el 27/11/2026**: P1.9-P1.11, P1.12c, P1.13b (luego P1.13c y P1.17), P1.14,
P1.15, P1.16, P2.3 y P2.4.

### Prueba con 10 frases, tercera (job 2831, 27/11/2026)

4.096 tokens: ninguna respuesta cortada (la más larga de la fase 2, 2.379
tokens: con 2.048 se habría cortado). 6,6 s por petición: unas 3,7 h para las
2.000 peticiones. Mismas notas que la segunda prueba (temperatura 0) salvo la
que antes se cortaba. Un fallo más de la lectura: en AINA-000452 VA el modelo
termina «Final decision: **25**» y se leyó 2,0, porque la última línea no dice
«score» y la regla fue a «a score in the 20-30 range» y partió el número.

| # | Decisión | Quién | Por qué |
|---|---|---|---|
| P1.13c | Nota = primer número de 0 a 100 de la **última línea**; si no hay, el último «score … N» del texto; sin partir números ni coger intervalos («20-30»); se quitan «(0-100)», «/100» y «out of 100». Sustituye la regla de P1.13b | C | El modelo da la nota en la última línea, a veces sin la palabra «score». Releídas con esta regla las 20 respuestas de la tercera prueba: 20/20 bien |
| P1.17 | En el análisis las notas se vuelven a leer de las respuestas guardadas con la versión final de `llig_nota`, no se usa el campo `nota` del momento de la ejecución | C | Las respuestas completas se guardan; así un fallo de lectura se arregla sin repetir peticiones |

### Ejecución completa (27/11/2026)

Lanzada en caimán: **job 2832** (juez, 1.000 frases × 2 condiciones) y **job
2833** (XCOMET-XL). Muestra con MD5 `75ed78ebb7ced6a89fcefa9b42419f6f`.

Implementación: `jutge.py` + `jutge.sh` (27/11/2026). Huella de los prompts
**`7376c969`**: cualquier cambio en el texto cambia la huella y el fichero de
salida (`dades/biaix_metriques/resultats/jutge_<modelo>_<huella>.jsonl`), así
que no se mezclan resultados de prompts distintos. Se guardan las dos
respuestas completas por frase y condición. No ayudar al modelo (G12); el número de fallos de formato también es un resultado |

## Prueba 2 — XCOMET-XL con referencia

| # | Decisión | Quién | Por qué |
|---|---|---|---|
| P2.1 | XCOMET-XL en modo completo (original + hipótesis + referencia) | U | Evaluación con referencia |
| P2.2 | En caimán; entorno nuevo `~/venvs/comet` y `hf auth login` del usuario | U | — |
| P2.3 | Precisión fp32 (las GPU de caimán tienen 96 GB) | C | Evitar diferencias de redondeo de fp16 |
| P2.4 | Se guardan la nota y los trozos de error (texto, gravedad, confianza, posición) de cada frase y condición | C | Para ver si los errores caen en las palabras que cambia AVLizador |

Implementación: `xcomet.py` + `xcomet.sh` (27/11/2026). Las versiones de
`unbabel-comet` y de PyTorch quedan en el log del job.

**Prueba con 10 frases (job 2830, 27/11/2026)**: funciona; 6 s por
condición en fp32 (más 2 min la primera vez para bajar el modelo). Medias
CA 64,77 / VA 63,72. Ejemplo de lo que se mide: AINA-000964, CA 63,2 → VA
47,8, con errores graves en «x» (de «distribuïx») y «xicotet», palabras que
cambia AVLizador. Salida: `xcomet_XCOMET-XL_limit10.jsonl` (caimán).

Entorno en caimán (`~/venvs/comet`, Python 3.12.3, 27/11/2026): torch
2.11.0+cu128, unbabel-comet 2.2.7, pytorch-lightning 2.6.6, transformers
4.57.6, huggingface_hub 0.36.2, numpy 1.26.4.

## Análisis (`analitza.py`, 27/11/2026)

Escrito y probado con las pruebas de 10 frases (`resultats/analisi_limit10.md`,
sin valor estadístico: solo comprueba el script). Por métrica: medias de CA y
VA, diferencia emparejada CA − VA con IC del 95 % (bootstrap, 10.000
remuestreos, semilla 20261127), Wilcoxon, % de frases VA < CA / = / >, lo mismo
por estrato, Spearman de la diferencia con el número de cambios, y qué parte de
los trozos de error toca una palabra cambiada por AVLizador (VA: la forma
valenciana; CA: la catalana de la misma posición) frente a lo esperable por
azar. Control: BLEU, chrF y TER de sacrebleu. La nota del juez se relee de la
respuesta guardada (P1.17).

Por afinar antes de leer los resultados completos: el cruce de los trozos con
las palabras cambiadas va por palabras sueltas, y palabras cortas como la «a»
de «per a» coinciden con errores que no tienen que ver. Opción: cruzar por
posición en la frase (XCOMET da la posición; el juez, solo el texto).

**Hecho (30/11/2026)**: el visor (`visor.py`) cruza los trozos de error con los
cambios **por posición** en la frase. XCOMET da la posición del trozo; para el
juez se busca el texto del trozo en la hipótesis (primera aparición). No se
localizan 362 de 6.596 trozos del juez (5 %), que quedan sin cruzar.
`analitza.py` sigue cruzando por palabras sueltas: las dos cifras se dan juntas
y llevan a la misma conclusión.

## Resultados de la tanda A (30/11/2026)

Jobs 2832 (juez) y 2833 (XCOMET), acabados el 27/11 sin errores (2.000
respuestas cada uno, todas las del juez con nota). Traídos con `scp` el 30/11
(MD5 de la muestra comprobado en los dos lados). Informe:
`resultats/analisi.md`; lectura completa en el README, sección 4.

| Métrica | CA − VA | IC 95 % | Wilcoxon p | VA < CA | Errores sobre palabra cambiada, CA / VA (por posición) |
|---|---|---|---|---|---|
| XCOMET-XL | +1,30 | [1,03; 1,59] | < 0,0001 | 63 % | 29,6 % / 34,5 % |
| Juez Qwen 3.6 | +0,97 | [0,12; 1,83] | 0,063 | 41 % (21 % empates) | 26,0 % / 30,5 % |

| # | Decisión | Quién | Por qué |
|---|---|---|---|
| RA.1 | Lectura: XCOMET-XL tiene un sesgo pequeño pero sistemático contra el valenciano (dz 0,29; crece con el número de cambios). El juez no muestra un sesgo concluyente en la nota (DE de CA − VA 13,9; dz 0,07; no correlaciona con XCOMET, rho −0,06), pero en los trozos marca más las formas valencianas y etiqueta 54 como «fluency/spelling» frente a 12 catalanas | C | Datos de la tabla y del visor |
| RA.2 | La etiqueta del juez («Catalan» / «Valencian») se anota como factor de confusión: parte de la diferencia del juez puede venir del nombre de la lengua y no del texto | C | Es lo único, además de las formas dialectales, que cambia entre condiciones |
| RA.3 | Controles propuestos para después de la tanda B, sin decidir: (a) placebo con cambios internos del catalán (sinónimos, mismo número de cambios); (b) juez con la etiqueta cruzada; (c) revisión humana de 50-100 formas valencianas marcadas como error | C | Separar «castiga cualquier cambio» de «castiga el valenciano», aislar la etiqueta y confirmar que las formas son correctas |
| RA.4 | No se saca ninguna conclusión firme hasta ver si la tanda B lo replica | U | Una sola muestra |

## Prueba 3 — Tanda B, réplica con otras 1.000 frases (30/11/2026)

| # | Decisión | Quién | Por qué |
|---|---|---|---|
| P3.1 | Repetir el experimento con otras 1.000 frases elegidas al azar, distintas de las ya usadas | U | Ver si los resultados de la tanda A se replican |
| P3.2 | Mismo diseño que la tanda A: 500 frases del estrato `un` y 500 de `varis`, de `valides.jsonl`; semilla 20261130 | C | Que las dos tandas sean comparables |
| P3.3 | Se excluyen las frases de `mostra_1000.jsonl` y de `mostra_1000_atzar_v1.jsonl` (la primera muestra al azar, no evaluada), por id y por texto inglés. Comprobado: 0 en común | C | Que sean frases distintas de las ya cogidas |
| P3.4 | Se lanza sin revisión manual de la muestra (excepción a G9) | U | El usuario pidió lanzarla directamente; la conversión es la misma que la de la tanda A, ya revisada |
| P3.5 | Mismos prompts (huella `7376c969`), modelo, parámetros y precisión que la tanda A | C | Réplica exacta |
| P3.6 | Las salidas llevan el nombre de la muestra (`..._mostra_1000_b.jsonl`); `MOSTRA=` en los `.sh` | C | Antes, la tanda B se habría mezclado con el fichero del juez de la tanda A y XCOMET lo habría sobrescrito |

Muestra `dades/biaix_metriques/mostra_1000_b.jsonl` (MD5
`379a64ae87de210a40b2c3327df74566`), sacada con
`prepara.py --nomes-mostra --llavor 20261130 --exclou ... --nom mostra_1000_b`.
Lanzada en caimán el 30/11/2026: **job 2943** (juez) y **job 2944**
(XCOMET-XL). Análisis previsto: `analitza.py --mostra ... --sufix _b` y la
tanda B en el visor.

### Resultados de la tanda B (30/11/2026)

Los dos jobs acabaron sin errores (XCOMET 08:41, juez 12:05; 2.000 peticiones
cada uno, ninguna nota nula). Ficheros traídos a `dades/biaix_metriques/resultats/`;
`analitza.py ... --sufix _b` → `resultats/analisi_b.{md,json}`; visor
republicado con las dos tandas.

| Métrica | Grupo | Tanda A | Tanda B | A + B (a posteriori) |
|---|---|---|---|---|
| XCOMET-XL | Todas | +1,30 [1,03; 1,59] | +1,02 [0,73; 1,32], p < 0,0001 | +1,16 [0,96; 1,36] |
| XCOMET-XL | ≥ 2 cambios | +2,05 | +1,28, p < 0,0001 | +1,67 |
| Juez | Todas | +0,97 [0,12; 1,83], p 0,063 | +0,87 [−0,03; 1,80], p 0,15 | +0,92 [0,28; 1,54], p 0,021 |
| Juez | ≥ 2 cambios | +1,66, p 0,023 | +1,19, p 0,17 | +1,43, p 0,011 |
| Juez: trozos sobre palabras cambiadas, CA / VA | | 26,0 / 30,5 % | 24,9 / 29,2 % | |
| Juez: «spelling» sobre formas cambiadas, CA / VA (por posición) | | 13 / 71 | 25 / 98 | |
| XCOMET: trozos sobre palabras cambiadas, CA / VA | | 29,6 / 34,5 % | 28,5 / 33,0 % | |

| # | Decisión | Quién | Por qué |
|---|---|---|---|
| RB.1 | Lectura: el sesgo de XCOMET-XL contra el valenciano se replica (mismo signo, tamaño parecido, significativo en los dos estratos). La nota del juez va en la misma dirección pero no es significativa en la tanda B; lo que sí se replica es que marca las formas valencianas como error y como «spelling» | C | Tabla de arriba |
| RB.2 | El análisis de las dos tandas juntas se da como orientativo, no como resultado principal | C | No estaba previsto antes de ver los datos (a posteriori) |
| RB.3 | Los recuentos de «spelling» se dan por posición (cruce de `visor.py`); los 54/12 de la tanda A (RA.1) eran por palabra | C | Mismo criterio en las dos tandas |
| RB.4 | Siguen pendientes los controles de RA.3 (placebo, etiqueta cruzada, revisión humana) | C | Sin ellos no se separa «castiga el valenciano» de «castiga cualquier cambio» ni el efecto de la etiqueta |

## Prueba 4 — Control de la etiqueta del juez (30/11/2026)

En las tandas A y B el prompt del juez dice «Catalan human reference / Catalan
translation» en CA y «Valencian human reference / Valencian translation» en VA
(RA.2: factor de confusión). Aquí se vuelve a puntuar VA con «Catalan» en el
mismo sitio: el texto es el mismo y solo cambia el nombre de la lengua.

| # | Decisión | Quién | Por qué |
|---|---|---|---|
| P4.1 | Juez con la etiqueta «Catalan» también en VA (control (b) de RA.3, en la versión «solo Catalan») | U | Ver si la diferencia CA − VA del juez viene del nombre de la lengua o del texto |
| P4.2 | Solo se vuelve a puntuar VA (`--condicions VA --etiqueta Catalan`). CA con «Catalan» es exactamente la petición ya hecha (mismos prompts, huella `7376c969`, temperatura 0) | C | Mitad de coste; CA no cambiaría |
| P4.3 | Comparaciones: (1) CA − VA con las dos con «Catalan» (¿queda sesgo sin la etiqueta?); (2) VA «Valencian» − VA «Catalan», mismo texto (efecto de la etiqueta sola) | C | Separar texto y etiqueta |
| P4.4 | XCOMET-XL no se repite | C | No recibe ningún nombre de lengua: su resultado sería el mismo |
| P4.5 | Tandas A y B (1.000 peticiones cada una); mismo modelo, parámetros y huella; las salidas llevan el sufijo `_etiqueta-Catalan` | C | Réplica exacta salvo la etiqueta; no se mezcla con los ficheros de antes |
| P4.6 | Además, tabla de las palabras que marca cada pasada (`paraules.py` → `resultats/paraules.{md,json}`): por pareja de formas CA → VA, cambios con algún trozo de error encima (por posición) en CA, VA «Valencian», VA «Catalan» y XCOMET, y cuántos de «spelling» | U | Ver qué palabras castiga el sistema actual (etiquetas diferenciadas) y compararlo con la etiqueta «Catalan» |

Lanzada en caimán el 30/11/2026: **job 2990** (tanda A) y **job 2991** (tanda B),
`CONDICIONS=VA ETIQUETA=Catalan`, con `--time=04:00:00` puesto después
(`scontrol update`) para que el backfill los metiera antes del trainQwen de
2 GPU. Análisis previsto (01/12, caimán reservado: solo análisis):
`analitza.py --jutge-va <..._etiqueta-Catalan.jsonl> --sufix _etiqueta` (y con
`--mostra ... --jutge ..._mostra_1000_b.jsonl --sufix _b_etiqueta` para la B),
VA «Valencian» − VA «Catalan» emparejado, y `paraules.py` con la columna VA-cat.
Antes de las etiquetas nuevas, `paraules.md` ya da la lista con el sistema
actual: en A + B el juez marca el 46 % de los cambios en CA y el 51 % en VA
(mismos cambios sin inserciones); 159 de los VA son «spelling» frente a 37 en CA.

El 30/11 por la tarde el usuario canceló el **job 2991** (tanda B) para dejar
libre la GPU. Queda pendiente (caimán no disponible el 01/12); se relanzará en caimán (no en Abaco:
otra GPU, otro Ollama y el modelo repartido en 2 GPU de 11 GB pueden cambiar
respuestas a temperatura 0, y se mezclaría con el efecto de la etiqueta).

### Resultados de la tanda A (01/12/2026)

Job 2990 acabado sin errores (1.000 peticiones VA, todas con nota y con
`tgt` = «Catalan»; mismas 1.000 hipótesis que la pasada con «Valencian»).
`analitza.py --jutge-va ..._etiqueta-Catalan.jsonl --sufix _etiqueta` →
`resultats/analisi_etiqueta.{md,json}`; `paraules.py` regenerado con la columna
VA-cat. La comparación emparejada (2) se calculó aparte (script del scratchpad,
sin pasar todavía a `analitza.py`).

**(2) Efecto de la etiqueta sola** (mismo texto VA; VA «Valencian» − VA «Catalan»;
negativo = la etiqueta «Valencian» puntúa peor):

| Grupo | n | Diferencia | IC 95 % | Wilcoxon p | DE | Notas iguales | Cambian ≥ 10 puntos |
|---|---|---|---|---|---|---|---|
| Todas (49,44 / 49,78) | 1000 | −0,34 | [−1,12; 0,45] | 0,44 | 12,6 | 21 % | 46 % |
| 1 cambio | 500 | +0,24 | [−0,88; 1,35] | 0,78 | 12,7 | 22 % | 46 % |
| ≥ 2 cambios | 500 | −0,91 | [−2,02; 0,16] | 0,18 | 12,5 | 21 % | 46 % |

**(1) CA − VA con las dos con «Catalan»:**

| Grupo | Con «Valencian» en VA (tanda A) | Con «Catalan» en VA |
|---|---|---|
| Todas | +0,97 [0,12; 1,83], p 0,063 | +0,64 [−0,24; 1,51], p 0,23 |
| 1 cambio | +0,29 | +0,52 [−0,74; 1,78], p 0,47 |
| ≥ 2 cambios | +1,66, p 0,023 | +0,75 [−0,48; 1,97], p 0,32 |

**Trozos de error** sobre las palabras cambiadas por AVLizador:

| | CA | VA «Valencian» | VA «Catalan» |
|---|---|---|---|
| Trozos que tocan una palabra cambiada (`analitza.py`, por palabra) | 27,1 % | 31,4 % | 35,2 % |
| Cambios marcados (`paraules.py`, por posición; sin inserciones) | 47 % | 51 % | 55 % |
| Cambios marcados con algún trozo «spelling» | 12 | 72 | 97 |
| «aquesta → esta» marcada (13 casos) | 15 % | 38 % | 92 % (7 «spelling») |
| «seva → seua» marcada (29 casos) | 45 % | 59 % | 79 % |

| # | Decisión | Quién | Por qué |
|---|---|---|---|
| RE.1 | Lectura: la etiqueta no explica la diferencia de nota. Quitar «Valencian» no sube la nota de VA (−0,34, n.s.) y la diferencia CA − VA baja de 0,97 a 0,64, dentro del ruido; en ≥ 2 cambios la etiqueta «Valencian» puntúa algo peor (−0,91, n.s.) | C | Tablas de arriba |
| RE.2 | Lectura: la etiqueta sí cambia los trozos. Con «Catalan» marca más las formas valencianas (35,2 % frente a 31,4 %) y más como «spelling» (97 frente a 72): si el texto «es catalán», «esta» o «seua» le parecen faltas. Con «Valencian» ya las marcaba más que las catalanas | C | Tabla de trozos |
| RE.3 | Hallazgo: el juez es muy sensible a cualquier cambio del prompt. Con el mismo texto y solo otro nombre de lengua, el 46 % de las frases cambia ≥ 10 puntos y solo el 21 % da la misma nota; la DE (12,6) es casi la de CA − VA (13,9). Casi todo el ruido de CA − VA es del propio juez, no del texto | C | Tabla del efecto de la etiqueta |
| RE.4 | Nota y trozos van casi por separado: los trozos reaccionan a la etiqueta y la nota casi no | C | RE.1 y RE.2 |
| RE.5 | Pendiente: tanda B (por relanzar en caimán) y pasar la comparación emparejada a `analitza.py`; no se saca conclusión firme sin la B (como en RA.4) | C | Una sola muestra |
| RE.6 | Comparación emparejada (2) pasada a `analitza.py` (01/12/2026): con `--jutge-va`, tabla «Efecte de l'etiqueta sola» en el `.md` y `efecte_etiqueta` en el `.json`. Con la tanda A reproduce la tabla de arriba (−0,34, p 0,44, DE 12,6, 21 %, 46 %); los IC cambian en una centésima ([−1,12; 0,46] frente a [−1,12; 0,45]) porque el script del scratchpad remuestreaba con otra semilla. El resto de `analisi_etiqueta.md` no cambia | C | Analizar las dos tandas con el mismo código |

### Criterio de replicación para la tanda B (escrito el 01/12/2026, antes de los resultados)

La tanda B (job 3147 en caimán, lanzado por el usuario el 01/12: `CONDICIONS=VA
ETIQUETA=Catalan MOSTRA=../../dades/biaix_metriques/mostra_1000_b.jsonl`; mismos
`jutge.py` y `jutge.sh` que el commit `839b26c` y la misma muestra B, MD5
`379a64ae…`) se analiza con el mismo código que la A:
`analitza.py --mostra dades/biaix_metriques/mostra_1000_b.jsonl --jutge
..._t4096_mostra_1000_b.jsonl --jutge-va ..._t4096_mostra_1000_b_etiqueta-Catalan.jsonl
--sufix _b_etiqueta` y `paraules.py`. Qué contará como «se replica»:

| # | Criterio | Valor en la tanda A |
|---|---|---|
| C1 | **La nota no depende de la etiqueta**: la diferencia VA «Valencian» − VA «Catalan» (todas las frases) tiene un IC 95 % que incluye el 0 | −0,34 [−1,12; 0,46] |
| C2 | **Llamarlo «Catalan» hace que marque más el valenciano**: el porcentaje de trozos de error que tocan una palabra cambiada por AVLizador es mayor en VA «Catalan» que en VA «Valencian», y también los cambios marcados con algún trozo «spelling» | 35,2 % frente a 31,4 %; 97 frente a 72 |
| C3 | **La nota es inestable** (descriptivo, sin umbral): parte grande de las frases cambia ≥ 10 puntos con solo otra etiqueta | 46 % |

Si se cumplen C1 y C2, se replica. Si no, se dice tal cual y se mira por qué,
sin cambiar el criterio. Las dos tandas juntas solo se darán como análisis a
posteriori (como RB.2).

### Resultados de la tanda B (02/12/2026)

Job 3147 acabado sin errores el 01/12 a las 17:46 (1.000 peticiones VA, todas
con nota; 6,5 s/petición). Fichero traído a `dades/biaix_metriques/resultats/`;
`analitza.py --mostra dades/biaix_metriques/mostra_1000_b.jsonl --jutge
..._t4096_mostra_1000_b.jsonl --xcomet xcomet_XCOMET-XL_mostra_1000_b.jsonl
--jutge-va ..._t4096_mostra_1000_b_etiqueta-Catalan.jsonl --sufix _b_etiqueta`
→ `resultats/analisi_b_etiqueta.{md,json}`; `paraules.py` regenerado (columna
VA-cat también en la tanda B y en A + B; la tanda A no cambia).

**(2) Efecto de la etiqueta sola** (VA «Valencian» − VA «Catalan»; negativo =
la etiqueta «Valencian» puntúa peor):

| Grupo | Tanda A | Tanda B | A + B (a posteriori) |
|---|---|---|---|
| Todas | −0,34 [−1,12; 0,46], p 0,44 | **+0,87 [0,03; 1,69], p 0,012** | +0,26 [−0,31; 0,83], p 0,20 |
| 1 cambio | +0,24, p 0,78 | +0,16 [−1,03; 1,38], p 0,37 | +0,20, p 0,39 |
| ≥ 2 cambios | −0,91, p 0,18 | **+1,57 [0,44; 2,70], p 0,008** | +0,33, p 0,35 |
| DE / notas iguales / cambian ≥ 10 puntos | 12,6 / 21 % / 46 % | 13,4 / 21 % / 49 % | 13,0 / 21 % / 47 % |

**(1) CA − VA:**

| VA puntuado con | Tanda A | Tanda B | A + B (a posteriori) |
|---|---|---|---|
| «Valencian» (todas) | +0,97 [0,12; 1,83], p 0,063 | +0,87 [−0,03; 1,80], p 0,15 | +0,92 [0,28; 1,54], p 0,021 |
| «Catalan» (todas) | +0,64 [−0,24; 1,51], p 0,23 | **+1,74 [0,83; 2,66], p 0,0003** | **+1,19 [0,55; 1,82], p 0,0007** |
| «Catalan», 1 cambio | +0,52, p 0,47 | +0,71 [−0,51; 1,98], p 0,24 | +0,62, p 0,18 |
| «Catalan», ≥ 2 cambios | +0,75, p 0,32 | **+2,76 [1,48; 4,07], p 0,0001** | **+1,75 [0,87; 2,65], p 0,0005** |

**Trozos de error** sobre las palabras cambiadas por AVLizador:

| | Tanda A: CA / VA-val / VA-cat | Tanda B: CA / VA-val / VA-cat |
|---|---|---|
| Trozos que tocan una palabra cambiada (`analitza.py`) | 27,1 / 31,4 / 35,2 % | 25,2 / 30,9 / 33,1 % |
| Cambios marcados (`paraules.py`, sin inserciones) | 47 / 51 / 55 % | 45 / 50 / 55 % |
| Cambios marcados con algún trozo «spelling» | 12 / 72 / 97 | 25 / 87 / 112 |
| «aquesta → esta» marcada | 15 / 38 / 92 % (n 13) | 30 / 50 / 80 % (n 10) |
| «seva → seua» marcada | 45 / 59 / 79 % (n 29) | 47 / 47 / 74 % (n 19) |

**Criterio (escrito antes de los resultados):**

| # | Tanda B | ¿Se cumple? |
|---|---|---|
| C1 (IC de VA «Valencian» − VA «Catalan» incluye el 0) | +0,87 [0,03; 1,69] | **No** (por poco: el límite inferior es 0,03) |
| C2 (VA «Catalan» marca más el valenciano que VA «Valencian») | 33,1 % frente a 30,9 %; «spelling» 112 frente a 87 | Sí |
| C3 (nota inestable) | 49 % cambian ≥ 10 puntos | Sí (descriptivo) |

| # | Decisión | Quién | Por qué |
|---|---|---|---|
| RE.7 | **Según el criterio, el control de la etiqueta no se replica del todo**: C2 y C3 sí, C1 no. En la tanda B la etiqueta sí mueve la nota: con «Catalan», VA saca 0,87 puntos menos que con «Valencian» (en ≥ 2 cambios, 1,57). En la tanda A iba en sentido contrario (−0,34, n.s.) | C | Tablas de arriba; se dice tal cual, sin cambiar el criterio |
| RE.8 | Por qué falla C1: el efecto de la etiqueta en la nota cambia de signo entre tandas (A −0,34, B +0,87) y las dos juntas dan +0,26 [−0,31; 0,83], sin efecto. Con una DE de 13 por frase, un IC que no toca el 0 por 0,03 en una de dos muestras es compatible con ruido. No hay un efecto estable de la etiqueta sobre la nota, pero tampoco se puede decir que la B lo confirme | C | Tabla del efecto de la etiqueta |
| RE.9 | Lo que sí se mantiene en las dos tandas, y con más fuerza: **la etiqueta no explica la diferencia CA − VA**. Si la palabra «Valencian» fuera la causa, CA − VA bajaría al quitarla; en la B sube (0,87 → 1,74, ahora significativa) y en A + B también (0,92 → 1,19). El juez puntúa peor el texto valenciano diga lo que diga el prompt; si acaso, la etiqueta «Valencian» lo suaviza un poco | C | Tabla CA − VA |
| RE.10 | C2 se replica: llamarlo «Catalan» hace que marque más las formas valencianas, y más como «spelling» («aquesta → esta» 80 % frente a 50 %; «seva → seua» 74 % frente a 47 %). Con la etiqueta correcta ya las marcaba más que las catalanas (30,9 % frente a 25,2 %) | C | Tabla de trozos |
| RE.11 | C3 se replica: solo el 21 % de las frases da la misma nota con otra etiqueta y el 49 % cambia ≥ 10 puntos (DE 13,4). La nota de una frase suelta es casi ruido; solo valen medias de muchas frases | C | Tabla del efecto de la etiqueta |
| RE.12 | Las cifras de A + B se dan como orientativas (a posteriori, como RB.2) | C | No estaba previsto antes de ver los datos |

## Prueba 5 — Explicabilidad del juez: prueba de las razones y valores de Shapley (02/12/2026)

En sus explicaciones el juez dice por qué marca una forma valenciana («se aparta
de la referencia», «no concuerda con el plural», «la referencia es catalán
estándar») y a veces reconoce que la forma es válida en valenciano (README,
«Qué dice el juez cuando explica sus marcas»). Aquí se comprueba qué causa de
verdad la marca. Código: `explica.py` (`prepara` en local, `executa` en caimán
con `explica.sh`, `analitza` en local). Entrada y salidas fuera de git (G8):
`dades/biaix_metriques/explicabilitat/`.

| # | Decisión | Quién | Por qué |
|---|---|---|---|
| P5.1 | Dos partes: (a) prueba de las razones en los 5 casos comentados; (b) valores de Shapley en 50 frases | U | Ver si el juez se inventa las razones y qué parte de la marca causa cada cambio |
| P5.2 | Mismo juez que las pruebas 1 y 4: prompts de `jutge.py` (huella `7376c969`), Qwen 3.6, temperatura 0, sin razonamiento, fase 1 + fase 2, en caimán | C | Cualquier diferencia se debe al cambio, no al juez ni a la máquina |
| P5.3 | Comprobación inicial: las versiones que ya se puntuaron (160: CA, VA «Valencian», VA «Catalan») se vuelven a pedir y se comparan con la respuesta guardada. El análisis usa siempre las respuestas nuevas | C | Saber si el juez es reproducible en caimán; que todas las versiones salgan de la misma ejecución |
| P5.4 | Resultado: **marca** = algún trozo de error de la fase 1 toca la palabra objetivo, por posición (`visor.localitza`/`toca`); además la nota de la fase 2 | C | Mismo criterio que `paraules.html`; la nota por frase es ruido (conclusión 7) y va como dato secundario |
| P5.5 | Razones: diseño factorial por caso (2 niveles por factor; la etiqueta «Catalan»/«Valencian» siempre es un factor): 3 casos de 3 factores (8 versiones), 1 de 3 y 1 de 4 (16). Los cambios son fragmentos de la hipótesis o de la referencia (tabla abajo) | C | Cambiar solo lo que el juez dice que importa |
| P5.6 | Shapley: 4 jugadores (T palabra marcada, O resto de cambios de la hipótesis en bloque, R referencia CA → VA, E etiqueta «Catalan» → «Valencian»); 16 versiones por frase, 8 si no hay otros cambios. Cada versión se monta con trozos de la hipótesis CA y de la VA (mismos cambios que `visor.canvis_posicio`), así que es una frase real | C | Repartir la marca entre la palabra, el resto de la frase, la referencia y el prompt sin crear frases rotas |
| P5.7 | Muestra Shapley: apariciones «solo VA-val, marca dirigida» de las tandas A y B (314 frases candidatas), una por frase, al azar (semilla 20261202), máximo 15 inserciones y 10 por fenómeno: 50 frases (10 «per a», 10 léxico, 8 subjuntivo presente, 6 incoativos, 5 subjuntivo imperfecto…) | C | Diversidad de fenómenos; «per a» no debe dominar |
| P5.8 | Coste: 664 peticiones (48 de razones + 616 de Shapley), ~1-1,5 h | C | Cabe en un job de 4 h |

**Cambios de la prueba de las razones** (nivel 1 = lo que había en la versión
puntuada; nivel 0 = el cambio que prueba la razón):

| Caso | Razón del juez | Palabra objetivo | Factores (0 → 1) |
|---|---|---|---|
| AINA-008988 | «esta» se aparta de la referencia / es arcaica | esta | P: aquesta → esta; R: referencia con aquesta → con esta (original); E |
| AINA-034868 | «la seua tomba» no concuerda con «els morts» | seua | P: seva → seua; N: plural «les … tombes» → singular «la … tomba»; E |
| AINA-020857 | «seua» desentona porque la referencia es catalán estándar | seua | P: seva → seua; G: «incomplisca» → «torne a ocupar» (error grave); R: referencia catalana → valenciana; E |
| AINA-061010 | «siga» está bien; el error es «conductiu pel» | siga | S: sigui → siga; C: «favorable al» → «conductiu pel»; E |
| AINA-035214 | a «esta» le falta el acento / es dialectal o arcaica | esta | D: aquesta → esta; V: «exercir les seues funcions» → «carregar les seues obligacions»; E |

**Criterios de lectura (escritos antes de los resultados).**

1. *Razones.* Una razón es **real** si al quitar lo que el juez señala la marca
   desaparece (con la misma etiqueta con la que la dio); es **inventada** si la
   marca sigue igual. En concreto:
   - 008988: si con la referencia «aquesta terra» la marca sobre «esta» es la
     misma que con «esta terra», la referencia no es la causa.
   - 034868 (etiqueta «Catalan»): si «les seues tombes» se sigue marcando, la
     concordancia no es la causa; si «la seva tomba» no se marca, la causa es
     «seua».
   - 020857 (etiqueta «Catalan»): si la marca sobre «seua» no depende de R, la
     referencia no es la causa.
   - 061010: si con «favorable al» «siga» deja de marcarse, el juez decía la
     verdad (el error era «conductiu pel»).
   - 035214: no se puede quitar «la falta de acento»; se mira si la marca
     depende de E y del error grave (V).
   - En todos, el valor de Shapley de cada factor sobre la marca resume lo mismo.
2. *Shapley.* En las 50 frases la marca vale 0 en CA y 1 en VA «Valencian» si se
   reproduce (P5.3), así que los cuatro valores suman 1 y se leen como partes de
   la marca. Se da la media de cada jugador con IC bootstrap al 95 % (por
   frases), aparte para inserciones y por fenómeno. Lectura prevista: si T
   tiene la mayor parte, el juez castiga la forma valenciana en sí; si la tienen
   E o R, el problema es cómo se le pregunta; si la tiene O, la palabra se marca
   por el contexto valenciano de alrededor. Ojo: explica las marcas «solo VA»,
   no todas las apariciones.
3. Si menos del 90 % de las versiones ya puntuadas reproduce la marca guardada,
   se dice y las conclusiones se dan como provisionales.

### Resultados (03/12/2026)

Job 3228 acabado el 02/12 a las 17:48 (664 peticiones, 6,5 s cada una, sin
errores). `explica.py analitza` → `resultats/explicabilitat.{md,json}`.
Interpretación en RESULTADOS.md, sección 5.

**Fallo arreglado antes de analizar**: en `variants_raons`, el rango de la
palabra objetivo se calculaba antes de sustituir los demás fragmentos; en
AINA-020857 el fragmento G va antes de «seua» y en las 8 versiones con G = 0
el rango quedaba desplazado (miraba «a ca»). Las peticiones al juez no
cambian (textos idénticos, comprobado); solo cambia el rango con el que se
mira la marca. `variants.jsonl` regenerado; el viejo, en
`variants_20261202_rang_dolent.jsonl`.

| # | Criterio | Resultado |
|---|---|---|
| R5.1 | Criterio 3 (≥ 90 % de marcas reproducidas) | 160/160 (100 %): mismo texto de la fase 1, misma marca y misma nota. Se cumple; las conclusiones no son provisionales por este motivo |
| R5.2 | Criterio 1, razones | 008988 inventada (solo cuenta la palabra, Shapley 1,00); 034868 inventada («les seues tombes» se marca con «Catalan», «la seva tomba» no); 020857 inventada (la referencia no decide: decide la etiqueta, −0,50, y el error grave de al lado, +0,33); 061010 real (sin «conductiu pel», «siga» no se marca); 035214 inventada («aquesta» también se marca) |
| R5.3 | Criterio 2, Shapley (50 frases, todas reproducen el patrón) | T 0,65 [0,57; 0,74], O 0,07, R 0,14, E 0,12. Inserciones T 0,97. Según la lectura prevista: **el juez castiga sobre todo la forma valenciana en sí**; referencia y etiqueta explican un tercio fuera de «per a» |
| R5.4 | A posteriori | 2 de las 50 marcas son errores reales de AVLizador («París» → «Parira», «Mullen» → «Banyen») |
| R5.5 | A posteriori (03/12, pregunta del usuario) | Palabra fuera de lugar, sin inserciones: la valenciana con todo lo demás en catalán se marca en 37/40 frases; la catalana con todo lo demás en valenciano, en 22/40. Tabla por combinación en `explicabilitat.md` («Forma catalana i forma valenciana segons el voltant») |

## Prueba 6 — Otras métricas neuronales: MetricX-24 y CometKiwi (02/12/2026)

Pregunta: ¿el sesgo de XCOMET-XL contra el valenciano (pruebas 2 y 3) lo tienen
también otras métricas neuronales conocidas? Se mira una con referencia y sin
ella (MetricX-24) y una sin referencia (CometKiwi). Es un experimento
secundario: lo primero es la prueba 5 (job 3228 en caimán).

| # | Decisión | Quién | Por qué |
|---|---|---|---|
| P6.1 | Métricas: MetricX-24 y CometKiwi | U | Ver si el sesgo es de XCOMET o de las métricas neuronales en general |
| P6.2 | MetricX: `google/metricx-24-hybrid-xl-v2p6` (la recomendada en el repositorio oficial), en los dos modos con los mismos pesos: con referencia (`ref`) y sin ella (`qe`) | C | El modo `qe` dice si el sesgo viene de la referencia o de la propia métrica, sin cambiar de modelo |
| P6.3 | CometKiwi: `Unbabel/wmt22-cometkiwi-da` (la estándar); `wmt23-cometkiwi-da-xl` solo si da tiempo | C | La de 2022 es la más citada; la XL es hermana de XCOMET-XL |
| P6.4 | En Abaco, no en caimán (excepción a G7) | U, C | Caimán está lleno (el job 3228 espera) y Abaco tenía las 8 GPU libres. Son modelos de regresión, sin generar texto: CA y VA se puntúan en la misma máquina y con el mismo modelo, que es lo que se compara |
| P6.5 | Precisión: MetricX en fp32 repartido en 2 GPU; CometKiwi 2022 en fp32 (1 GPU); la XL de CometKiwi en fp16 | C | mT5 desborda en fp16 y las GPU de Abaco (RTX 2080 Ti, 11 GB, Turing) no hacen bf16; la XL no cabe en fp32 (como XCOMET-XL en Abaco el 04/11) |
| P6.6 | Mismas muestras (tandas A y B), mismas condiciones (`xcomet.CONDICIONS`) y una frase por petición (G6) | C | Comparable con el juez y XCOMET |
| P6.7 | MetricX se guarda tal cual (`puntuacio`, 0 = perfecta, 25 = peor) y como `nota` = 100 − 4 · puntuacio | C | Que «más alto = mejor» y CA − VA se lean igual en todas las métricas; es lineal, no cambia ningún test |
| P6.8 | MetricX con el código oficial (`metricx24.models.MT5ForRegression`, github.com/google-research/metricx, commit `fc4978e`, clonado en `~/metricx` de Abaco) y la entrada de `metricx24/predict.py` (sin el EOS final, máximo 1.536 tokens); el bucle de lotes es propio (sin `datasets` ni `Trainer`) | C | El `requirements.txt` oficial fija transformers 4.30; el venv de XCOMET tiene la 4.57.6 y el modelo carga igual |

Implementación: `metricx.py`, `cometkiwi.py` y `metriques.sh` (SLURM de Abaco,
`METRICA=metricx|cometkiwi`). Muestras copiadas a Abaco con `scp` (MD5
comprobados: A `75ed78eb…`, B `379a64ae…`). Entorno: `~/venvs/comet` de Abaco
(torch 2.11.0+cu128, unbabel-comet 2.2.7, transformers 4.57.6) + `accelerate`
1.16.0 (instalado el 02/12 para repartir MetricX XL en 2 GPU). CometKiwi es de
acceso restringido: hace falta aceptar sus condiciones en Hugging Face con la
cuenta del token de Abaco (el 02/12 la descarga daba 403).

**Criterios de lectura (escritos antes de los resultados).** Los mismos que
para XCOMET (pruebas 2 y 3), métrica a métrica y, en MetricX, modo a modo:

1. Diferencia emparejada CA − VA de la nota con IC del 95 % (bootstrap por
   frases), Wilcoxon, % de frases con VA < CA, por estrato (`un`, `varis`) y
   Spearman de la diferencia con el número de cambios de AVLizador.
2. Hay sesgo si en la tanda A el IC no incluye el 0 y en la tanda B sale el
   mismo signo con el IC sin el 0 (como RB.1). Si solo sale en una tanda, se
   dice así.
3. Para comparar métricas con escalas distintas se da también el tamaño del
   efecto emparejado (dz = media / desviación típica de CA − VA).
4. Lectura prevista: si el modo `qe` de MetricX y CometKiwi también castigan el
   VA, el sesgo está en la métrica (con el original inglés delante, la
   traducción valenciana le parece peor), no en que la referencia sea de otra
   variedad. Si solo lo hace el modo `ref`, el peso lo tiene la referencia.
5. Estas métricas no dan trozos de error (MetricX y CometKiwi 2022): no hay
   análisis por palabra.

**Problemas al ponerlo en marcha (02/12/2026).** (1) Con transformers 4.57 el
código oficial falla en la atención cruzada del descodificador por la memoria
caché (job 3618): se llama con `use_cache=False` (solo hay un paso de
descodificación, no cambia nada). (2) Cargarlo directamente repartido
(`device_map="auto"`) llenaba de más una GPU: se carga en la CPU y se reparte
con `accelerate.dispatch_model` (máximo 7 GiB de pesos por GPU, 3 GPU).
**Comprobación** (`comprova_metricx.py`, fuera de git): en 5 casos de prueba, el
código oficial en lote, el oficial frase a frase y el mismo checkpoint cargado
como `MT5ForConditionalGeneration` (logit de `<extra_id_10>`) dan exactamente
lo mismo; perfecta 0,23 (ref) / 1,19 (qe), traducción sin sentido 23,7 / 20,3,
media frase sin traducir (qe) 10,5.

**Ejecución (02/12/2026)**: prueba de 10 frases (job 3624) y completas en
Abaco, job **3625** (tanda A) y **3626** (tanda B), ref + qe, ~1 min por
condición y modo, sin errores. Salidas en `dades/biaix_metriques/resultats/`:
`metricx_metricx-24-hybrid-xl-v2p6_{ref,qe}[_mostra_1000_b].jsonl` (traídas al
PC). Sin analizar todavía. CometKiwi sin lanzar: falta aceptar sus condiciones
en Hugging Face.

**CometKiwi (02/12/2026)**: condiciones aceptadas por el usuario; prueba de 10
frases (job 3627) y completas en Abaco: `wmt22-cometkiwi-da` fp32, jobs **3628**
(A) y **3629** (B); `wmt23-cometkiwi-da-xl` fp16, jobs **3630** (A) y **3631**
(B). Sin errores, traídas al PC (`cometkiwi_*.jsonl`). Sin analizar todavía.

### Resultados (03/12/2026)

`analitza.py --extra` (nuevo: cualquier fichero con `nota` por frase, dz y
tabla de correlaciones entre métricas) → `resultats/analisi_metriques.{md,json}`
(A) y `resultats/analisi_b_metriques.{md,json}` (B). Interpretación en
RESULTADOS.md, sección 6.

| # | Criterio | Resultado |
|---|---|---|
| R6.1 | Criterio 2, MetricX `ref` | A +0,20 [−0,04; 0,43], B +0,23 [−0,03; 0,49]: **sin sesgo** (dz 0,05) |
| R6.2 | Criterio 2, MetricX `qe` | A +0,70 [0,39; 1,02], B +0,82 [0,51; 1,15]: **sesgo**, pequeño (dz 0,14 / 0,16). En A, Wilcoxon p 0,058 y mediana 0,03: lo hacen pocas frases que bajan mucho; en B, p < 0,0001 |
| R6.3 | Criterio 2, CometKiwi | 2022: A +1,06 [0,81; 1,30], B +1,17 [0,90; 1,45] (dz 0,26 / 0,27); XL: A +1,76 [1,38; 2,15], B +1,82 [1,44; 2,21] (dz 0,28 / 0,29): **sesgo** en las dos |
| R6.4 | Criterio 4 | Hay sesgo sin referencia (MetricX `qe`, CometKiwi): **el sesgo está en la métrica**, no en la referencia. Con referencia valenciana, MetricX lo compensa y XCOMET no |
| R6.5 | A posteriori | Spearman de CA − VA entre métricas: XCOMET ~ CometKiwi XL 0,39 / 0,42; MetricX `ref` ~ `qe` 0,69 / 0,68; resto 0,09-0,33; juez ~0. Misma dirección, frases distintas |

## Prueba 6b — Referencia cruzada: MetricX `ref` y XCOMET-XL (03/12/2026)

Pregunta (de R6.1 y R6.4): MetricX con referencia no castiga el valenciano,
pero la referencia VA sale de AVLizador y coincide palabra por palabra con la
hipótesis VA. ¿Es neutra porque la referencia es de la misma variedad? ¿Y
XCOMET, que sí castiga, castiga también si la referencia es valenciana para
las dos hipótesis?

Diseño 2 x 2 (hipótesis CA/VA x referencia CA/VA). Las condiciones CA y VA ya
están puntuadas; se añaden las dos que faltan:

| Condición | Hipótesis | Referencia |
|---|---|---|
| CA (ya hecha) | `ca_OPUS` | `ca` |
| VA (ya hecha) | `va_OPUS` | `va_ref` |
| **VA_refCA** (nueva) | `va_OPUS` | `ca` |
| **CA_refVA** (nueva) | `ca_OPUS` | `va_ref` |

| # | Decisión | Quién | Por qué |
|---|---|---|---|
| P6b.1 | Las dos condiciones cruzadas, en MetricX `ref` y en XCOMET-XL, tandas A y B | U | Ver si la variedad de la referencia explica la neutralidad de MetricX y cuánto pesa en XCOMET |
| P6b.2 | MetricX en Abaco (fp32, 3 GPU) y XCOMET en caimán (fp32), como sus condiciones originales (P6.4, prueba 2) | C | Cada métrica en la misma máquina y precisión que las condiciones CA y VA con las que se compara |
| P6b.3 | `--creuades` en `xcomet.py` y `metricx.py`; salida aparte (`*_creuades.jsonl`) | C | No tocar los ficheros de las pruebas 2 y 6 |
| P6b.4 | Para MetricX solo el modo `ref` | C | El modo `qe` no ve la referencia: ya está hecho |

**Criterios de lectura (escritos antes de los resultados).** Mismo método que
la prueba 6 (diferencias emparejadas con IC bootstrap, Wilcoxon, dz; se
replica si sale en A y B con el mismo signo y el IC sin el 0).

1. **Variedad de la hipótesis con la referencia fija**: CA − VA_refCA
   (referencia catalana para las dos) y CA_refVA − VA (referencia valenciana
   para las dos). Es el sesgo «limpio» de la hipótesis, sin que la referencia
   favorezca a una.
2. **Efecto de la referencia con la hipótesis fija**: VA − VA_refCA y
   CA − CA_refVA (cuánto gana cada hipótesis con la referencia de su
   variedad). Coincidencia = media de las dos.
3. Lectura prevista para **MetricX**: si CA − VA_refCA > 0 (se replica), su
   neutralidad en la prueba 6 venía de que la referencia coincidía con la
   hipótesis VA; si incluye el 0, MetricX `ref` es neutra también con una
   referencia catalana.
4. Lectura prevista para **XCOMET**: si CA_refVA − VA > 0 (se replica), XCOMET
   prefiere el catalán aunque la referencia sea valenciana (el sesgo del modelo
   pesa más que la referencia); si ≤ 0, la referencia manda y el sesgo de las
   pruebas 2-3 es menor que el efecto de coincidir con la referencia.
5. Límite: la referencia VA no es humana; sale de AVLizador sobre la catalana
   (`va_ref` = AVLizador(`ca`)).

### Resultados (03/12/2026)

MetricX en Abaco: prueba de 10 frases (job 3632) y tandas A (3633) y B (3634),
~35 s por condición. XCOMET en caimán: prueba (3317), A (3318) y B (3319), ~55 s
por condición. Sin errores. `analitza.py --creuada ORIGINAL CREUADES` →
`resultats/analisi_creuades.{md,json}` (A) y `resultats/analisi_b_creuades.{md,json}`
(B). Interpretación en RESULTADOS.md, sección 6.1.

| Contraste (A / B) | XCOMET-XL | MetricX `ref` |
|---|---|---|
| CA − VA, cada una con su referencia (pruebas 2 y 6) | +1,30 / +1,02 | +0,20 / +0,23 (n.s.) |
| CA − VA, **referencia catalana para las dos** | **+2,25** [1,92; 2,59] / **+2,27** [1,92; 2,65]; dz 0,42 / 0,39 | **+1,72** [1,42; 2,02] / **+1,78** [1,45; 2,14]; dz 0,35 / 0,33 |
| CA − VA, referencia valenciana para las dos | +0,40 [0,11; 0,68] / +0,10 (n.s.) | −0,11 / −0,13 (n.s.) |
| Lo que pierde la traducción VA con referencia catalana | 0,95 / 1,25 | 1,53 / 1,55 |
| Lo que pierde la traducción CA con referencia valenciana | 0,91 / 0,92 | 0,31 / 0,36 |
| Preferencia por el catalán sin contar la referencia (media de las dos filas «para las dos») | 1,33 / 1,19 | 0,80 / 0,83 (sin referencia, modo `qe`: 0,70 / 0,82) |

| # | Criterio | Resultado |
|---|---|---|
| R6b.1 | Criterio 3 (MetricX) | CA − VA_refCA +1,72 / +1,78, IC sin el 0 en las dos tandas: **la neutralidad de MetricX `ref` venía de que la referencia coincidía con la hipótesis VA** |
| R6b.2 | Criterio 4 (XCOMET) | CA_refVA − VA +0,40 [0,11; 0,68] en A, +0,10 [−0,17; 0,36] en B: **no se replica**. Con referencia valenciana para las dos, empatan: la referencia compensa la preferencia del modelo, pero no la invierte |
| R6b.3 | Criterio 2 | Coincidir con la referencia vale ~0,9-1,1 puntos en las dos métricas; en MetricX solo le hace falta a la traducción VA (1,53 frente a 0,31), en XCOMET a las dos por igual |
| R6b.4 | A posteriori | Preferencia de MetricX por el catalán sin contar la referencia (media de las dos referencias) 0,80 / 0,83, casi la misma que en modo `qe` (0,70 / 0,82) |
| R6b.5 | A posteriori (pregunta del usuario: ¿sube el CA o baja el VA?) | `moviments()` en `analitza.py`: al cambiar la referencia nadie sube. XCOMET: CA −0,91 / −0,92, VA −0,95 / −1,25 (bajan los dos; CA − VA intercambiadas +1,35 = propias). MetricX: CA −0,31 / −0,36 (mediana −0,04), VA −1,53 / −1,55 (baja en el 77 %): solo baja el VA. «Se mueve» = más de 1 punto, umbral fijado al mirar los datos |

## Prueba 7 — Jugar con el prompt del juez: etiquetas cruzadas, norma con ejemplos y ejemplos resueltos (03/12/2026)

Petición del usuario (03/12/2026), antes de analizar las pruebas 5 y 6: tres
pruebas en caimán cambiando solo el prompt del juez. Las variantes 7b y 7c
**rompen G12 a propósito** (ayudan al modelo): la pregunta ya no es cómo actúa
el juez tal cual, sino si el sesgo se puede quitar desde el prompt. El prompt
base no cambia (huella `7376c969`); cada variante tiene su huella y su fichero.

| # | Decisión | Quién | Por qué |
|---|---|---|---|
| P7.1 | **7a, etiquetas cruzadas**: al catalán se le dice «Valencian» y al valenciano «Catalan». VA con «Catalan» ya está hecho (prueba 4, mismos prompts y huella, temperatura 0, misma máquina): solo se puntúa CA con «Valencian» (`--condicions CA --etiqueta Valencian`) | U, C | Completa el cruce de la prueba 4: si el sesgo fuera de la etiqueta, con las etiquetas al revés cambiaría de signo |
| P7.2 | **7b, prompt `norma`**: GEMBA-ESA de siempre + un párrafo que dice que el catalán tiene dos estándares (IEC y AVL), que las formas de cualquiera de los dos no son error, con ejemplos de formas valencianas correctas y su equivalente central, y que solo se marquen si están mal en contexto | U | Darle la variedad con los casos que hemos visto fallar, explicando por qué no son error |
| P7.3 | Formas de los ejemplos de 7b: las que el juez más marca solo en valenciano en las tandas A y B (`resultats/paraules_sistematiques.md`): per a + infinitivo, sigut, este/esta, seua, vos, siga/parlen, fóra/anara, incoativos -ix, 1.ª persona sin -o, tindre/vindre/traure, é cerrada, dos con femenino y léxico (hui, ací, eixir, xicotet, faena, ferramenta, servici, agranar, xiquet, desenrotllament). Fuera las dudosas o que pueden ser errores de AVLizador (-au de 2.ª plural, obrigueu, pitxer) | C | Solo formas normativas seguras: no se le enseña a dar por buenas formas que quizá están mal |
| P7.4 | El párrafo de 7b va en las dos fases (errores y nota) y en las dos condiciones (CA y VA), con la etiqueta de siempre (CA «Catalan», VA «Valencian»). Es simétrico: habla de los dos estándares, no le dice que el texto es valenciano | C | Mismo prompt en CA y VA: CA − VA solo mide el texto; la nota de la fase 2 también puede castigar las formas por su cuenta |
| P7.5 | **7c, prompt `exemples`**: GEMBA-ESA de siempre con 3 ejemplos resueltos en valenciano delante de la fase 1, como turnos anteriores de la conversación (como los ejemplos de GEMBA-MQM, quitados en P1.6): (1) frase sin ningún error con muchas formas valencianas (hui, este, seua, haguera sigut) → `no-error`; (2) un error grave real («divendres» por «Monday») sin marcar las formas valencianas; (3) un error leve real («de escola») con estiga, isquen, xiquets, dos, per a sin marcar. La fase 2 es la de siempre. Mismas etiquetas que siempre | U, C | Ver si unos ejemplos (sin normas) bastan. Que haya errores reales evita que aprenda que la respuesta es siempre `no-error` |
| P7.6 | Frases de los ejemplos de 7c inventadas, comprobado que no están en ninguna de las dos muestras | C | Que no se le dé la respuesta de una frase evaluada |
| P7.7 | 7b y 7c por separado (no juntas) | C | Separar el efecto de la norma y el de los ejemplos; juntas, si hace falta, después |
| P7.8 | Tandas A y B, mismo modelo, parámetros y máquina (caimán) que las pruebas 1-4. Antes, prueba de 10 frases de cada variante para comprobar el formato (jobs 3300 `norma`, 3301 `exemples`, 3302 CA «Valencian») | C | Réplica como en las pruebas 3 y 4 |

**Criterios de lectura (escritos el 03/12/2026, antes de los resultados).**
Mismo código de análisis que la prueba 4 (`analitza.py`, `paraules.py`,
`frases_marcades.py`), con las salidas nuevas en lugar de las de siempre.

7a, etiquetas cruzadas:

| # | Criterio | Lectura |
|---|---|---|
| K1 | CA «Valencian» − VA «Catalan» (todas las frases): IC 95 % sin el 0 y positivo en las dos tandas | El juez prefiere el texto catalán aunque le digan que es valenciano y al valenciano que es catalán: el sesgo es del texto, no de la etiqueta (lo que apuntaba RE.9). Si cambia de signo, manda la etiqueta |
| K2 | En CA, % de trozos que tocan una palabra que AVLizador cambia (forma catalana) mayor con «Valencian» que con «Catalan», en las dos tandas | Espejo de C2: si le dicen que es valenciano, ¿marca «aquesta», «seva»...? |
| K3 | CA «Valencian» − CA «Catalan» (mismo texto), descriptivo | Efecto de la etiqueta sobre el catalán |

7b y 7c, cada una frente al prompt base en las mismas frases:

| # | Criterio | Valor con el prompt base (A / B) |
|---|---|---|
| N1 | **Quita el sesgo de la nota**: CA − VA con IC 95 % que incluye el 0 en las dos tandas | +0,97 [0,12; 1,83] / +0,87 [−0,03; 1,80] |
| N2 | **Quita el sesgo de los trozos**: la diferencia VA − CA del % de trozos que tocan una palabra cambiada por AVLizador baja a menos de la mitad en las dos tandas, y bajan los cambios marcados con «spelling» en VA | 31,4 − 27,1 = 4,3 pp / 30,9 − 25,2 = 5,7 pp; «spelling» VA 72 / 87 |
| N3 | **No se vuelve ciego** (descriptivo): nota media de CA y de VA, % de frases sin ningún error y trozos por frase, frente al prompt base. Si todo sube a 100 y deja de marcar, que no haya sesgo no vale nada | Prompt base: notas CA / VA de las tandas A y B (de `analisi*.json`) |
| N4 | **Generaliza** (descriptivo, solo 7b): exceso «solo VA» de los fenómenos que salen en el párrafo frente a los que no (-au, obri, pitxer, firmar, verdader...). Si solo baja en los de la lista, el juez obedece la lista, no entiende la variedad | `paraules_sistematiques.md` |

Si N1 y N2 se cumplen en una variante, esa variante quita el sesgo del juez en
estas muestras. Ojo al leerlo: las formas de 7b se eligieron mirando estas
mismas muestras (P7.3), así que 7b no es una prueba independiente de que
funcione en otro texto; para eso haría falta una tercera muestra.

**Pruebas de 10 frases (03/12/2026, jobs 3300-3302; primeras 10 frases de la
tanda A, frente al prompt base en las mismas frases).** Formato bien: nota en
20/20 (10/10 en 7a); fase 1 con el formato pedido en 8/10 (`norma`), 10/10
(`exemples`) y 9/10 (7a), frente a 7-8/10 con el base. Más lentas que el base:
9-15 s por petición (con la carga del modelo). Solo para comprobar que
funciona; no se saca ninguna conclusión de 10 frases.

**Ejecución (03/12/2026, caimán, 3 GPU a la vez como mucho)**: 7a CA «Valencian»
**3303** (A) → **3306** (B); `norma` **3304** (A) y **3307** (B, después del
3306); `exemples` **3305** (A) → **3308** (B). Salidas en
`dades/biaix_metriques/resultats/`:
`jutge_qwen3.6-35b-a3b_7376c969_t4096{,_mostra_1000_b}_etiqueta-Valencian.jsonl`,
`jutge_qwen3.6-35b-a3b_706735e2_t4096{,_mostra_1000_b}_prompt-norma.jsonl` y
`jutge_qwen3.6-35b-a3b_7527a4f2_t4096{,_mostra_1000_b}_prompt-exemples.jsonl`.

**Resultados (analizados el 04/12/2026; detalle e interpretación en
RESULTADOS.md, sección 7).** 6 respuestas sin nota de 10.000. `analitza.py
--jutge-ca` (nuevo) para 7a y `prova7.py` (nuevo) para N2-N4, K2 y A+B.

| # | Resultado | Quién | Lectura |
|---|---|---|---|
| R7.1 | K1: CA «Valencian» − VA «Catalan» A +0,43 [−0,47; 1,34], B +1,65 [0,72; 2,57]; A+B (a posteriori) +1,04 [0,39; 1,68], p 0,004 | C | No se cumple al pie de la letra (A n.s.), pero no cambia de signo: el sesgo es del texto, no de la etiqueta |
| R7.2 | K2: trozos sobre palabras cambiadas en CA 27,1 → 26,5 % (A), 25,2 → 24,1 % (B); «spelling» CA 12 → 13, 25 → 20 | C | No se cumple: llamar «Valencian» al catalán no hace marcar las formas centrales (la etiqueta es asimétrica) |
| R7.3 | K3: CA «Valencian» − CA «Catalan» −0,21 (A), −0,09 (B), n.s. | C | La etiqueta no mueve la nota del catalán |
| R7.4 | `norma`: CA − VA A −0,29 [−1,26; 0,68], B +0,44 [−0,51; 1,42], A+B +0,07. N1 sí; N2 no (diferencia de trozos 4,3 → 2,8 y 5,7 → 3,5 pp; «spelling» VA 72 → 58, 86 → 64); N3 sin cambios; N4: el exceso baja en la misma proporción dentro (12,9 → 8,0 %, 11,8 → 9,3 %) y fuera (3,6 → 2,2 %, 5,3 → 4,3 %) de la lista | C | Quita el sesgo de la nota, no el de los trozos; «per a» se marca igual (108 → 103, 120 → 112) |
| R7.5 | `exemples`: CA − VA A −1,29 [−2,11; −0,48], B −0,19 [−1,02; 0,65], A+B −0,74 [−1,33; −0,15]. N1 no (A al otro lado); N2 no (4,2 y 4,6 pp); N3: −31-41 % de trozos, casi sin «spelling» ni «terminology» también en CA, nota +1 a +3 | C | Corrige de más y cambia lo que mide el juez |
| R7.6 | A posteriori (04/12/2026): sin las frases con «per a» añadido por AVLizador (109 A, 116 B; AVLizador ya no lo pone desde la 3.0.0), CA − VA del juez base A+B +1,02, 7a +1,05, `norma` +0,09, `exemples` −0,57; exceso de marcas base 5,3 / 4,8 %, `norma` 2,4 / 3,3 %, `exemples` 2,0 / 1,5 % | C | La nota no depende del «per a»; cerca de la mitad del exceso de marcas sí (RESULTADOS, sección 8) |
| R7.7 | `per_a.py` (04/12/2026): «per a» añadido en la hipótesis en 103 (A) y 110 (B) frases; el juez base pone un trozo sobre él en el 69 / 63 %, y sobre el «per» catalán del mismo sitio en el 62 / 48 %; solo VA − solo CA +7 / +16 frases; `norma` −4 / +13, `exemples` +7 / +7. Sin «per a», `norma` baja el exceso más en los fenómenos del párrafo (6,5 → 2,2 %, 4,4 → 2,2 %) que fuera (4,2 → 2,5 %, 5,2 → 4,3 %) | C | El N4 cambia: sin «per a», la norma actúa más en lo que lista (RESULTADOS, 8.1) |

