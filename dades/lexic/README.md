# Diccionarios del proyecto (fuente única)

Los diccionarios de los que salen el traductor y el Grado Dialectal. Es
la **única fuente**: desde el 30/10/2026 viven aquí (antes en
`pipeline/02_regles_dialectals/lexic/diccionarios/`).

| Fichero | Qué contiene |
|---|---|
| `lexico_general.json` | Léxico general catalán ↔ valenciano con categoría gramatical, forma canónica, colisiones y homógrafos (`canonica`, `problema`, `id_colision`, `forma_problematica`, `lemas`); incluye numerales, demostrativos y posesivos |
| `conjugaciones_general.json` | Formas verbales catalán ↔ valenciano por persona, tiempo y modo (`morfologia`) |
| `verbos_diferentes_conjugados.json` | Verbos con raíz distinta en cada variedad (conjugados) |
| `catalan_sin_top_loc_prefijos_participios.txt` | Diccionario morfológico catalán (`forma:lema<cat><género><número>`, sin topónimos, locuciones ni prefijos), para la regla de cambio de género: pasa adjetivos y participios al otro género (`rules/cat_val/concordanca_genere_sn.py`) |
| `Funcionamiento listas de palabras.pdf` | Guía del proveedor: qué significa cada campo |

## Filas que no vienen del proveedor

En `conjugaciones_general.json`, además de las filas del proveedor (id
numérico), hay dos bloques nuestros:

| Id | Qué son |
|---|---|
| `LIMPIO_*` | El antiguo `conjugaciones_limpio.json` del equipo, fusionado el 19/10/2026. El 30/11/2026 se quitaron 113 que repetían una fila del proveedor en verbos incoativos. |
| `INCOATIU_*` | Incoativos sacados de Apertium (30/11/2026): las formas -ix que el proveedor no lista ("serveix" → "servix") y 9 verbos que faltaban. Ver `documentacio/incoatius_lexic_apertium.md`. |

## Cómo se cambian

1. Se editan **solo** estos ficheros (nunca las copias del paquete).
2. `python scripts/sync_data.py` copia y fusiona los datos en
   `src/avlizador/traductor_cat_val/data/` (`lexic_general.json`,
   `conjugacions_dialectals.json` y una copia literal de
   `catalan_sin_top_loc_prefijos_participios.txt`, lo que lee el paquete
   instalado);
   `python scripts/sync_data.py --check` tiene que decir "Tot sincronitzat".
3. `pytest` y `avlizador avalua --benchmarks manual` para ver que no hay
   regresiones.

Ningún cambio en estos ficheros sin permiso explícito del responsable
del proyecto, caso a caso.
