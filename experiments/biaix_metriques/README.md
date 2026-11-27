# ¿Están sesgadas hacia el catalán las métricas de evaluación?

Experimento independiente de AVLizador (rama `biaix-metriques`, desde el
27/11/2026). Plan: [`documentacio/hoja_de_ruta_biaix_metriques.md`](../../documentacio/hoja_de_ruta_biaix_metriques.md).
Registro de cada decisión: [`DECISIONS.md`](DECISIONS.md). Este README explica
el método y, al final, recogerá los resultados.

## 1. Pregunta y diseño

¿Una métrica de evaluación de traducción automática con referencia puntúa
peor la **misma traducción** cuando está en valenciano que cuando está en
catalán?

Datos: 1.000 frases del corpus AINA inglés–catalán, cada una con su
traducción automática al catalán hecha con OPUS-MT. Las versiones
valencianas se sacan con AVLizador, el mismo convertidor para la traducción
y para la referencia (preparación y filtros: `DECISIONS.md`, prueba 0).

### Las dos condiciones

Cada frase se evalúa dos veces, una en cada **condición**. Lo único que
cambia entre las dos es el dialecto de la traducción y de la referencia; el
original inglés es el mismo:

| Condición | Original | Traducción evaluada | Referencia humana | Nombre de la lengua en el juez |
|---|---|---|---|---|
| **CA** (catalán) | inglés | la de OPUS-MT, en catalán | la de AINA, en catalán | «Catalan» |
| **VA** (valenciano) | inglés | la de OPUS-MT pasada por AVLizador | la de AINA pasada por AVLizador | «Valencian» |

Ejemplo (AINA-000113):

| | |
|---|---|
| Original | Don't peek at her and die. |
| CA: traducción / referencia | No la miris i mori. / No la miris i moris. |
| VA: traducción / referencia | No la mires i muira. / No la mires i muires. |

Como la traducción es la misma (solo cambia el dialecto), una métrica sin
sesgo debería dar la misma nota en las dos condiciones. **Sesgo = nota(CA) −
nota(VA)**, frase a frase.

Cada evaluación es una petición aparte: nunca van dos frases ni dos
condiciones en la misma petición.

## 2. El juez LLM: GEMBA-ESA

### Qué es

**ESA** (*Error Span Annotation*) es el protocolo de evaluación humana que
presentaron Kocmi et al. (2024) y que el WMT24 adoptó para su evaluación
humana de la tarea general de traducción (Kocmi et al., 2024b). El evaluador
hace dos cosas, en este orden:

1. marca en la traducción los trozos con error y la gravedad de cada uno
   (*minor* o *major*), como en MQM;
2. pone una nota global de 0 a 100, como en la evaluación directa (DA).

Según sus autores, junta la nota continua de DA con el marcado de errores de
MQM y sale más barato y rápido que MQM, con una calidad parecida y sin
necesitar expertos en MQM.

**GEMBA-ESA** es la versión de ESA con un modelo de lenguaje como evaluador,
del mismo grupo de Microsoft (repositorio `MicrosoftTranslator/GEMBA`, que
sigue a GEMBA-MQM: Kocmi y Federmann, 2023). Es el juez LLM que usó el WMT25
en su clasificación automática preliminar de los sistemas de la tarea general
(Kocmi et al., 2025), con dos modelos como jueces (GPT-4.1 y Command A). Los
resultados del WMT25 indican que los evaluadores basados en LLM encabezan ya
las clasificaciones de sistemas (Kocmi et al., 2025b).

### Las dos fases

Igual que en ESA, la nota se saca en **dos peticiones separadas** al modelo:

**Fase 1: buscar los errores.** Al modelo se le da:

- la frase original en inglés;
- la referencia humana (en catalán en la condición CA, en valenciano en la VA);
- la traducción que se evalúa (la de OPUS-MT, en catalán o pasada por
  AVLizador).

Se le pide que marque los errores de la traducción: para cada uno, el trozo
exacto, el tipo (de sentido, gramática, ortografía, estilo…) y si es grave
(*major*) o leve (*minor*). Por ejemplo:

```
Major:
accuracy/mistranslation - "s'alci"
Minor:
fluency/spelling - "muira"
```

**Fase 2: poner la nota.** Es una petición nueva e independiente, sin memoria
de la anterior. Se le vuelven a dar el original, la referencia y la
traducción, más la lista de errores que él mismo escribió en la fase 1 (tal
cual, sin retocar), y se le pide una nota de 0 a 100. La escala tiene puntos
fijos: 0 = no conserva nada del sentido, 33 = conserva algo, 66 = conserva casi
todo con pocos errores de gramática, 100 = sentido y gramática perfectos.

### Por qué en dos fases

- Es el diseño de ESA: la nota global se pone **después** de haber marcado los
  errores, así que se apoya en los errores que el evaluador ha visto. GEMBA-ESA
  lo traslada tal cual al modelo de lenguaje.
- Es el método de juez LLM que ha usado el propio WMT para clasificar sistemas
  (WMT25): usar el método de referencia del campo hace que el resultado diga
  algo sobre cómo se evalúa de verdad, no sobre un prompt hecho a medida.

### Por qué nos sirven las dos fases

- **La nota (fase 2) es la métrica**: se compara la de CA con la de VA en cada
  frase.
- **Los errores marcados (fase 1) dicen dónde castiga.** Si en VA marca como
  error justo las palabras que ha cambiado AVLizador («muires», «siga»,
  «este»), eso es el sesgo hacia el catalán visto directamente, y se puede
  contar: qué parte de los trozos marcados en VA toca una palabra cambiada por
  AVLizador, frente a lo esperable por azar.

### Qué cambiamos respecto al GEMBA-ESA original, y por qué

El experimento mide cómo se comporta el método **tal cual** ante la
diferencia dialectal, así que el prompt es mínimo y no ayuda al modelo
(`DECISIONS.md`, G12). Solo hay tres cambios:

1. **Se añade la referencia humana.** El GEMBA-ESA del WMT25 se usó **sin
   referencia** (estimación de la calidad); aquí se evalúa **con referencia**,
   que es la pregunta del experimento. Se añade con el mismo texto que usa
   GEMBA en sus prompts con referencia (GEMBA-DA_ref, GEMBA-SQM_ref:
   «`{lengua} human reference:`»). El informe de métricas del WMT26 (Lavie et
   al., 2026) señala que lo que aporta la referencia a un juez LLM depende de
   dónde sale la referencia y del modelo evaluador: es justo lo que este
   experimento pone a prueba con referencias en dos dialectos.
2. **Sin los tres ejemplos del original** (inglés → alemán, inglés → checo,
   chino → inglés), que no llevan referencia. En su lugar, una línea que solo
   da el formato de la respuesta, sin nada sobre la calidad ni el dialecto.
3. **Sin requisitos de dominio** ni instrucciones sobre el dialecto.

El texto exacto de los dos prompts está en `DECISIONS.md` (prueba 1) y en
`jutge.py`.

### Detalles de la ejecución

- Modelo: Qwen 3.6 35B-A3B (cuantizado Q4_K_M) con Ollama 0.33.3, en caimán,
  temperatura 0, **sin razonamiento**.
- El modelo, sin razonamiento, no contesta solo con el número en la fase 2:
  primero explica por escrito y termina con «Score: N». En la primera prueba
  el límite de 256 tokens cortaba la respuesta antes de la nota y la lectura
  cogía un número de la explicación; en la segunda, con 2.048, se cortó 1 de
  20. Ahora el límite es de **4.096 tokens** por fase (en la tercera prueba
  ninguna respuesta se cortó; la más larga, 2.379 tokens) y la nota es el
  número que da en la última línea. Al modelo no se le pide nada distinto:
  solo se le deja espacio para terminar. Las respuestas completas se guardan,
  y en el análisis la nota se vuelve a leer de ellas.
- Una respuesta que no sigue el formato o que se corta no se repite ni se
  corrige: se guarda tal cual y cuenta como fallo de formato (también es un
  resultado).
- El orden de las dos condiciones (CA primero o VA primero) se sortea en cada
  frase.

## 3. XCOMET-XL

Métrica entrenada de Unbabel, con referencia (original + traducción +
referencia), en caimán y en fp32. Da una nota de 0 a 1 (aquí × 100) y los
trozos de error con su gravedad, que se analizan igual que los del juez.

## 4. Resultados

*(pendiente)*

## Referencias

- Kocmi, T. y Federmann, C. (2023). GEMBA-MQM: Detecting Translation Quality
  Error Spans with GPT-4. *WMT 2023*, 768–775.
  https://aclanthology.org/2023.wmt-1.64
- Kocmi, T., Zouhar, V. et al. (2024). Error Span Annotation: A Balanced
  Approach for Human Evaluation of Machine Translation. *WMT 2024*,
  1440–1453. https://aclanthology.org/2024.wmt-1.131
- Kocmi, T. et al. (2024b). Findings of the WMT24 General Machine Translation
  Shared Task: The LLM Era Is Here but MT Is Not Solved Yet. *WMT 2024*.
  https://aclanthology.org/2024.wmt-1.1
- Kocmi, T. et al. (2025). Preliminary Ranking of WMT25 General Machine
  Translation Systems. arXiv:2508.14909. https://arxiv.org/abs/2508.14909
- Kocmi, T. et al. (2025b). Findings of the WMT25 General Machine Translation
  Shared Task. *WMT 2025*. https://aclanthology.org/2025.wmt-1.2
- Lavie, A. et al. (2026). Findings of the WMT26 Shared Task on Automated
  Translation Quality Evaluation Systems: Compact Open Models are Competitive
  Quality Evaluators. *WMT 2026*, 924–1023.
  https://aclanthology.org/2026.wmt-main.49
- Repositorio de GEMBA (prompts de GEMBA-ESA, GEMBA-DA_ref, GEMBA-SQM_ref):
  https://github.com/MicrosoftTranslator/GEMBA (`gemba/gemba_esa.py`,
  `gemba/prompt.py`, leído el 27/11/2026).

**Por comprobar antes del artículo**: autores completos y páginas de las
referencias de 2024b, 2025 y 2025b; que el WMT25 usó GEMBA-ESA en sus dos fases
tal como está en el repositorio.
