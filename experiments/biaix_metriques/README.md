# ¿Están sesgadas hacia el catalán las métricas de evaluación?

Experimento independiente de AVLizador (rama `biaix-metriques`, desde el
27/11/2026). Plan: [`documentacio/hoja_de_ruta_biaix_metriques.md`](../../documentacio/hoja_de_ruta_biaix_metriques.md).
Registro de cada decisión: [`DECISIONS.md`](DECISIONS.md). Resultados e
interpretación de todo el proceso, con el estado actual de las conclusiones:
[`RESULTADOS.md`](RESULTADOS.md). Este README explica el método y, al final,
recoge los resultados.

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

### Tanda A (1.000 frases; analizada el 30/11/2026)

Informe completo: [`resultats/analisi.md`](resultats/analisi.md). Visor frase a
frase (privado; datos fuera de git): `visor.py` + `visor.html`.

**Control de superficie.** BLEU 38,43 (CA) / 38,37 (VA), chrF 63,06 / 62,98,
TER 46,20 / 46,42. AVLizador no cambia la distancia entre la traducción y la
referencia: la diferencia que aparezca la pone la métrica.

**XCOMET-XL** (CA − VA positivo = puntúa peor el valenciano):

| Grupo | CA − VA | IC 95 % | Wilcoxon p | VA < CA |
|---|---|---|---|---|
| Todas (71,88 / 70,58) | +1,30 | [1,03; 1,59] | < 0,0001 | 63 % |
| 1 cambio | +0,56 | [0,23; 0,88] | 0,0001 | 57 % |
| ≥ 2 cambios | +2,05 | [1,61; 2,50] | < 0,0001 | 69 % |

- Crece con el número de cambios (Spearman 0,18). Efecto pequeño (1,8 % de la
  nota; dz 0,29) pero muy constante: 156 frases bajan ≥ 5 puntos en VA y solo
  62 suben ≥ 5.
- Los errores caen más en las formas valencianas: el 34,5 % de los trozos de
  error en VA toca una palabra cambiada por AVLizador, frente al 29,6 % en CA
  (cruce por posición). Por tipo de cambio (clasificación aproximada), la
  diferencia VA − CA en esas posiciones es de +11 puntos en léxico (eixir,
  xiques, tindre, alçar), +9 en formas con la misma raíz (desenrotllament,
  café, establit), +9 en posesivos (seua, meua), +10 en incoativos (-ix, -isc),
  +22 en «us» → «vos», +5 en subjuntivos (siga, haja) y +3 en demostrativos
  (este, esta). Todas son formas normativas de la AVL.

**Juez (Qwen 3.6, GEMBA-ESA con referencia):**

| Grupo | CA − VA | IC 95 % | Wilcoxon p | VA < CA / = / VA > CA |
|---|---|---|---|---|
| Todas (50,42 / 49,44) | +0,97 | [0,12; 1,83] | 0,063 | 41 % / 21 % / 38 % |
| 1 cambio | +0,29 | [−0,91; 1,50] | 0,73 | 40 % / 20 % / 40 % |
| ≥ 2 cambios | +1,66 | [0,44; 2,86] | 0,023 | 42 % / 22 % / 37 % |

- Muy ruidoso: la desviación típica de CA − VA es de 13,9 puntos (dz 0,07) en
  textos que se diferencian en una o dos palabras; el 27 % de las frases cambia
  ≥ 10 puntos a favor de CA y el 23 % a favor de VA. Sus diferencias no se
  parecen a las de XCOMET (rho −0,06).
- En los trozos de error sí hay señal: tocan formas valencianas el 30,5 % de
  las veces, frente al 26,0 % en CA, y etiqueta como «fluency/spelling» 54
  formas valencianas (café, meua, obtindre, convertix, xicotets, orde,
  verdader…) frente a 12 catalanas: trata formas normativas como faltas de
  ortografía del catalán.
- Factor de confusión: el prompt dice «Catalan» en una condición y «Valencian»
  en la otra (DECISIONS.md, RA.2).

**Lectura provisional** (la de después de la tanda B, más abajo):

1. XCOMET-XL penaliza el valenciano: poco, pero de forma sistemática, cada vez
   más cuantos más rasgos valencianos hay, y marcando como error precisamente
   las formas valencianas. El original inglés es el mismo y la referencia
   también está en valenciano, así que la diferencia solo puede venir de las
   formas dialectales; es coherente con un entrenamiento dominado por el
   catalán central. Una diferencia de 1-2 puntos puede bastar para cambiar el
   orden de dos sistemas parecidos si uno escribe en valenciano.
2. El juez LLM, tal como está (sin ejemplos ni razonamiento), es demasiado
   inestable para medir una diferencia de este tamaño. Cuando señala errores,
   sí trata el valenciano como catalán mal escrito.
3. Consecuencia práctica: con estas métricas, una salida valenciana correcta
   sale algo penalizada frente a la misma salida en catalán.

**Limitaciones.** La referencia valenciana no es humana: sale de AVLizador (las
frases ambiguas se quitaron, pero hace falta revisar a mano las formas más
marcadas). Las traducciones de OPUS-MT son flojas (juez 50, XCOMET 72) y tienen
muchos errores. Un solo modelo de juez y sin ayudas (G12). Pocos casos por tipo
de cambio en el estrato de un cambio. Una sola muestra.

**Siguiente paso.** Tanda B (otras 1.000 frases; DECISIONS.md, prueba 3) para
ver si se replica. Controles propuestos (RA.3): placebo con cambios internos
del catalán, juez con la etiqueta cruzada y revisión humana de las formas
marcadas.

### Tanda B (otras 1.000 frases; analizada el 30/11/2026)

Informe completo: [`resultats/analisi_b.md`](resultats/analisi_b.md). Mismo
diseño, prompts y modelos que la tanda A, con frases distintas (DECISIONS.md,
prueba 3). Ninguna nota nula del juez.

**Control de superficie.** BLEU 39,09 (CA) / 39,21 (VA), chrF 63,55 / 63,60,
TER 45,83 / 46,02: otra vez casi iguales.

**XCOMET-XL:**

| Grupo | CA − VA | IC 95 % | Wilcoxon p | VA < CA | Tanda A |
|---|---|---|---|---|---|
| Todas (72,86 / 71,84) | +1,02 | [0,73; 1,32] | < 0,0001 | 61 % | +1,30 |
| 1 cambio | +0,76 | [0,41; 1,11] | < 0,0001 | 60 % | +0,56 |
| ≥ 2 cambios | +1,28 | [0,83; 1,74] | < 0,0001 | 63 % | +2,05 |

- **Se replica**: mismo signo, tamaño parecido (dz 0,22 frente a 0,29) y
  significativo en los dos estratos.
- Crece menos con el número de cambios que en la tanda A (Spearman 0,085,
  p 0,007, frente a 0,18).
- Errores sobre palabras cambiadas por AVLizador (cruce por posición): 33,0 %
  en VA frente a 28,5 % en CA (tanda A: 34,5 / 29,6).

**Juez (Qwen 3.6):**

| Grupo | CA − VA | IC 95 % | Wilcoxon p | VA < CA / = / VA > CA | Tanda A |
|---|---|---|---|---|---|
| Todas (52,34 / 51,47) | +0,87 | [−0,03; 1,80] | 0,15 | 43 % / 20 % / 38 % | +0,97 |
| 1 cambio | +0,55 | [−0,73; 1,86] | 0,50 | 41 % / 20 % / 39 % | +0,29 |
| ≥ 2 cambios | +1,19 | [−0,15; 2,53] | 0,17 | 44 % / 20 % / 36 % | +1,66 |

- Diferencia casi igual que en la tanda A, pero aquí no es significativa:
  sigue siendo muy ruidoso (DE de CA − VA 15,1; dz 0,06). Con XCOMET apenas
  se parece (rho 0,07).
- En los trozos de error la señal **se replica**: el 29,2 % de los trozos en
  VA toca una forma valenciana, frente al 24,9 % en CA; y etiqueta
  «fluency/spelling» 98 trozos sobre formas valencianas frente a 25 sobre las
  catalanas (tanda A, contado igual, por posición: 71 frente a 13). Las más
  marcadas, otra vez: «a» (de «per a»), sigut, vos, tindre, siga, seua,
  faena, eixir, mantindre, servicis.

**Las dos tandas juntas** (2.000 frases; cálculo hecho a posteriori, no estaba
previsto, así que es orientativo):

| Métrica | Grupo | CA − VA | IC 95 % | Wilcoxon p | dz |
|---|---|---|---|---|---|
| XCOMET-XL | Todas | +1,16 | [0,96; 1,36] | < 0,0001 | 0,25 |
| XCOMET-XL | 1 cambio | +0,66 | [0,42; 0,90] | < 0,0001 | 0,17 |
| XCOMET-XL | ≥ 2 cambios | +1,67 | [1,35; 1,99] | < 0,0001 | 0,32 |
| Juez | Todas | +0,92 | [0,28; 1,54] | 0,021 | 0,06 |
| Juez | 1 cambio | +0,42 | [−0,45; 1,30] | 0,47 | 0,03 |
| Juez | ≥ 2 cambios | +1,43 | [0,55; 2,33] | 0,011 | 0,10 |

**Lectura tras la réplica:**

1. **XCOMET-XL penaliza el valenciano**: el efecto aparece en las dos muestras
   independientes, en los dos estratos, y mayor con más cambios. Es pequeño
   (≈ 1 punto de 100, 1,6 %), pero sistemático, y los errores caen
   precisamente sobre las formas valencianas.
2. **El juez LLM también va en la misma dirección**, pero su nota es tan
   ruidosa que una muestra de 1.000 frases no basta para verlo; con 2.000 sale
   significativo solo cuando hay ≥ 2 cambios (y el análisis conjunto es a
   posteriori). Lo que sí se repite con claridad es que marca las formas
   valencianas normativas como faltas de ortografía (≈ 4 veces más que las
   catalanas en las mismas posiciones).
3. Sigue sin controlarse si la penalización es por «valenciano» o por
   «cualquier cambio respecto a lo que el modelo espera», ni el efecto de la
   etiqueta «Valencian» en el prompt del juez: son los controles de RA.3.

### Control de la etiqueta del juez (tandas A y B; analizado el 01-02/12/2026)

Informes: [`resultats/analisi_etiqueta.md`](resultats/analisi_etiqueta.md) (A),
[`resultats/analisi_b_etiqueta.md`](resultats/analisi_b_etiqueta.md) (B) y la
columna VA-cat de [`resultats/paraules.md`](resultats/paraules.md);
decisiones, criterio de replicación y tablas completas en DECISIONS.md,
prueba 4. El prompt del juez decía «Catalan» en CA y «Valencian» en VA. Aquí se
vuelve a puntuar el mismo texto VA diciendo «Catalan»: lo único que cambia es el
nombre de la lengua. XCOMET no se repite (no recibe ningún nombre de lengua).
El criterio de replicación se escribió antes de ver la tanda B.

**Nota** (A + B, a posteriori):

| Comparación | Tanda A | Tanda B | A + B |
|---|---|---|---|
| VA «Valencian» − VA «Catalan» (mismo texto) | −0,34 [−1,12; 0,46] | +0,87 [0,03; 1,69] | +0,26 [−0,31; 0,83] |
| CA − VA, VA con «Valencian» | +0,97 [0,12; 1,83] | +0,87 [−0,03; 1,80] | +0,92 [0,28; 1,54] |
| CA − VA, VA con «Catalan» | +0,64 [−0,24; 1,51] | +1,74 [0,83; 2,66] | +1,19 [0,55; 1,82] |

**Trozos de error** (CA / VA «Valencian» / VA «Catalan»):

| | Tanda A | Tanda B |
|---|---|---|
| Trozos que tocan una palabra cambiada | 27,1 / 31,4 / 35,2 % | 25,2 / 30,9 / 33,1 % |
| Cambios marcados con algún trozo «spelling» | 12 / 72 / 97 | 25 / 87 / 112 |
| «aquesta → esta» marcada | 15 / 38 / 92 % | 30 / 50 / 80 % |

**Lectura:**

1. **La etiqueta no explica la diferencia de nota.** Si la palabra
   «Valencian» fuera lo que hunde la nota, al quitarla la diferencia con el
   catalán desaparecería. No desaparece: en la tanda A baja un poco (0,97 →
   0,64, dentro del ruido) y en la B sube (0,87 → 1,74, ahora significativa).
   Juntas, 0,92 → 1,19. El juez puntúa peor el texto valenciano diga lo que
   diga el prompt.
2. **El efecto de la etiqueta sobre la nota no es estable.** En la tanda A,
   decir «Catalan» no cambia la nota del valenciano (−0,34); en la B la baja
   0,87, con un IC que no toca el 0 por muy poco. Según el criterio escrito
   antes, esto quiere decir que esta parte **no se replica**. Las dos tandas
   juntas no dan ningún efecto (+0,26 [−0,31; 0,83]). Con el ruido del juez
   (punto 4), un cambio de signo entre muestras es lo esperable si el efecto
   real es nulo o muy pequeño.
3. **La etiqueta sí cambia qué marca, y esto se replica.** Diciendo que el
   texto es catalán, marca todavía más las formas valencianas, y más como
   faltas de ortografía: para un texto «catalán», «esta» o «seua» son errores.
   Incluso con la etiqueta correcta ya las marcaba más que las catalanas.
4. **El juez es muy sensible a cualquier cambio del prompt** (también se
   replica). Con el mismo texto, solo el 21 % de las frases saca la misma nota
   y casi la mitad (46 % en A, 49 % en B) cambia 10 puntos o más. Esa
   variación (DE 12,6-13,4) es casi toda la que hay entre CA y VA (13,9): la
   nota de una frase suelta es poco más que ruido, y solo las medias de muchas
   frases dicen algo.
5. Nota y trozos van casi por separado: el juez puede marcar más errores sin
   bajar la nota. Para medir el sesgo hacia el valenciano, los trozos son más
   informativos que la nota.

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
