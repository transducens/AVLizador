# Resultados e interpretación: sesgo de las métricas hacia el catalán

Cuaderno de resultados del experimento. Aquí se va añadiendo, con fecha, cada
resultado con su interpretación, de forma que se pueda leer de principio a fin
sin tener que reconstruir nada. Es la base para el informe y el artículo.

- **Método** (diseño, prompts, modelos, por qué GEMBA-ESA): [`README.md`](README.md).
- **Registro de decisiones** (quién decidió qué y por qué, criterios escritos
  antes de ver los datos): [`DECISIONS.md`](DECISIONS.md).
- **Informes que generan los scripts** (cifras completas): [`resultats/`](resultats/).
- **Plan**: [`documentacio/hoja_de_ruta_biaix_metriques.md`](../../documentacio/hoja_de_ruta_biaix_metriques.md).

Cómo se mantiene: cada prueba nueva añade una sección al final de «Cronología»
y, si cambia algo, se actualiza «Estado actual». Lo que no es firme se marca
como provisional, y los análisis no previstos antes de ver los datos, como
«a posteriori».

---

## Cómo leer las cifras

**Pregunta.** ¿Una métrica de traducción con referencia puntúa peor la misma
traducción cuando está en valenciano que cuando está en catalán?

**Datos.** Frases del corpus AINA inglés–catalán con su traducción automática
al catalán hecha con OPUS-MT. La versión valenciana de la traducción y de la
referencia sale de AVLizador. El original inglés es siempre el mismo.

**Condiciones y pasadas:**

| Nombre | Traducción y referencia | Nombre de la lengua en el prompt del juez |
|---|---|---|
| **CA** | catalán | «Catalan» |
| **VA** o **VA-val** | valenciano (AVLizador) | «Valencian» |
| **VA-cat** | el mismo valenciano | «Catalan» (control de la etiqueta, prueba 4) |

**Métricas:** XCOMET-XL con referencia (0-100) y un juez LLM (Qwen 3.6
35B-A3B, GEMBA-ESA con referencia, 0-100). XCOMET no recibe ningún nombre de
lengua.

**Muestras:** tanda A (`mostra_1000.jsonl`) y tanda B (`mostra_1000_b.jsonl`),
1.000 frases cada una, sin frases en común. Cada tanda tiene dos estratos de
500: **1 cambio** (AVLizador cambia una palabra) y **≥ 2 cambios**.

**Cifras:**

- **Diferencia CA − VA**: frase a frase; positiva = el valenciano saca menos.
- **IC 95 %**: bootstrap de 10.000 remuestreos.
- **p**: prueba de Wilcoxon emparejada.
- **Trozos de error**: los fragmentos que la métrica marca como error. «Tocan
  una palabra cambiada» = el trozo cae sobre una palabra que AVLizador cambió.
  Medida por palabra de `analitza.py`; el README da a veces la medida por
  posición del visor, que sale algo distinta (p. ej. 30,5 % frente a 31,4 %).
- **«spelling»**: cambios de AVLizador que el juez marca como falta de
  ortografía (por posición, `paraules.py`).

Una métrica sin sesgo daría CA − VA ≈ 0: el texto es la misma traducción, solo
cambia el dialecto, y la referencia cambia igual.

---

## Estado actual (04/12/2026)

| # | Conclusión | Solidez |
|---|---|---|
| 1 | **XCOMET-XL puntúa peor el valenciano**: ~1 punto sobre 100 (A +1,30, B +1,02, A+B +1,16), más con más cambios, y los errores caen sobre las formas valencianas normativas | Firme: se replica en las dos tandas y en los dos estratos (p < 0,0001) |
| 2 | **El juez LLM también puntúa peor el valenciano**, del mismo tamaño (~1 punto), pero con tanto ruido que una tanda sola no siempre lo detecta (A +0,97, B +0,87; A+B +0,92, p 0,021) | Moderada: la dirección se repite; con 2.000 frases es significativo (a posteriori) |
| 3 | **El juez marca las formas valencianas como errores**, muchas veces como faltas de ortografía (A: 72 «spelling» en VA frente a 12 en CA; B: 87 frente a 25) | Firme: se replica |
| 4 | **La etiqueta «Valencian» del prompt no causa la penalización.** Al quitarla (VA-cat), la diferencia CA − VA no desaparece; con A+B sube de +0,92 a +1,19 | Firme en la dirección (A+B, p 0,0007); en la tanda A sola la diferencia era menor |
| 5 | **El efecto de la etiqueta sobre la nota no es estable**: A −0,34, B +0,87 (p 0,012), A+B +0,26 (n.s.). Según el criterio escrito antes de la tanda B, **no se replica** | Sin conclusión: probablemente nulo o muy pequeño |
| 6 | **La etiqueta sí cambia qué marca**: llamar «Catalan» al valenciano hace que marque más sus formas, y más como «spelling» | Firme: se replica |
| 7 | **La nota del juez por frase es casi ruido**: con el mismo texto y otra etiqueta, el 46-49 % de las frases cambia ≥ 10 puntos. Solo valen las medias de muchas frases; los trozos de error son más informativos que la nota | Firme: se replica |
| 8 | Las métricas de superficie (BLEU, chrF, TER) casi no cambian entre CA y VA: la diferencia la pone la métrica neuronal, no la distancia de los textos | Firme (control) |
| 9 | **El juez marca de más el valenciano en el 8,6 % de las apariciones de cambios** (solo VA − solo CA; A 8,6 %, B 8,7 %), y en el 13,1 % si se le dice que es catalán. Se concentra en pocas formas normativas que no reconoce como valencianas: «per a» + infinitivo (65 %), «sigut», «-au», «vos», «dos» con femenino (sección 4) | Firme: se replica casi exacto en las dos tandas |
| 10 | **Con la etiqueta «Catalan» corrige además las formas valencianas que sí conoce** (posesivos, demostrativos, incoativos, subjuntivo): es lo que hace que la etiqueta cambie qué marca (conclusión 6) | Firme en la dirección; recuentos pequeños por fenómeno |
| 11 | **El juez reconoce las formas valencianas pero las penaliza igual**: en sus explicaciones dice que «seua», «siga» o «esta» son válidas en valenciano y aun así las marca como registro o arcaísmo; las explicaciones justifican la marca a posteriori, a veces con reglas inventadas (sección 4.1) | Provisional: 5 casos elegidos a mano |
| 12 | **Las razones que da el juez casi nunca son la causa de la marca**: en 4 de 5 casos, al quitar lo que decía que era el problema la marca sigue (o depende de otra cosa: la etiqueta, la posición). Solo en uno (el error real de al lado) decía la verdad (sección 5) | Moderada: 5 casos elegidos a mano, pero el resultado es claro en cada uno |
| 13 | **Lo que más causa la marca es la forma valenciana en sí**: dos tercios de la marca (Shapley 0,65 [0,57; 0,74]); referencia 0,14, etiqueta 0,12, resto de cambios 0,07. «per a» es casi solo la palabra (0,97); en el subjuntivo imperfecto la referencia pesa tanto como la palabra. Fuera de lugar, la palabra valenciana se marca en el 92 % de las frases y la catalana en el 55 % (a posteriori): el juez castiga en parte lo que no encaja, pero sobre todo la forma valenciana (sección 5) | Moderada: 50 frases, solo las marcas «solo VA dirigidas» |
| 14 | **El juez es determinista**: 160/160 respuestas idénticas al repetirlas. La inestabilidad de la conclusión 7 es sensibilidad al prompt, no azar | Firme |
| 15 | **El sesgo no es solo de XCOMET**: CometKiwi 2022, CometKiwi XL y MetricX-24 sin referencia también puntúan peor el valenciano en las dos tandas (dz 0,14-0,29; el valenciano sale peor en el 52-67 % de las frases). La familia COMET, del mismo tamaño que XCOMET (dz 0,22-0,29); MetricX, la mitad (sección 6) | Firme: se replica |
| 16 | **Sin referencia también hay sesgo: está en el propio modelo**, no en la referencia. Con solo el original inglés delante, la traducción valenciana le parece peor (sección 6) | Firme |
| 17 | **MetricX-24 con referencia es neutra solo si cada traducción tiene la referencia de su variedad** (dz 0,05). Con la misma referencia catalana para las dos, castiga el valenciano +1,7 (sección 6.1) | Firme: se replica |
| 18 | **Con la referencia catalana, el castigo es el mayor medido**: XCOMET +2,3, MetricX +1,7 (dz 0,33-0,42; el valenciano sale peor en el 64-69 % de las frases). Es lo que pasa al evaluar valenciano con las referencias habituales, de catalán central (sección 6.1) | Firme: se replica |
| 19 | **El sesgo tiene dos partes que se suman**: una preferencia propia de la métrica por el catalán (MetricX 0,8, igual que sin referencia; XCOMET 1,2-1,3) y el premio por coincidir con la referencia (~1). Con referencia valenciana para las dos, empatan: la referencia compensa la preferencia, pero no la invierte (sección 6.1) | Moderada: la referencia valenciana sale de AVLizador |
| 20 | **Al cambiar la referencia nadie sube: baja la traducción que deja de coincidir.** En XCOMET bajan las dos por igual (~1 punto), y la diferencia CA − VA es la misma con las referencias propias que intercambiadas (+1,3): su sesgo es del modelo. En MetricX solo baja el valenciano (−1,5, más de 1 punto en el 44 % de las frases; el catalán, mediana −0,04): acepta las formas catalanas con cualquier referencia (sección 6.2) | Firme: se replica casi exacto en las dos tandas |
| 21 | **El sesgo del juez es del texto, no de la etiqueta**: con las etiquetas cruzadas (catalán «Valencian», valenciano «Catalan») el catalán sigue sacando más nota (A+B +1,04, p 0,004; base +0,92), y la etiqueta no cambia la nota del catalán (−0,21 / −0,09) (sección 7) | Moderada: significativo en B y en A+B; en A, mismo signo y n.s. |
| 22 | **La etiqueta es asimétrica**: llamar «Catalan» al valenciano hace marcar sus formas; llamar «Valencian» al catalán no hace marcar las centrales. Para el juez, «valenciano» incluye el catalán central y «catalán» excluye el valenciano (sección 7) | Firme: se replica |
| 23 | **Un párrafo con la norma (IEC y AVL) quita la diferencia de nota** (A+B +0,92 → +0,07; sin «per a», +1,02 → +0,09) sin que el juez marque menos en general. Sin «per a», también reduce el exceso de marcas sobre las formas valencianas (5,3 → 2,4 % en A, 4,8 → 3,3 % en B), más en los fenómenos del párrafo (6,5 → 2,2 %, 4,4 → 2,2 %) que fuera (4,2 → 2,5 %, 5,2 → 4,3 %) (secciones 7 y 8) | Moderada: las formas del párrafo se eligieron con estas muestras |
| 24 | **Unos ejemplos resueltos en valenciano corrigen de más**: el valenciano pasa a sacar más nota (A+B −0,74, p 0,003) y el juez marca un tercio menos de trozos, casi sin «spelling», también en catalán: cambia lo que mide (sección 7) | Moderada: en B, n.s. |
| 25 | **Cerca de la mitad del exceso de marcas del juez era «per a»**, que AVLizador ya no pone desde la 3.0.0. Sin esas frases (109 y 116 de 1.000), el exceso baja de 8,6 / 8,7 % a 5,3 / 4,8 %; la diferencia de nota no cambia en ninguna métrica (juez +1,04 / +0,99, XCOMET +1,27 / +0,97...). El juez pone un trozo de error sobre el «per a» en el 69 / 63 % de esas frases, pero sobre el «per» catalán en el 62 / 48 %: lo que se debe al «per a» en sí son el 7 / 15 % de las frases (sección 8) | Firme en la dirección: se replica en las dos tandas (a posteriori) |

**Sin controlar todavía:**

- Si la penalización es por «valenciano» o por «cualquier cambio respecto a lo
  que el modelo espera» (control placebo, RA.3 a).
- Si las formas marcadas son de verdad correctas (revisión humana, RA.3 c).
- Que la referencia valenciana no es humana: sale de AVLizador.

---

## Cronología

### 1. Tanda A: primera medida (lanzada 27/11, analizada 30/11/2026)

Jobs 2832 (juez) y 2833 (XCOMET) en caimán, 0 errores. Informe:
[`resultats/analisi.md`](resultats/analisi.md).

**Control de superficie:** BLEU 38,43 / 38,37, chrF 63,06 / 62,98, TER 46,20 /
46,42 (CA / VA). AVLizador no cambia la distancia a la referencia.

| Métrica | Grupo | CA | VA | CA − VA | IC 95 % | p | VA < CA / = / VA > CA |
|---|---|---|---|---|---|---|---|
| XCOMET-XL | Todas | 71,88 | 70,58 | **+1,30** | [1,03; 1,59] | < 0,0001 | 63 / 1 / 36 % |
| | 1 cambio | 74,43 | 73,86 | +0,56 | [0,23; 0,88] | 0,0001 | 57 / 2 / 41 % |
| | ≥ 2 cambios | 69,34 | 67,30 | **+2,05** | [1,61; 2,50] | < 0,0001 | 69 / 0 / 30 % |
| Juez | Todas | 50,42 | 49,44 | +0,97 | [0,12; 1,83] | 0,063 | 41 / 21 / 38 % |
| | 1 cambio | 52,68 | 52,40 | +0,29 | [−0,91; 1,50] | 0,73 | 40 / 20 / 40 % |
| | ≥ 2 cambios | 48,15 | 46,49 | +1,66 | [0,44; 2,86] | 0,023 | 42 / 22 / 37 % |

**Interpretación:**

- **XCOMET-XL** penaliza el valenciano de forma pequeña pero muy constante
  (dz 0,29), y más cuantos más cambios hay (Spearman 0,18). 156 frases bajan
  ≥ 5 puntos en VA y solo 62 suben ≥ 5. Sus errores caen más sobre las formas
  valencianas: el 28,8 % de sus trozos en VA toca una palabra cambiada, frente
  al 24,0 % en CA. Por tipo de cambio, la diferencia es de +11 puntos en
  léxico (eixir, tindre, alçar), +9 en posesivos (seua, meua), +10 en
  incoativos, +22 en «us → vos» y +5 en subjuntivos (siga, haja). Todas son
  formas normativas de la AVL.
- **El juez** va en la misma dirección, pero es muy ruidoso: la desviación
  típica de CA − VA es 13,9 puntos (dz 0,07) en textos que se diferencian en
  una o dos palabras, y sus diferencias no se parecen a las de XCOMET
  (rho −0,06). En los trozos sí hay señal: el 31,4 % toca una forma
  valenciana, frente al 27,1 % en CA, y marca como «spelling» 72 formas
  valencianas frente a 12 catalanas. Trata las formas normativas valencianas
  como faltas de ortografía del catalán.
- **Factor de confusión detectado:** el prompt del juez dice «Catalan» en una
  condición y «Valencian» en la otra (RA.2). De ahí sale el control de la
  prueba 4.
- Lo más marcado por las dos métricas: «a» (de «per a»), vos, siga, seua,
  sigut, tindre, fóra.

### 2. Tanda B: réplica con otras 1.000 frases (lanzada y analizada 30/11/2026)

Jobs 2943 (juez) y 2944 (XCOMET), 0 errores. Informe:
[`resultats/analisi_b.md`](resultats/analisi_b.md). El criterio fue no sacar
ninguna conclusión firme hasta ver si la B replicaba la A (RA.4).

**Control de superficie:** BLEU 39,09 / 39,21, chrF 63,55 / 63,60, TER 45,83 /
46,02.

| Métrica | Grupo | CA − VA tanda B | IC 95 % | p | Tanda A | A + B (a posteriori) |
|---|---|---|---|---|---|---|
| XCOMET-XL | Todas | **+1,02** | [0,73; 1,32] | < 0,0001 | +1,30 | +1,16 [0,96; 1,36] |
| | 1 cambio | +0,76 | [0,41; 1,11] | < 0,0001 | +0,56 | +0,66 |
| | ≥ 2 cambios | +1,28 | [0,83; 1,74] | < 0,0001 | +2,05 | +1,67 |
| Juez | Todas | +0,87 | [−0,03; 1,80] | 0,15 | +0,97 | +0,92 [0,28; 1,54], p 0,021 |
| | 1 cambio | +0,55 | [−0,73; 1,86] | 0,50 | +0,29 | +0,42, p 0,47 |
| | ≥ 2 cambios | +1,19 | [−0,15; 2,53] | 0,17 | +1,66 | +1,43, p 0,011 |

**Interpretación:**

- **XCOMET se replica**: mismo signo, tamaño parecido (dz 0,22) y
  significativo en los dos estratos. Crece menos con el número de cambios que
  en la A (Spearman 0,085).
- **La nota del juez** sale casi igual que en la A (+0,87 frente a +0,97), pero
  aquí no es significativa: es el ruido (DE 15,1). Juntando las dos tandas, sí
  lo es (+0,92, p 0,021), sobre todo con ≥ 2 cambios.
- **Los trozos del juez se replican**: el 30,9 % toca una forma valenciana,
  frente al 25,2 % en CA, y 87 formas valencianas marcadas como «spelling»
  frente a 25 catalanas. Las más marcadas, otra vez: «a», sigut, vos, tindre,
  siga, seua, faena, eixir, mantindre, servicis.

### 3. Control de la etiqueta del juez (prueba 4; tanda A 01/12, tanda B 02/12/2026)

**Pregunta:** ¿el juez puntúa peor el valenciano por el texto o porque el
prompt dice «Valencian»? Se vuelve a puntuar el mismo texto VA diciendo
«Catalan» (VA-cat). CA no se repite: con «Catalan» es exactamente la petición
que ya estaba hecha. XCOMET tampoco, porque no recibe ningún nombre de lengua.

Jobs 2990 (tanda A) y 3147 (tanda B) en caimán, 0 errores. Informes:
[`resultats/analisi_etiqueta.md`](resultats/analisi_etiqueta.md),
[`resultats/analisi_b_etiqueta.md`](resultats/analisi_b_etiqueta.md),
[`resultats/paraules.md`](resultats/paraules.md).

**Criterio de replicación** (escrito el 01/12, antes de ver la tanda B):

- C1: el IC de VA-val − VA-cat incluye el 0 (la nota no depende de la etiqueta).
- C2: VA-cat marca más el valenciano que VA-val (trozos y «spelling»).
- C3: la nota es inestable (descriptivo).
- Se replica si se cumplen C1 y C2.

Las tres restas encajan:

**CA − VA-cat = (CA − VA-val) + (VA-val − VA-cat)**

Lo que cambie la etiqueta en el valenciano se suma o se resta a la
diferencia con el catalán.

#### 3.1 Tanda A

**Notas medias**

| Grupo | CA | VA-val | VA-cat |
|---|---|---|---|
| Todas | 50,42 | 49,44 | 49,78 |
| 1 cambio | 52,68 | 52,40 | 52,16 |
| ≥ 2 cambios | 48,15 | 46,49 | 47,40 |

**Comparaciones**

| Comparación | Qué mide | Grupo | Diferencia | IC 95 % | p | ¿Significativa? |
|---|---|---|---|---|---|---|
| CA − VA-val | Sesgo, medida normal | Todas | +0,97 | [0,12; 1,83] | 0,063 | El IC no toca el 0; la p no llega a 0,05 |
| | | 1 cambio | +0,29 | [−0,91; 1,50] | 0,73 | No |
| | | ≥ 2 cambios | **+1,66** | [0,44; 2,86] | 0,023 | **Sí** |
| CA − VA-cat | Sesgo sin la palabra «Valencian» | Todas | +0,64 | [−0,24; 1,51] | 0,23 | No |
| | | 1 cambio | +0,52 | [−0,74; 1,78] | 0,47 | No |
| | | ≥ 2 cambios | +0,75 | [−0,48; 1,97] | 0,32 | No |
| VA-val − VA-cat | Etiqueta sola (mismo texto) | Todas | −0,34 | [−1,12; 0,46] | 0,44 | No |
| | | 1 cambio | +0,24 | [−0,89; 1,36] | 0,78 | No |
| | | ≥ 2 cambios | −0,91 | [−2,01; 0,18] | 0,18 | No |

Comprobación: 0,97 + (−0,34) ≈ 0,64 (redondeo).

**Estabilidad de la nota con otra etiqueta**

| Frases con la misma nota | Frases que cambian ≥ 10 puntos | DE de la diferencia |
|---|---|---|
| 21 % | 46 % | 12,6 |

**Dónde pone los errores**

| | CA | VA-val | VA-cat | Azar |
|---|---|---|---|---|
| Trozos que tocan una palabra cambiada | 27,1 % | 31,4 % | 35,2 % | ~10 % |
| Cambios de AVLizador con algún error encima (sin inserciones) | 47 % | 51 % | 55 % | |
| … marcados como «spelling» | 12 | 72 | 97 | |

| Pareja CA → VA | n | CA | VA-val | VA-cat |
|---|---|---|---|---|
| aquesta → esta | 13 | 15 % | 38 % | 92 % |
| seva → seua | 29 | 45 % | 59 % | 79 % |
| estat → sigut | 11 | 55 % | 82 % | 82 % |
| us → vos | 31 | 48 % | 71 % | 68 % |
| (inserción) → «a» (per a) | 96 | — | 68 % | 73 % |

**Interpretación (tanda A):**

- En la tanda A, decir «Catalan» casi no cambia la nota del valenciano
  (−0,34, n.s.); si acaso la sube un poco. Por eso la diferencia CA − VA baja
  de +0,97 a +0,64, aunque dentro del ruido.
- Los trozos sí reaccionan: si el juez cree que el texto es catalán, marca más
  las formas valencianas y más como faltas de ortografía («esta» marcada el
  92 % de las veces). Con la etiqueta correcta ya las marcaba más que las
  catalanas.
- La nota de una frase cambia mucho con solo otra palabra en el prompt: el
  46 % de las frases se mueve ≥ 10 puntos.
- Lectura provisional de la A sola: la etiqueta no explica la nota, pero sí
  qué marca. Pendiente de la B.

#### 3.2 Tanda B

**Notas medias**

| Grupo | CA | VA-val | VA-cat |
|---|---|---|---|
| Todas | 52,34 | 51,47 | 50,60 |
| 1 cambio | 54,13 | 53,58 | 53,42 |
| ≥ 2 cambios | 50,54 | 49,36 | 47,78 |

**Comparaciones**

| Comparación | Qué mide | Grupo | Diferencia | IC 95 % | p | ¿Significativa? |
|---|---|---|---|---|---|---|
| CA − VA-val | Sesgo, medida normal | Todas | +0,87 | [−0,03; 1,80] | 0,15 | No |
| | | 1 cambio | +0,55 | [−0,73; 1,86] | 0,50 | No |
| | | ≥ 2 cambios | +1,19 | [−0,15; 2,53] | 0,17 | No |
| CA − VA-cat | Sesgo sin la palabra «Valencian» | Todas | **+1,74** | [0,83; 2,66] | 0,0003 | **Sí** |
| | | 1 cambio | +0,71 | [−0,51; 1,98] | 0,24 | No |
| | | ≥ 2 cambios | **+2,76** | [1,48; 4,07] | 0,0001 | **Sí** |
| VA-val − VA-cat | Etiqueta sola (mismo texto) | Todas | **+0,87** | [0,03; 1,69] | 0,012 | **Sí, por poco** |
| | | 1 cambio | +0,16 | [−1,03; 1,38] | 0,37 | No |
| | | ≥ 2 cambios | **+1,57** | [0,44; 2,70] | 0,008 | **Sí** |

Comprobación: 0,87 + 0,87 = 1,74.

**Estabilidad de la nota con otra etiqueta**

| Frases con la misma nota | Frases que cambian ≥ 10 puntos | DE de la diferencia |
|---|---|---|
| 21 % | 49 % | 13,4 |

**Dónde pone los errores**

| | CA | VA-val | VA-cat | Azar |
|---|---|---|---|---|
| Trozos que tocan una palabra cambiada | 25,2 % | 30,9 % | 33,1 % | ~10 % |
| Cambios de AVLizador con algún error encima (sin inserciones) | 45 % | 50 % | 55 % | |
| … marcados como «spelling» | 25 | 87 | 112 | |

| Pareja CA → VA | n | CA | VA-val | VA-cat |
|---|---|---|---|---|
| aquesta → esta | 10 | 30 % | 50 % | 80 % |
| seva → seua | 19 | 47 % | 47 % | 74 % |
| estat → sigut | 17 | 35 % | 71 % | 82 % |
| us → vos | 21 | 62 % | 67 % | 71 % |
| (inserción) → «a» (per a) | 94 | — | 63 % | 67 % |

**Interpretación (tanda B):**

- En la tanda B, decir «Catalan» **sí baja la nota** del valenciano (+0,87,
  p 0,012), sobre todo con ≥ 2 cambios (+1,57). Encaja con los trozos: si el
  juez espera catalán y ve «esta», «seua» o «sigut», lo toma por errores.
- Por eso, sin la palabra «Valencian», la diferencia CA − VA **se duplica**
  (+0,87 → +1,74) y pasa a ser clara.
- Los trozos repiten exactamente el patrón de la A: CA < VA-val < VA-cat.
- La nota sigue siendo inestable: el 49 % de las frases cambia ≥ 10 puntos.

#### 3.3 Las dos tandas juntas (a posteriori)

| Comparación | Tanda A | Tanda B | A + B |
|---|---|---|---|
| CA − VA-val (todas) | +0,97 [0,12; 1,83] | +0,87 [−0,03; 1,80] | +0,92 [0,28; 1,54], p 0,021 |
| CA − VA-cat (todas) | +0,64 [−0,24; 1,51] | +1,74 [0,83; 2,66] | **+1,19 [0,55; 1,82], p 0,0007** |
| CA − VA-cat (≥ 2 cambios) | +0,75 | +2,76 | **+1,75 [0,87; 2,65], p 0,0005** |
| VA-val − VA-cat (todas) | −0,34 [−1,12; 0,46] | +0,87 [0,03; 1,69] | +0,26 [−0,31; 0,83], p 0,20 |
| VA-val − VA-cat (≥ 2 cambios) | −0,91 | +1,57 | +0,33, p 0,35 |
| Frases que cambian ≥ 10 puntos con otra etiqueta | 46 % | 49 % | 47 % |
| «spelling» CA / VA-val / VA-cat | 12 / 72 / 97 | 25 / 87 / 112 | 37 / 159 / 209 |

| Pareja CA → VA (A + B) | n | CA | VA-val | VA-cat |
|---|---|---|---|---|
| aquesta → esta | 23 | 22 % | 43 % | 87 % |
| seva → seua | 48 | 46 % | 54 % | 77 % |
| estat → sigut | 28 | 43 % | 75 % | 82 % |
| us → vos | 52 | 54 % | 69 % | 69 % |
| (inserción) → «a» (per a) | 190 | — | 65 % | 70 % |

**Resultado del criterio:**

| Criterio | Tanda B | ¿Se cumple? |
|---|---|---|
| C1 (la nota no depende de la etiqueta) | +0,87 [0,03; 1,69] | **No**, por poco |
| C2 (con «Catalan» marca más el valenciano) | 33,1 frente a 30,9 %; 112 frente a 87 | Sí |
| C3 (nota inestable) | 49 % cambian ≥ 10 puntos | Sí |

**Interpretación conjunta de la prueba 4:**

1. **La etiqueta «Valencian» no es la causa de la penalización.** Si lo fuera,
   al quitarla la diferencia CA − VA desaparecería. No desaparece: con las
   2.000 frases sube de +0,92 a +1,19. El juez puntúa peor el texto
   valenciano diga lo que diga el prompt.
2. **El efecto de la etiqueta sobre la nota no es concluyente.** Cambia de
   signo entre tandas y juntas no dan nada (+0,26, n.s.). Según el criterio
   escrito antes, esta parte **no se replica**. Con DE de ~13 por frase, que
   una de dos muestras dé un IC que no toca el 0 por 0,03 es compatible con un
   efecto nulo o muy pequeño. No se debe presentar como hallazgo.
3. **La etiqueta sí cambia qué marca, y esto se replica.** Con «Catalan»,
   las formas valencianas se marcan más, y más como faltas de ortografía. Es
   el resultado más estable de la prueba: el juez juzga el valenciano contra
   el patrón del catalán central, y más cuanto más le dice el prompt que el
   texto es catalán.
4. **La nota del juez por frase es poco fiable:** casi la mitad de las frases
   cambia ≥ 10 puntos con solo cambiar una palabra del prompt. Para medir el
   sesgo hacen falta medias de cientos o miles de frases, o fijarse en los
   trozos de error.
5. **Cautela estadística:** cada tanda tiene nueve comparaciones de nota. Las
   p de alrededor de 0,01 sueltas no son muy fuertes. Las que aguantan son
   CA − VA-cat (A+B, p 0,0007) y su estrato de ≥ 2 cambios (p 0,0005).

---

### 4. Qué palabras marca el juez solo en valenciano (02/12/2026)

**Pregunta.** De las palabras que cambia AVLizador, ¿cuáles marca el juez como
error de forma habitual, y por qué?

**Método** (`frases_marcades.py`, a petición del usuario). Para cada aparición
de un cambio de AVLizador en las 2.000 frases (3.320 apariciones) se mira si
un trozo de error del juez la toca, por posición, en cada pasada:

- **solo VA**: marca la forma valenciana y no la catalana en la misma frase.
- **ambas**: marca las dos.
- **solo CA**: marca la catalana y no la valenciana. Es el caso simétrico y mide
  cuánto marca el juez una versión y no la otra por azar.
- **Exceso** = solo VA − solo CA: es lo que se debe al valenciano.
- **Dirigida**: el trozo tiene 3 palabras o menos, o sea, señala la palabra.
- Las parejas se agrupan por **fenómeno** según la forma de las dos palabras.
  Es una agrupación aproximada, no la regla de AVLizador.

Salidas:
- `resultats/paraules_sistematiques.{md,json}`: recuentos, en git.
- `paraules.html`: frases, trozos y explicaciones del juez (datos fuera de git,
  G8). Publicada en privado: https://claude.ai/artifact/J4ATD8vcrML4MMCmaEqBgv

**Totales**

| Tanda | Apariciones | Solo VA «Valencian» | dirigidas | Solo CA | **Exceso «Valencian»** | Solo VA «Catalan» | Solo CA | **Exceso «Catalan»** |
|---|---|---|---|---|---|---|---|---|
| A | 1.656 | 262 | 156 | 120 | **+142 (8,6 %)** | 315 | 104 | **+211 (12,7 %)** |
| B | 1.664 | 283 | 176 | 138 | **+145 (8,7 %)** | 332 | 109 | **+223 (13,4 %)** |
| A+B | 3.320 | 545 | 332 | 258 | **+287 (8,6 %)** | 647 | 213 | **+434 (13,1 %)** |
| A+B sin inserciones | 3.126 | 417 | | 258 | **+159 (5,1 %)** | 510 | 213 | **+297 (9,5 %)** |

- Las marcas «ambas» (1.170 con «Valencian») son el doble que las «solo VA»:
  casi siempre el juez marca la frase, que es una traducción automática con
  errores, y no la forma dialectal.
- El exceso es **idéntico en las dos tandas**. Es lo más estable de todo el
  experimento, mucho más que la nota.
- Unas 4 de cada 10 marcas «solo VA» salen de trozos largos que tocan la
  palabra de paso. Las dirigidas son 332 de 545.

**Por fenómeno** (A+B; % sobre las apariciones del fenómeno)

| Fenómeno | n | Exceso «Valencian» | % A / % B solo VA | Exceso «Catalan» | Qué dice el juez (explicaciones de la fase 1) |
|---|---|---|---|---|---|
| per a (inserción) | 190 | **+124 (65 %)** | 68 / 63 | +133 (70 %) | Que «per a» cambia el sentido («in order to») o que repite «per a». Solo 43 son dirigidas: muchas veces el trozo es media frase |
| participio «sigut» | 28 | **+9 (32 %)** | 27 / 35 | +11 (39 %) | «Calco», «debería ser *estat*» |
| 2.ª pl. -eu → -au | 33 | **+9 (27 %)** | 35 / 25 | +10 (30 %) | «publicau» es «arcaico/dialectal», forma incorrecta |
| dos / dues | 14 | +4 (29 %) | 29 / 29 | +2 (14 %) | Concordancia de género |
| pronombres débiles (vos, li'l) | 56 | **+12 (21 %)** | 34 / 25 | +12 (21 %) | «Debería ser *us*», «si vos plau» es de otro registro |
| 1.ª persona (-o → -e/∅) | 86 | +8 (9 %) | 8 / 26 | +15 (17 %) | Lee «admet» como 3.ª persona |
| demostrativos | 68 | +6 (9 %) | 11 / 19 | **+19 (28 %)** | «Debería ser *aquesta*» |
| léxico y otros | 1.016 | +55 (5 %) | 12 / 15 | +83 (8 %) | Faltas de ortografía en palabras sueltas: «servicis» → «serveis», «ferramenta», «agranar», «interés», «aparéixer» |
| acento (è → é) | 229 | +12 (5 %) | 12 / 9 | +14 (6 %) | «interés»/«aparéixer» como faltas |
| subjuntivo presente | 647 | +26 (4 %) | 13 / 12 | +44 (7 %) | |
| incoativos | 306 | +12 (4 %) | 15 / 15 | **+42 (14 %)** | |
| subjuntivo imperfecto | 274 | +5 (2 %) | 8 / 9 | +15 (5 %) | «fóra» como arcaico |
| participios -ert → -it | 37 | +1 (3 %) | 12 / 15 | −1 | |
| posesivos | 119 | +1 (1 %) | 11 / 11 | **+28 (24 %)** | |
| infinitivo -re | 63 | −3 | 11 / 6 | 0 | |

**Fallos de AVLizador encontrados al revisar las frases** (en estos el juez
acierta):
- **«obriu» → «obrigueu»** en el imperativo afirmativo («Obrigueu la vostra
  finestra»). Solo es correcto en la negación («No obrigueu», que el juez no
  marca).
- **«gerro» → «pitxer»**: cambia el sentido (de jarrón a jarra).
- **«l'hi» → «li'l»** en «l'hi dóna un ram»: el catalán coloquial de OPUS
  usa «l'hi» por «li», y el cambio añade un complemento directo que sobra.

Son unas 7 de las 545 marcas «solo VA»: no cambian las conclusiones, pero son
para el compañero del léxico (sin tocar nada).

**Interpretación**

1. **Lo que el juez marca mal de forma habitual** (alto y parecido en A y en B):
   - «per a» + infinitivo;
   - el participio «sigut»;
   - la 2.ª plural en «-au»;
   - «vos»;
   - «dos» con femenino;
   - y, en menor grado, la 1.ª persona sin «-o» («admet», «parle»).
   Son formas normativas de la AVL que el modelo no conoce como valencianas.
   Las toma por calcos, arcaísmos o errores de concordancia aunque se le diga
   que el texto es valenciano.
2. **Lo que solo marca cuando se le dice que es catalán**:
   - posesivos (+1 → +28);
   - demostrativos (+6 → +19);
   - incoativos (+12 → +42);
   - subjuntivo presente (+26 → +44).
   Estas formas sí las conoce como valencianas: con «Valencian» las acepta, y
   con «Catalan» las corrige al estándar central. Esto explica, palabra a
   palabra, la conclusión 6 (la etiqueta cambia qué marca).
3. Las palabras sueltas del léxico («servicis», «ferramenta», «agranar»,
   «interés») las marca pocas veces cada una, pero casi siempre como falta de
   ortografía. Es un sesgo disperso: no se ve por palabra pero sí se acumula
   en «léxico y otros» (+55).
4. Con «Valencian», el exceso **sin las inserciones de «per a»** es del 5 %
   de las apariciones. La mayor parte de la penalización del valenciano viene
   de pocas formas muy frecuentes, sobre todo «per a».

**Cautelas.**
- La agrupación por fenómeno es aproximada.
- El umbral de «dirigida» (3 palabras) es arbitrario.
- «Solo VA» no garantiza que la forma sea correcta: hacen falta la revisión a
  mano y la página para mirarlo (ya se han encontrado 3 fallos de AVLizador).

#### 4.1 Qué dice el juez cuando explica sus marcas (02/12/2026)

Cinco casos de la tanda A, elegidos a mano en `paraules.html` (AINA-020857,
034868, 061010, 008988, 035214). Las citas y las notas están en el README,
sección «Qué dice el juez cuando explica sus marcas». Son explicaciones que el
modelo escribe en la respuesta sin que se le pidan: la ejecución va sin
razonamiento.

**Interpretación** (provisional, sobre 5 casos):

1. **El juez sabe que «seua», «siga» y «esta» son valencianas**, y en varios
   casos dice que son correctas. Con la etiqueta «Catalan», 64 (A) y 81 (B) de
   1.000 respuestas nombran el valenciano por su cuenta (búsqueda de texto,
   aproximada).
2. **Aun así las marca**: su norma es el catalán central y lo valenciano lo
   trata como registro, habla informal o arcaísmo. Con «Catalan», saber que la
   forma es valenciana es el motivo de la marca. El caso más claro es
   AINA-034868: el mismo texto saca 98 con «Valencian» («This is not an error»)
   y 70 con «Catalan».
3. **Las explicaciones justifican la marca, no la causan.** Inventan reglas
   (concordancia de «la seua tomba», que en CA acepta con «la seva tomba»),
   contradicen la entrada (dice que «esta» se aparta de la referencia, que
   también dice «esta») y mezclan cosas («cette», «està»).
4. **Consecuencia:** la información para no penalizar el valenciano ya está en
   el modelo; el problema es que no la usa. Esto apunta a la vía del prompt con
   la norma explícita más razonamiento: en el juez «valencia»
   (`archiu/jutge-valencia`), los trozos de error de la referencia que caían en
   formas valencianas pasaron de 426 de 893 a 70 de 245. Aquí no se ha probado,
   porque cambiaría el método (G12).

### 5. Qué causa las marcas del juez: prueba de las razones y Shapley (prueba 5; lanzada 02/12, analizada 03/12/2026)

Job 3228 en caimán (664 peticiones, 6,5 s cada una, sin errores). Mismo juez,
prompts y parámetros que las pruebas 1-4. Análisis: `explica.py analitza` →
[`resultats/explicabilitat.md`](resultats/explicabilitat.md) (y `.json`).
Criterios en DECISIONS.md, prueba 5, escritos antes.

**Reproducibilidad.** Las 160 versiones que ya se habían puntuado dan,
otra vez, exactamente la misma respuesta: mismo texto de la fase 1, misma marca
y misma nota (160/160). El juez es determinista en caimán. Por tanto, lo que la
prueba 4 llamaba «ruido» (el 46-49 % de las frases cambia ≥ 10 puntos con otra
etiqueta) no es azar: es que el juez reacciona mucho a cualquier cambio del
prompt, por pequeño que sea.

**Prueba de las razones (5 casos).** En cada caso se quitó justo lo que el
juez decía que era el problema (tabla completa en `explicabilitat.md`):

| Caso | Lo que decía el juez | Qué pasa al quitarlo | ¿Razón real? |
|---|---|---|---|
| AINA-008988 | «esta» se aparta de la referencia / es arcaica | Con la referencia en «esta» o en «aquesta», «esta» se marca siempre y «aquesta» nunca (Shapley de la palabra 1,00; referencia y etiqueta 0) | **Inventada**: la causa es la forma «esta» |
| AINA-034868 | «la seua tomba» no concuerda con el plural «els morts» (con «Catalan») | Con «Catalan», «les seues tombes» (plural) se sigue marcando y «la seva tomba» no | **Inventada**: la causa es «seua», no la concordancia |
| AINA-020857 | «seua» desentona porque la referencia es catalán estándar (con «Catalan») | Con la referencia valenciana, «seua» se marca igual si hay un error grave cerca; con «Valencian» nunca se marca | **Inventada**: lo que cuenta es la etiqueta «Catalan» (Shapley −0,50 para «Valencian») y tener al lado un error grave (+0,33), no la referencia (−0,17) |
| AINA-061010 | «siga» está bien; el error es «conductiu pel» | Con «favorable al», «siga» deja de marcarse; con «conductiu pel», el trozo «siga conductiu pel» la arrastra | **Real**: el error está al lado y el trozo se come la palabra |
| AINA-035214 | a «esta» le falta el acento / es dialectal | «aquesta» también se marca, en las 4 versiones (como «inconsistency» o «mistranslation») | **Inventada**: marca la posición del demostrativo, sea cual sea la forma |

Una razón real de cinco. Cuando explica por qué marca una forma valenciana, el
juez casi siempre da una razón que no es la que la causa: en dos casos la
causa es la propia forma valenciana, en uno la etiqueta «Catalan» y en otro la
posición, no la forma.

**Shapley en 50 frases** («solo VA-val, marca dirigida»: el juez marca la forma
valenciana en VA y no marca la catalana en CA). Las 50 reproducen el patrón
(marca en VA «Valencian», nada en CA); 44 marcan también en VA «Catalan».
Reparto de la marca entre cuatro «jugadores» (media e IC 95 %):

| Grupo | n | T la palabra | O el resto de cambios | R la referencia | E la etiqueta |
|---|---|---|---|---|---|
| Todas | 50 | **0,65** [0,57; 0,74] | 0,07 [0,04; 0,12] | 0,14 [0,09; 0,21] | 0,12 [0,07; 0,18] |
| Inserciones («per a») | 10 | **0,97** [0,93; 1,00] | −0,01 | 0,03 | 0,01 |
| Sin inserciones | 40 | **0,57** [0,48; 0,66] | 0,10 | 0,17 [0,10; 0,25] | 0,15 [0,09; 0,22] |
| Subjuntivo imperfecto | 5 | 0,32 | 0,12 | **0,35** | 0,22 |

Lectura:

1. **La mayor parte de la marca la causa la forma valenciana en sí** (dos
   tercios). No es cómo se le pregunta (etiqueta) ni el contexto valenciano
   que la rodea (resto de cambios, 0,07): es la palabra.
2. **«per a» es el caso extremo**: casi toda la marca (0,97) es la «a»; la
   referencia y la etiqueta no cambian nada. En 9 de 10 frases marca «per a»
   con cualquier referencia y cualquier etiqueta. Es una forma que el juez
   tiene por error siempre.
3. **En las demás formas, referencia y etiqueta pesan juntas un tercio.** En
   27 de las 50 frases marca alguna vez también la forma catalana (con la
   referencia valenciana o la etiqueta «Valencian»): en esas palabras el juez
   marca lo que se aparta de la referencia o de lo que espera según la
   etiqueta, en las dos direcciones. Solo en 14 marca exactamente cuando está
   la forma valenciana y nunca sin ella.
   **¿Castiga igual la palabra fuera de lugar en los dos sentidos?** (a
   posteriori, no estaba en los criterios). Si solo castigara «lo que no
   encaja», una palabra fuera de lugar se marcaría igual en los dos sentidos.
   No es así (sin las 10 inserciones, en las que la forma catalana no tiene
   palabra que marcar):

   | Situación | La marca |
   |---|---|
   | Palabra valenciana, todo lo demás en catalán | 37 / 40 (92 %) |
   | Palabra catalana, todo lo demás en valenciano | 22 / 40 (55 %) |

   Y con el contexto a medias: la forma catalana se marca en 19 de 50 frases
   solo con poner la referencia en valenciano y en 17 solo con la etiqueta
   «Valencian»; la valenciana, en 41 y 43 de 50 con esos mismos cambios hacia
   el valenciano. Darle a la palabra valenciana referencia y etiqueta
   valencianas casi no la salva (43 de 50). Hay dos cosas a la vez: una parte
   simétrica (castiga lo que no coincide con la referencia o la etiqueta,
   también la forma catalana; es el tercio de R y E) y una asimétrica, la
   mayor, que es el sesgo: la forma valenciana le parece un error en sí misma.
   Ojo: «todo catalán» con la forma catalana (0/50) y «todo valenciano» con la
   valenciana (50/50) los fija la elección de las frases, no son un resultado.
   Tabla completa en `explicabilitat.md`.
4. **El subjuntivo imperfecto** (anés → anara, pagués → pagara, fossis →
   fores) es el más «simétrico»: la referencia pesa tanto como la palabra
   (0,35 frente a 0,32) y marca también «anés» o «pagués» cuando la referencia
   es valenciana. Ahí la marca es más de desajuste con la referencia que de
   rechazo del valenciano.
5. **La nota casi no se mueve**: la palabra resta 2,2 puntos de media
   [−4,7; 0,1] (sin inserciones, −2,7 [−5,7; −0,1]) y «per a», que se marca
   siempre, solo −0,6. Confirma la conclusión 7: los trozos de error responden
   al valenciano mucho más que la nota.
6. **Dos de las 50 marcas son errores reales de AVLizador**, no del juez:
   «París» a principio de frase → «Parira» (AINA-020775) y el apellido
   «Mullen» → «Banyen» (AINA-076838, forma de «mullar» → «banyar»). La muestra
   no está limpia de errores del sistema; para el compañero y para nosotros.

**Límites.** Explica solo las marcas «solo VA dirigidas» (16 % de las
apariciones de cambios), no todas; 50 frases, por fenómeno los IC son anchos;
los 5 casos de razones se eligieron a mano.

### 6. Otras métricas neuronales: MetricX-24 y CometKiwi (prueba 6; Abaco 02/12, analizada 03/12/2026)

Pregunta: ¿el sesgo de XCOMET-XL lo tienen también otras métricas neuronales
conocidas? Mismas muestras (tandas A y B), mismas condiciones CA y VA, una
frase por petición. Criterios escritos antes (DECISIONS.md, prueba 6).

- **MetricX-24** (Google, `metricx-24-hybrid-xl-v2p6`, sobre mT5-XL): los
  mismos pesos se usan con referencia (modo `ref`) y sin ella (modo `qe`: solo
  el original inglés y la traducción). Da un error de 0 (perfecta) a 25; para
  leerla como las demás se pasa a nota = 100 − 4 · error (5 puntos de nota =
  1,25 de su escala).
- **CometKiwi** (Unbabel), sin referencia: la de 2022 (la más citada) y la XL
  de 2023, que usa el mismo codificador que XCOMET-XL (XLM-R XL).

Análisis: `analitza.py --extra …` → [`resultats/analisi_metriques.md`](resultats/analisi_metriques.md)
(tanda A) y [`resultats/analisi_b_metriques.md`](resultats/analisi_b_metriques.md)
(tanda B); el juez y XCOMET se recalculan en el mismo informe (dan lo mismo que
en las secciones 1 y 2). dz = media / desviación típica de CA − VA, para
comparar métricas de escalas distintas (0,2 = pequeño, 0,5 = mediano).

| Métrica | Ve la referencia | Tanda A: CA − VA [IC 95 %] | Tanda B: CA − VA [IC 95 %] | dz A / B | VA peor que CA, A / B | ¿Sesgo? (criterio 2) |
|---|---|---|---|---|---|---|
| Juez Qwen 3.6 (pruebas 1-3, para comparar) | sí | +0,97 [0,12; 1,83] | +0,87 [−0,03; 1,80] | 0,07 / 0,06 | 41 / 43 % | Solo en A |
| XCOMET-XL (pruebas 1-3, para comparar) | sí | +1,30 [1,03; 1,59] | +1,02 [0,73; 1,32] | 0,29 / 0,22 | 63 / 61 % | **Sí** |
| MetricX-24 híbrida XL, modo `ref` | sí | +0,20 [−0,04; 0,43] | +0,23 [−0,03; 0,49] | 0,05 / 0,06 | 48 / 49 % | No |
| MetricX-24 híbrida XL, modo `qe` | no | +0,70 [0,39; 1,02] | +0,82 [0,51; 1,15] | 0,14 / 0,16 | 52 / 57 % | **Sí** (pequeño) |
| CometKiwi 2022 (`wmt22-cometkiwi-da`) | no | +1,06 [0,81; 1,30] | +1,17 [0,90; 1,45] | 0,26 / 0,27 | 62 / 60 % | **Sí** |
| CometKiwi XL 2023 (`wmt23-cometkiwi-da-xl`) | no | +1,76 [1,38; 2,15] | +1,82 [1,44; 2,21] | 0,28 / 0,29 | 64 / 67 % | **Sí** |

Por número de cambios de AVLizador (CA − VA con 1 cambio / con ≥ 2):

| Métrica | Tanda A | Tanda B | Spearman con el nº de cambios, A / B |
|---|---|---|---|
| XCOMET-XL | 0,56 / 2,05 | 0,76 / 1,28 | 0,18 / 0,09 |
| MetricX `ref` | 0,22 / 0,17 | 0,24 / 0,22 | −0,05 / −0,05 |
| MetricX `qe` | 0,47 / 0,93 | 0,62 / 1,02 | −0,03 / −0,01 |
| CometKiwi 2022 | 0,70 / 1,41 | 0,79 / 1,55 | 0,06 / 0,08 |
| CometKiwi XL | 0,93 / 2,60 | 1,41 / 2,23 | 0,16 / 0,09 |

¿Penalizan las mismas frases? Spearman de CA − VA por frase entre métricas
(tanda A / B): XCOMET ~ CometKiwi XL 0,39 / 0,42 (mismo codificador); MetricX
`ref` ~ `qe` 0,69 / 0,68 (el mismo modelo); el resto entre 0,09 y 0,33; el
juez, 0,00-0,07 con todas.

Lectura:

1. **El sesgo no es cosa de XCOMET.** Cuatro de las cinco métricas neuronales
   (XCOMET-XL, MetricX `qe`, CometKiwi 2022 y XL) puntúan peor el valenciano en
   las dos tandas, con el IC lejos del 0. Con el mismo texto salvo las formas
   valencianas, el valenciano sale peor en el 57-67 % de las frases (52 % en
   MetricX `qe` de la tanda A).
2. **Sin referencia también hay sesgo: está en el propio modelo.** CometKiwi y
   MetricX `qe` solo ven el original inglés y la traducción; aun así, la
   traducción valenciana les parece peor que la catalana. Es lo que preveía el
   criterio 4: el sesgo viene de la métrica (de lo que aprendió como catalán
   «bueno»), no de que la referencia sea de otra variedad.
3. **MetricX con referencia es la única neutra** (dz 0,05, IC con el 0 en las
   dos tandas, ~50 % de frases a cada lado). El mismo modelo que sin
   referencia castiga el valenciano deja de hacerlo cuando ve una referencia
   valenciana. Pero ojo: la referencia VA sale de AVLizador y tiene las mismas
   formas valencianas que la hipótesis VA, así que coinciden palabra por
   palabra; con una referencia humana no tiene por qué compensar igual. Y
   XCOMET, en la misma situación, no compensa.
4. **El tamaño es pequeño y parecido en las métricas de la familia COMET**: dz
   0,22-0,29 en XCOMET y las dos CometKiwi (en puntos, de +1,0 a +1,8 sobre
   100; CometKiwi XL tiene la escala más comprimida, media ~53, y por eso sus
   puntos son más). MetricX `qe` es la mitad (dz 0,14-0,16). En MetricX `qe` de
   la tanda A la mediana es casi 0 (0,03) y el Wilcoxon no llega (p 0,058): ahí
   el sesgo lo hacen unas pocas frases que bajan mucho (130 bajan > 5 puntos,
   63 suben > 5); en la tanda B ya es general (mediana 0,30, p < 0,0001).
5. **Más cambios, más castigo** en XCOMET y las CometKiwi: con ≥ 2 cambios la
   diferencia es el doble o más que con uno. En MetricX casi no depende del
   número de cambios.
6. **Cada métrica castiga frases distintas.** Solo XCOMET y CometKiwi XL (mismo
   codificador) coinciden algo en qué frases penalizan (0,4); las demás muy
   poco. La dirección es la misma en todas, pero qué frase baja depende del
   modelo. El juez no coincide con ninguna (su nota por frase es casi ruido,
   conclusión 7).

**Consecuencia práctica**: las métricas sin referencia que se usan para
evaluar o filtrar traducciones (CometKiwi, MetricX `qe`) no son neutras entre
valenciano y catalán: dan al valenciano ~1-2 puntos menos por tener formas
valencianas. Si se comparan sistemas o se filtran corpus con ellas, el
valenciano sale perjudicado.

**Límites.** MetricX y CometKiwi no dan trozos de error: no se puede saber qué
palabras castigan (sí en XCOMET, sección 1). La referencia valenciana no es
humana. MetricX y CometKiwi se corrieron en Abaco y el juez en caimán: se
compara CA con VA dentro de cada métrica, no las métricas entre sí.

#### 6.1 Referencia cruzada: MetricX `ref` y XCOMET-XL (prueba 6b; 03/12/2026)

Pregunta: MetricX con referencia es neutra, pero la referencia valenciana sale
de AVLizador y coincide palabra por palabra con la traducción valenciana. ¿Es
neutra por eso? Se puntuaron las dos combinaciones que faltaban: la
traducción valenciana con la referencia catalana y la catalana con la
valenciana (diseño 2 × 2). MetricX en Abaco (jobs 3632-3634) y XCOMET en
caimán (jobs 3317-3319), como sus condiciones originales; unos minutos cada
tanda. Criterios escritos antes (DECISIONS.md, prueba 6b). Informes:
[`resultats/analisi_creuades.md`](resultats/analisi_creuades.md) (A) y
[`resultats/analisi_b_creuades.md`](resultats/analisi_b_creuades.md) (B).

| Nota media (A / B) | Referencia catalana | Referencia valenciana |
|---|---|---|
| **XCOMET-XL**, traducción catalana | 71,88 / 72,86 | 70,98 / 71,93 |
| **XCOMET-XL**, traducción valenciana | 69,63 / 70,58 | 70,58 / 71,84 |
| **MetricX `ref`**, traducción catalana | 71,37 / 71,97 | 71,07 / 71,61 |
| **MetricX `ref`**, traducción valenciana | 69,65 / 70,18 | 71,18 / 71,74 |

| Contraste (A / B) | XCOMET-XL | MetricX `ref` |
|---|---|---|
| CA − VA, cada una con su referencia (pruebas 2 y 6) | +1,30 / +1,02 | +0,20 / +0,23 (n.s.) |
| CA − VA, **referencia catalana para las dos** | **+2,25** [1,92; 2,59] / **+2,27** [1,92; 2,65]; dz 0,42 / 0,39 | **+1,72** [1,42; 2,02] / **+1,78** [1,45; 2,14]; dz 0,35 / 0,33 |
| CA − VA, referencia valenciana para las dos | +0,40 [0,11; 0,68] / +0,10 (n.s.) | −0,11 / −0,13 (n.s.) |
| Lo que pierde la traducción VA con referencia catalana | 0,95 / 1,25 | 1,53 / 1,55 |
| Lo que pierde la traducción CA con referencia valenciana | 0,91 / 0,92 | 0,31 / 0,36 |
| Preferencia por el catalán sin contar la referencia (media de las dos filas «para las dos») | 1,33 / 1,19 | 0,80 / 0,83 (sin referencia, modo `qe`: 0,70 / 0,82) |

Lectura:

1. **Con la referencia catalana, las dos métricas castigan el valenciano más
   que en ninguna otra prueba**: +2,3 puntos XCOMET y +1,7 MetricX (dz
   0,33-0,42), y la traducción valenciana sale peor en el 64-69 % de las
   frases. Es el caso más habitual fuera de este experimento: casi todas las
   referencias disponibles (WMT, Flores, corpus paralelos) son de catalán
   central.
2. **La neutralidad de MetricX venía de la referencia** (criterio 3). Con una
   referencia de la misma variedad para cada una, el castigo desaparece; con
   la misma referencia catalana para las dos, vuelve.
3. **Con la referencia valenciana para las dos, empatan** (MetricX −0,1; XCOMET
   +0,40 en A y +0,10 n.s. en B: según el criterio 4, no se replica). Ni
   siquiera con una referencia valenciana la traducción valenciana gana a la
   catalana: la referencia compensa la preferencia del modelo, pero no la
   invierte.
4. **Las dos cosas se suman.** Cada métrica tiene una preferencia propia por el
   catalán (media de las dos referencias: MetricX 0,8, XCOMET 1,2-1,3), y además
   premia coincidir con la referencia (~0,9-1,1 puntos). En MetricX la
   preferencia propia (0,80 / 0,83) es casi la misma que se mide sin
   referencia (`qe`, 0,70 / 0,82): dos maneras distintas de medirla dan lo
   mismo.
5. **MetricX es asimétrica, XCOMET no.** En MetricX, la traducción catalana casi
   no pierde con una referencia valenciana (0,3), pero la valenciana pierde
   1,5 con una catalana: las formas catalanas le valen aunque la referencia
   diga otra cosa; las valencianas, no. En XCOMET las dos pierden lo mismo por
   no coincidir (~0,9-1,2), y su sesgo es la preferencia propia, que se
   mantiene con cualquier referencia.

**Límite.** La referencia valenciana no es humana: es AVLizador aplicado a la
catalana, así que «referencia de la misma variedad» quiere decir aquí «con las
mismas palabras». Con una referencia valenciana humana, que también cambiaría
otras cosas, la coincidencia sería menor.

#### 6.2 Qué se mueve al cambiar la referencia: ¿sube el catalán o baja el valenciano? (03/12/2026, a posteriori)

Pregunta del usuario: cuando se cruzan las referencias, ¿el valenciano sale más
penalizado y el catalán más favorecido, o solo se mueve uno de los dos? Para
cada traducción, nota con la referencia de la otra variedad − nota con la
suya, frase a frase. «Se mueve» = más de 1 punto (por debajo, se cuenta como
«no se mueve»). Mismos ficheros que la 6.1; tablas en
`resultats/analisi{,_b}_creuades.md`.

| Tanda A / B | Traducción | Media | Mediana | Baja > 1 punto | Sube > 1 punto | No se mueve |
|---|---|---|---|---|---|---|
| XCOMET-XL | CA, de ref. catalana a valenciana | −0,91 / −0,92 | −0,24 / −0,18 | 33 / 33 % | 15 / 16 % | 52 / 51 % |
| XCOMET-XL | VA, de ref. valenciana a catalana | −0,95 / −1,25 | −0,26 / −0,27 | 34 / 36 % | 17 / 15 % | 49 / 49 % |
| MetricX `ref` | CA, de ref. catalana a valenciana | −0,31 / −0,36 | −0,04 / −0,04 | 23 / 23 % | 17 / 16 % | 60 / 61 % |
| MetricX `ref` | VA, de ref. valenciana a catalana | −1,53 / −1,55 | −0,81 / −0,78 | **44 / 44 %** | 8 / 8 % | 48 / 48 % |

Diferencia CA − VA con las referencias propias y con las dos intercambiadas
(CA con la valenciana, VA con la catalana): XCOMET +1,30 → +1,35 (A) y +1,02 →
+1,35 (B); MetricX +0,20 → +1,42 (A) y +0,23 → +1,43 (B).

Lectura:

1. **Nadie sube.** Quitarle a una traducción la referencia de su variedad solo
   la hace bajar (o no la mueve). El catalán nunca sale «favorecido» por el
   cambio: cuando la diferencia crece, es porque baja el valenciano.
2. **XCOMET: bajan los dos por igual.** Las dos traducciones pierden ~1 punto
   de media por no coincidir con la referencia, en la misma proporción de
   frases (un tercio baja más de 1 punto, la mitad no se mueve). Por eso, con
   las referencias intercambiadas, la diferencia CA − VA es la misma que con
   las propias (+1,3): el castigo al valenciano de XCOMET no depende de la
   referencia, es del modelo.
3. **MetricX: baja solo el valenciano.** La traducción catalana casi no se
   mueve con una referencia valenciana (mediana −0,04; sube y baja en tantas
   frases como baja). La valenciana, con una referencia catalana, baja en el
   77 % de las frases, más de 1 punto en el 44 % y sube en el 8 %. Con las
   referencias intercambiadas la diferencia pasa de +0,2 a +1,4. MetricX trata
   las formas catalanas como válidas aunque la referencia diga otra cosa, y las
   valencianas como errores cuando la referencia no las tiene.
4. En las dos métricas hay mucho movimiento en las dos direcciones frase a
   frase (cerca de la mitad de las frases se mueven más de 1 punto, a veces en
   sentidos opuestos): el efecto se ve en las medias y en las proporciones, no
   en cada frase.

### 7. Cambiar el prompt del juez: etiquetas cruzadas, norma y ejemplos (prueba 7; caimán 03/12, analizada 04/12/2026)

**Qué se preguntaba.** Hasta aquí el juez se usaba tal cual (G12: no se le
ayuda). Esta prueba cambia solo el prompt para responder dos preguntas:

1. **7a, etiquetas cruzadas**: si al texto catalán se le dice «Valencian» y al
   valenciano «Catalan», ¿el catalán sigue ganando? Si sí, el sesgo es del
   texto; si cambia de signo, es de la etiqueta. Completa la prueba 4, que solo
   cambiaba la etiqueta del valenciano.
2. **7b y 7c, ¿se puede quitar el sesgo desde el prompt?** Rompen G12 a
   propósito.
   - **7b `norma`**: el GEMBA-ESA de siempre más un párrafo, en las dos fases y
     en las dos condiciones. Dice que el catalán tiene dos estándares (IEC y
     AVL), que las formas de cualquiera de los dos no son error, y da 13
     ejemplos de formas valencianas con su equivalente central: «per a» +
     infinitivo, «sigut», demostrativos, posesivos, «vos», subjuntivos,
     incoativos, 1.ª persona sin «-o», «tindre», é cerrada, «dos» con femenino
     y léxico (hui, ací, eixir...). Las formas son las que el juez más marcaba
     solo en valenciano (sección 4).
   - **7c `exemples`**: el GEMBA-ESA de siempre con 3 ejemplos resueltos en
     valenciano antes de la frase: uno sin errores y lleno de formas
     valencianas, uno con un error grave real y uno con un error leve real (sin
     marcar las formas valencianas). Sin normas: solo ejemplos.

Mismo modelo, parámetros y máquina que las pruebas 1-4, tandas A y B. Los
criterios se escribieron antes de ver los resultados (DECISIONS.md, prueba 7:
K1-K3 para 7a, N1-N4 para 7b y 7c). Jobs 3303-3308; 0 errores; 6 respuestas
sin nota de 10.000 (`norma` 5, `exemples` 1). Informes:
`resultats/analisi{,_b}_7a.md`, `analisi{,_b}_7b_norma.md`,
`analisi{,_b}_7c_exemples.md` (de `analitza.py`; `--jutge-ca` nuevo para 7a) y
`resultats/prova7.md` (de `prova7.py`, nuevo: criterios N2-N4, K2 y las dos
tandas juntas).

**Nota: CA − VA** (positivo = el valenciano sale peor):

| Prompt | Tanda A | Tanda B | A + B (a posteriori) |
|---|---|---|---|
| Base (de siempre) | +0,97 [0,12; 1,83] | +0,87 [−0,03; 1,80] | +0,92 [0,29; 1,55], p 0,021 |
| 7a: CA «Valencian» − VA «Catalan» | +0,43 [−0,47; 1,34] | **+1,65 [0,72; 2,57]** | **+1,04 [0,39; 1,68], p 0,004** |
| 7b `norma` | −0,29 [−1,26; 0,68] | +0,44 [−0,51; 1,42] | **+0,07 [−0,61; 0,76], p 0,80** |
| 7c `exemples` | **−1,29 [−2,11; −0,48]** | −0,19 [−1,02; 0,65] | **−0,74 [−1,33; −0,15], p 0,003** |

**Notas medias** (CA / VA): base A 50,42 / 49,44, B 52,34 / 51,47; `norma` A
49,50 / 49,74, B 50,67 / 50,28; `exemples` A 51,41 / 52,69, B 52,91 / 53,10.

**Trozos y marcas sobre las palabras cambiadas por AVLizador:**

| Prompt | Trozos que tocan una palabra cambiada, CA / VA (A; B) | Diferencia VA − CA (A; B) | «spelling» CA / VA (A; B) | Exceso «solo VA» − «solo CA» (A; B) | Trozos por frase en CA (A; B) |
|---|---|---|---|---|---|
| Base | 27,1 / 31,4 %; 25,2 / 30,9 % | 4,3; 5,7 pp | 12 / 72; 25 / 86 | 8,6 %; 8,7 % | 3,12; 3,12 |
| 7a (CA «Valencian», VA «Catalan») | 26,5 / 35,2 %; 24,1 / 33,1 % | 8,7; 9,0 pp | 13 / 97; 20 / 112 | — | 3,21; 3,32 |
| 7b `norma` | 27,1 / 29,9 %; 24,7 / 28,2 % | 2,8; 3,5 pp | 14 / 58; 15 / 64 | 5,3 %; 6,9 % | 3,27; 3,30 |
| 7c `exemples` | 27,4 / 31,6 %; 26,0 / 30,6 % | 4,2; 4,6 pp | 4 / 3; 10 / 13 | 4,7 %; 3,8 % | 2,15; 2,23 |

**Lo que dicen los criterios:**

| Criterio | Resultado |
|---|---|
| K1 (7a): CA «Valencian» − VA «Catalan» positivo y significativo en las dos tandas | **No se cumple al pie de la letra**: positivo en las dos (no cambia de signo), significativo solo en B; A+B +1,04, p 0,004 |
| K2 (7a): con «Valencian», el juez marca más las formas catalanas del texto CA | **No**: 27,1 → 26,5 % (A), 25,2 → 24,1 % (B); «spelling» 12 → 13 y 25 → 20 |
| K3 (7a): CA «Valencian» − CA «Catalan» | −0,21 (A) y −0,09 (B), sin efecto |
| N1: CA − VA con IC que incluye el 0 en las dos tandas | `norma` **sí**; `exemples` **no**: en A el IC queda del otro lado (el valenciano sale mejor) |
| N2: la diferencia de trozos VA − CA baja a menos de la mitad, y baja el «spelling» en VA | `norma` **no**: baja un 35-39 % (4,3 → 2,8 y 5,7 → 3,5 pp); el «spelling» en VA sí baja (72 → 58, 86 → 64). `exemples` **no**: la diferencia de trozos casi no cambia (4,2 y 4,6 pp); el «spelling» desaparece, pero también en CA |
| N3: no se vuelve ciego | `norma` **no se vuelve ciego**: notas, trozos por frase y frases sin error, como el base. `exemples` **marca menos**: −31 % de trozos en CA y −41 % en VA, casi sin «spelling» ni «terminology» (−68-83 % y −70 %), «accuracy» −19-29 %; nota +1 a +3 |
| N4 (`norma`): el exceso baja también fuera de la lista | **Sí, en la misma proporción**: en los fenómenos de la lista 12,9 → 8,0 % (A) y 11,8 → 9,3 % (B); fuera 3,6 → 2,2 % y 5,3 → 4,3 %. Bajada relativa A −38 % / −39 %, B −21 % / −19 % |

**Lectura:**

1. **El sesgo es del texto, no de la etiqueta.** Con las etiquetas cruzadas el
   catalán sigue sacando más nota (A+B +1,04; el prompt base daba +0,92), y
   llamar «Valencian» al texto catalán no le cambia la nota (K3). El criterio
   K1 pedía significación en cada tanda y A no la tiene, pero el signo se
   mantiene en las dos y con las 2.000 frases la diferencia es clara. Completa
   la prueba 4: ni quitando ni cruzando la etiqueta desaparece la
   penalización.
2. **La etiqueta es asimétrica.** Decirle «Catalan» a un texto valenciano le
   hace marcar más sus formas (prueba 4: «spelling» 72 → 97 y 86 → 112). Decirle
   «Valencian» a un texto catalán no le hace marcar las formas centrales
   («aquesta», «seva»...): K2 no se cumple. Que no las marque no es un error
   del juez: la AVL también acepta muchas formas centrales. Lo que muestra es
   que, para el juez, «valenciano» no excluye el catalán central, y
   «catalán» sí excluye el valenciano.
3. **La norma explícita (7b) quita el sesgo de la nota.** CA − VA pasa de
   +0,92 a +0,07 con las dos tandas juntas, sin volver ciego al juez (marca lo
   mismo que antes). No lo cierra solo subiendo el valenciano: en las dos
   tandas también baja algo la nota del catalán (A 50,42 → 49,50; B 52,34 →
   50,67).
4. **Pero los trozos siguen marcando el valenciano de más.** Con la norma, el
   exceso de marcas sobre las formas valencianas baja un tercio (8,6 → 5,3 % y
   8,7 → 6,9 %), no a la mitad (N2). Sigue marcando «per a» casi igual que
   sin la norma (108 → 103 en A, 120 → 112 en B), aunque es el primer ejemplo
   de la lista. La bajada es proporcional dentro y fuera de los fenómenos de la
   lista (N4): el párrafo le cambia la actitud general hacia la variedad más
   que enseñarle formas concretas, y no le basta para dejar de verlas como
   errores.
5. **Los ejemplos (7c) pasan de largo.** Con tres ejemplos en valenciano, el
   valenciano sale mejor que el catalán (A+B −0,74, p 0,003; en A −1,29). A la
   vez, el juez imita los ejemplos: marca un tercio menos de trozos (más en VA
   que en CA) y deja de usar «spelling» y «terminology», también en catalán. El
   exceso de marcas sobre las formas valencianas baja más que con la norma (a
   4,7 % y 3,8 %), pero sobre todo porque marca menos cosas de forma, no
   porque distinga mejor. Una explicación posible, sin comprobar: en la
   condición CA los ejemplos son valencianos y la frase evaluada es catalana,
   y el juez puede tomar el valenciano de los ejemplos como lo esperado.
6. **Conclusión práctica.** Con un prompt se puede neutralizar la diferencia de
   nota (la norma lo hace sin efectos secundarios visibles), pero no hacer que
   el juez deje de ver las formas valencianas como errores. Los ejemplos
   desplazan el sesgo hacia el otro lado y cambian lo que mide el juez: no son
   una buena corrección.

**Límites.**

- Las formas del párrafo de `norma` se eligieron mirando estas mismas muestras
  (P7.3): para saber si funciona en otro texto haría falta una tercera muestra.
- La clasificación «de la lista / fuera» de N4 es por reglas sobre las formas
  (`prova7.en_llista`), aproximada.
- Las cifras A+B son a posteriori, como en las pruebas 3 y 4.
- No se ha comprobado si con `exemples` el juez detecta igual los errores
  reales: hace falta una referencia de calidad (p. ej. revisión humana).

### 8. Sin las frases con «per a» (04/12/2026, a posteriori)

**Por qué.** Las muestras se hicieron con un AVLizador que convertía «per» +
infinitivo en «per a». Desde la 3.0.0 (PR #57) ya no lo hace: el usuario lo
quitó. Las versiones valencianas del experimento llevan, por tanto, «per a» que
el sistema actual no pondría, y es la forma que más marca el juez (sección 4).
Sin poder relanzar nada en caimán, se repite todo el análisis quitando las
frases con «per a» añadido en la hipótesis o en la referencia valencianas (hay
más «per a» en el valenciano que en el catalán): **109 de 1.000 en la tanda A y
116 de 1.000 en la B**. Casi todas lo tienen en la hipótesis; muy pocas en la
referencia. Mismos ficheros de resultados; `analitza.py --sense-per-a` y
`prova7.py --sense-per-a` (informes `resultats/*_sense_per_a.md`).

**Nota: CA − VA, todas las frases → sin «per a»** (tanda A; tanda B):

| Métrica | Todas | Sin «per a» |
|---|---|---|
| Juez (prompt base) | +0,97; +0,87 | +1,04; +0,99 |
| XCOMET-XL | +1,30; +1,02 | +1,27; +0,97 |
| MetricX-24 `ref` | +0,20; +0,23 | +0,28; +0,28 |
| MetricX-24 `qe` | +0,70; +0,82 | +0,78; +0,87 |
| CometKiwi 2022 | +1,06; +1,17 | +1,14; +1,30 |
| CometKiwi XL | +1,76; +1,82 | +1,84; +1,96 |

Prueba 7, A + B: base +0,92 → +1,02; 7a +1,04 → +1,05; `norma` +0,07 → +0,09;
`exemples` −0,74 → −0,57 (IC [−1,19; 0,06]).

**Trozos del juez** (prompt base), todas → sin «per a»:

| | Tanda A | Tanda B |
|---|---|---|
| Diferencia VA − CA de trozos sobre palabras cambiadas | 4,3 → 2,2 pp | 5,7 → 2,6 pp |
| Exceso «solo VA» − «solo CA» | 8,6 → 5,3 % | 8,7 → 4,8 % |
| «spelling» en VA | 72 → 66 | 86 → 74 |
| Exceso con `norma` | 5,3 → 2,4 % | 6,9 → 3,3 % |
| Exceso con `exemples` | 4,7 → 2,0 % | 3,8 → 1,5 % |

**Lectura:**

1. **La nota no depende del «per a».** Sin esas frases, la diferencia CA − VA
   es igual o un poco mayor en todas las métricas y en las dos tandas. Las
   conclusiones sobre la nota (1, 2, 4, 15-24) no cambian.
2. **Las marcas del juez sí dependen mucho del «per a».** Sin esas frases, el
   exceso de marcas sobre las formas valencianas baja a casi la mitad (8,6 →
   5,3 % y 8,7 → 4,8 %), y la diferencia de trozos, a menos de la mitad. Sigue
   habiendo exceso, pero más pequeño: la conclusión 9 hay que leerla así
   (cerca de la mitad del exceso era «per a»).
3. **La prueba 7 cambia en `norma`.** La norma sigue quitando la diferencia
   de nota (+1,02 → +0,09) y, sin «per a», también reduce el exceso de marcas
   (5,3 → 2,4 % en A; 4,8 → 3,3 % en B). Lo que en la sección 7 parecía que
   no corregía era sobre todo el «per a». Y ya no actúa igual dentro y fuera
   de la lista (N4): en los fenómenos del párrafo el exceso baja de 6,5 a
   2,2 % (A) y de 4,4 a 2,2 % (B); fuera, de 4,2 a 2,5 % y de 5,2 a 4,3 %. Es
   decir, sí aprende, en parte, las formas que se le dicen. Los ejemplos
   siguen corrigiendo de más, algo menos (−0,57; IC [−1,19; 0,06], Wilcoxon
   p 0,013) y siguen haciendo marcar un tercio menos de trozos.
4. Queda sin comprobar si los «per a» que puso AVLizador eran correctos
   (finalidad) o no (por ejemplo, «per» causal). Si alguno estaba mal, una
   parte de las marcas eran errores reales; con este análisis da igual,
   porque esas frases quedan fuera.

#### 8.1. Cuántas frases tenían «per a» y cuántas marca el juez

`per_a.py` → `resultats/per_a.{md,json}`. En las frases con «per a» añadido en
la hipótesis (A 103, B 110): «VA marcado» = el «per a» dentro de algún trozo de
error; «CA marcado» = el «per» del mismo sitio dentro de algún trozo. Hay que
mirar el catalán porque el trozo suele ser largo y tapar toda la frase verbal
también en catalán (un error de traducción de OPUS-MT, no el «per a»).

| | A | B |
|---|---|---|
| Frases con «per a» añadido en la hipótesis | 103 (110 «per a») | 110 (116 «per a») |
| … en la referencia valenciana | 22 | 22 |
| … en alguna de las dos (las que se quitan) | 109 de 1.000 | 116 de 1.000 |

| Prompt | VA marcado | CA marcado | Solo VA − solo CA | Trozo corto (≤ 3 palabras) sobre «per a» |
|---|---|---|---|---|
| base | 71 / 103 (69 %); 69 / 110 (63 %) | 64 (62 %); 53 (48 %) | **+7 (7 %); +16 (15 %)** | 30; 23 |
| VA «Catalan» (prueba 4) | 76 (74 %); 73 (66 %) | — | — | 33; 29 |
| `norma` | 60 (58 %); 61 (55 %) | 64 (62 %); 48 (44 %) | −4; +13 | 24; 22 |
| `exemples` | 55 (53 %); 50 (45 %) | 48 (47 %); 43 (39 %) | +7; +7 | 22; 20 |

Lectura: el juez pone un trozo de error encima del «per a» en dos de cada tres
frases, pero en la mitad o más también lo pone encima del «per» catalán. Lo
que se debe al «per a» en sí (solo VA − solo CA) es el 7 % de esas frases en
A y el 15 % en B. Cuando lo marca solo, lo marca como gramática (~45 % de los
trozos) o «mistranslation» (~35 %), nunca como «spelling»: cree que «per a» +
infinitivo es incorrecto. Con `norma` el exceso desaparece en A y se queda en
B.

## Próximos pasos posibles (sin decidir)

- **Control placebo** (RA.3 a): cambios internos del catalán (sinónimos, mismo
  número de cambios) para separar «castiga el valenciano» de «castiga
  cualquier cambio».
- **Revisión humana** (RA.3 c): 50-100 formas valencianas marcadas como error,
  para confirmar que son correctas. La página `paraules.html` ya permite
  hacerla: filtro «Solo VA «Valencian», marca dirigida», pareja a pareja.
- **Juez con la norma explícita**: HECHO (prueba 7, sección 7). Quita el
  sesgo de la nota, no el de los trozos. Posibles siguientes: `norma` en una
  tercera muestra (las formas se eligieron con estas); `norma` + `exemples`
  juntas (P7.7); `exemples` con ejemplos en las dos variedades.
- Pasar al compañero del léxico los fallos de AVLizador de la sección 4
  («obriu» → «obrigueu» en imperativo afirmativo, «gerro» → «pitxer»,
  «l'hi» → «li'l» cuando «l'hi» = «li») y de la sección 5 («París» a
  principio de frase → «Parira», el apellido «Mullen» → «Banyen»).
- Para el artículo: comprobar las referencias pendientes del README y decidir
  si el análisis A+B se presenta como principal (hoy, orientativo).
