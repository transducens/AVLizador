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

## Estado actual (02/12/2026)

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

## Próximos pasos posibles (sin decidir)

- **Control placebo** (RA.3 a): cambios internos del catalán (sinónimos, mismo
  número de cambios) para separar «castiga el valenciano» de «castiga
  cualquier cambio».
- **Revisión humana** (RA.3 c): 50-100 formas valencianas marcadas como error,
  para confirmar que son correctas.
- Para el artículo: comprobar las referencias pendientes del README y decidir
  si el análisis A+B se presenta como principal (hoy, orientativo).
