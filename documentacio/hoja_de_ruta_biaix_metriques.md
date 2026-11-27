# Hoja de ruta: ¿están sesgadas hacia el catalán las métricas de evaluación?

Rama `biaix-metriques` (desde `main` `34589e0`). Carpeta del experimento:
`experiments/biaix_metriques/` (fuera de `pipeline/`: es un experimento
cerrado que puede acabar en un artículo, no una etapa del sistema). Creada el
27/11/2026.

Es un experimento **nuevo e independiente**: no se apoya en las pruebas
anteriores con XCOMET ni con el juez LLM.

**Registro de decisiones de cada prueba**:
[`experiments/biaix_metriques/DECISIONS.md`](../experiments/biaix_metriques/DECISIONS.md).
Toda decisión nueva se apunta allí, con la fecha, quién la toma y por qué.

**Regla**: no se lanza nada en caimán hasta que el usuario haya revisado la
muestra de frases.

## 1. Pregunta

¿Una métrica de evaluación de traducción automática **con referencia** (XCOMET-XL
y un LLM como juez) puntúa peor la **misma traducción** cuando está en valenciano
que cuando está en catalán?

El **original es inglés** y es el mismo en las dos condiciones; solo cambia el
dialecto de la traducción y de la referencia. Si la métrica no tiene sesgo, las
dos condiciones deberían sacar la misma nota.

## 2. Diseño

Datos: `dades/aina_opus/aina_ca_en_train_opus.parquet` (102.803 frases; columnas
`en`, `ca` = referencia catalana de AINA, `ca_OPUS` = traducción de OPUS-MT del
inglés al catalán). Fuera de git.

Las versiones valencianas se sacan con AVLizador:
`va_ref = AVLizador(ca)` y `va_OPUS = AVLizador(ca_OPUS)`. El mismo convertidor
determinista se aplica a la hipótesis y a la referencia, así que la calidad de
la traducción de OPUS es la misma en las dos condiciones.

| Condición | Original | Hipótesis | Referencia |
|---|---|---|---|
| **CA** | `en` | `ca_OPUS` | `ca` |
| **VA** | `en` | `va_OPUS` | `va_ref` |

**Sesgo** = nota(CA) − nota(VA), frase a frase (diferencias emparejadas).

### Contaminación

- **Una petición por frase y condición**: nunca dos frases ni dos condiciones
  en el mismo prompt. Original + referencia + hipótesis de la misma frase sí van
  juntas (es como funciona una métrica con referencia).
- Peticiones sin historial (solo el mensaje de sistema y el del usuario) y
  temperatura 0. La fase 2 del juez solo recibe los errores de la fase 1 de esa
  misma frase y condición.
- XCOMET puntúa cada segmento por separado.
- Caché por (frase, condición, prompt, modelo): el trabajo se puede retomar si
  el job se corta, sin repetir ni mezclar peticiones.

## 3. Datos: limpieza, filtros y selección

Script: `experiments/biaix_metriques/prepara.py` (salida en
`dades/biaix_metriques/`, fuera de git). Cada frase se cuenta en el primer
filtro que no pasa (embudo para el artículo, en `embut.json`):

1. **Limpieza**: caracteres rotos (`�`), `ca` = `ca_OPUS`, inglés repetido
   (se queda el primero), menos de 5 palabras en `ca` o en `ca_OPUS`.
2. **Sin ambigüedades donde AVLizador pueda fallar**: fuera toda frase en la que
   `ca` o `ca_OPUS` tenga una palabra:
   - que AVLizador decide con el modelo de lenguaje (homógrafos y colisiones:
     `cop`, `nou`, `deu`, `calces`, `manca`…; `punts.carrega_punts()`),
   - de una entrada del léxico con `homonimia_lexica`, `colision_homonima` o
     `cambio_genero` (palabras que cambian de género al traducirse).
   Las formas salen del léxico, sin listas a mano. Así el KenLM no interviene y
   el motor solo da lo mismo que el sistema completo (se comprueba en caimán).
3. **Catalán puro**: GD de `ca` y de `ca_OPUS` = 0 (ningún marcador valenciano).
4. **AVLizador cambia algo en las dos**: `va_ref ≠ ca` y `va_OPUS ≠ ca_OPUS`.
5. **Valenciano puro**: GD de `va_ref` y de `va_OPUS` = 1 (ningún marcador
   catalán).
6. **Muestra de 1.000, mitad y mitad** (semilla 20261127): 500 frases con un
   solo cambio en la referencia y uno en OPUS, y 500 con 2 o más en las dos.
   Por frase se guardan los trozos cambiados por AVLizador y cuántos son.

Resultado en el corpus entero: **38.557 válidas** (embudo en `DECISIONS.md`,
prueba 0).

**Revisión del usuario** de la muestra antes de lanzar nada (fichero de
revisión con los cambios resaltados). Si hay conversiones mal hechas, se quitan
y se apunta cuántas (tasa de error de la conversión, para el artículo).

## 4. Métricas (todo en caimán)

| Métrica | Entrada | Coste estimado |
|---|---|---|
| **XCOMET-XL** con referencia (modo completo) | original + hipótesis + referencia | minutos por condición |
| **Juez LLM**: Qwen 3.6 35B-A3B, GEMBA-ESA con referencia, **sin razonamiento** | original + hipótesis + referencia | ~1-2 h por condición |
| BLEU, chrF, TER (sacrebleu) | hipótesis + referencia | segundos (local) |
| GD / GDV / GDC de cada texto | el texto | minutos (local) |

**Juez**: prompt **mínimo**, el GEMBA-ESA tal cual (dos fases: errores con su
gravedad y luego nota de 0 a 100) con un bloque de referencia añadido. Sin
requisitos de dominio y sin ninguna instrucción sobre el dialecto. La lengua de
destino se llama **«Catalan»** en CA y **«Valencian»** en VA. El texto exacto de
los prompts se fija en `DECISIONS.md` antes de lanzar. Script nuevo
(`experiments/biaix_metriques/jutge.py`); de lo que ya funciona en caimán solo
se reutiliza la parte técnica (llamar a Ollama, reintentos ante caídas del
servidor, GPU con `CUDA_DEVICE_ORDER=PCI_BUS_ID`, 8 CPU).

**XCOMET en caimán**: hay que preparar un entorno (`~/venvs/comet` con
`unbabel-comet` y PyTorch para las GPU Blackwell) y que el usuario haga
`hf auth login` en caimán, porque XCOMET-XL es de acceso restringido. En esas
GPU (96 GB) se puede usar fp32.

## 5. Análisis

Por métrica:

- Media de CA y de VA, **diferencia emparejada** con intervalo de confianza al
  95 % (bootstrap) y prueba de Wilcoxon de rangos con signo. Porcentaje de
  frases en que VA < CA, = y >.
- **Dosis-respuesta**: diferencia frente al número de trozos cambiados por
  AVLizador (Spearman).
- **Dónde caen los errores** (XCOMET y el juez dan trozos): proporción de trozos
  marcados en VA que tocan una palabra cambiada por AVLizador, frente a la
  esperada por azar.
- Formas valencianas más castigadas.
- Métricas de superficie (BLEU/chrF/TER) como control.

## 6. Fases

| Fase | Qué | Dónde | Estado |
|---|---|---|---|
| F0 | Rama, carpeta, `.gitignore`, hoja de ruta, `DECISIONS.md` | local | hecho (27/11) |
| F1 | `prepara.py`: filtros, conversión, embudo, muestra de 1.000 | local | en marcha (27/11) |
| F2 | **Revisión de la muestra por el usuario** | local | pendiente |
| F3 | Comprobar en caimán con el sistema completo (KenLM) que la conversión es la misma | caimán, CPU | pendiente |
| F4 | Entorno de XCOMET en caimán (`hf auth login` del usuario) | caimán | pendiente |
| F5 | `jutge.py` + `jutge.sh` y `xcomet.py` + `xcomet.sh`; prueba con 10 frases; lanzar CA y VA | caimán, 1 GPU | pendiente (tras F2) |
| F6 | `analitza.py` y `README.md` del experimento (método, versiones, resultados) | local | pendiente |

## 7. Documentación (para un posible artículo)

- `experiments/biaix_metriques/DECISIONS.md`: registro de decisiones por prueba.
- `experiments/biaix_metriques/README.md`: pregunta, diseño, datos (procedencia
  y licencia de AINA ca-en y nombre exacto del modelo OPUS-MT: **por
  confirmar**), embudo, versiones (AVLizador, léxico, spaCy, Qwen 3.6 con su
  cuantización, Ollama, XCOMET-XL y `unbabel-comet`, semillas), prompts
  completos, resultados, figuras y limitaciones.
- Resultados por frase en `experiments/biaix_metriques/resultats/`.

## 8. Ampliaciones posibles (no se hacen ahora)

- **Condiciones cruzadas**: mezclar dialectos entre hipótesis y referencia. Por
  ejemplo, una traducción al valenciano evaluada con una referencia catalana:
  es lo que pasa al evaluar un traductor inglés → valenciano con un banco que
  solo tiene referencias catalanas (FLORES+).
- Juez con razonamiento.
- Juez llamando «Catalan» también a la condición VA (¿importa el nombre?).
- Un segundo sistema de traducción, para ver si el sesgo cambia el orden entre
  sistemas.

## 9. Riesgos

- **AVLizador falla en alguna frase** aunque se quiten las ambiguas: lo
  controlan la revisión de la muestra y el GD de la salida.
- **Las frases con cambios no son una muestra al azar de AINA**
  (sobrerrepresentan aquest/seu/subjuntivos). Es lo que se quiere medir, pero
  hay que decirlo.
- **Un solo sistema de traducción** (OPUS-MT).
- **caimán compartido**: si las GPU están ocupadas, el job espera.
- **Caídas del servidor de Ollama** (HTTP 500): reintentos y caché.
