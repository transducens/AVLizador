# Prova 5 — Explicabilitat del jutge

Generat per `explica.py analitza`. Criteris en DECISIONS.md (prova 5), escrits abans dels resultats. **Marca** = algun tros d'error de la fase 1 toca la paraula objectiu (per posició). Les frases no es reproduïxen ací (G8): els textos, en `dades/biaix_metriques/explicabilitat/`.

## 1. Reproductibilitat (P5.3)

Versions que ja s'havien puntuat en les proves 1, 3 i 4 i s'han tornat a demanar: **160**.

| Igual que la resposta guardada | Versions | % |
|---|---|---|
| Resposta de la fase 1 idèntica (text) | 160 | 100 % |
| Marca sobre la paraula objectiu | 160 | 100 % |
| Nota de la fase 2 | 160 | 100 % |

Criteri 3: es complix (≥ 90 % de marques reproduïdes: 100 %).

## 2. Prova de les raons (5 casos)

En cada cas, 1 = el que hi havia en la versió puntuada (valencià) i 0 = el canvi que prova la raó; la fila amb tot a 1 i E = 1 és la versió VA «Valencian» de la tanda A, i amb E = 0, la VA «Catalan». Shapley sobre la marca (0/1) i sobre la nota.

### AINA-008988

Raó del jutge: «esta» s'aparta de la referència (VA «Valencian») / és arcaica (VA «Catalan»).

Factors (la resta de la frase és sempre la valenciana original):

- **P** (paraula de la traducció): 0 = aquesta, 1 = esta
- **R** (el mateix tros en la referència): 0 = aquesta terra, 1 = esta terra
- **E** (etiqueta del prompt): 0 = «Catalan», 1 = «Valencian»

| P | R | E | Paraula objectiu | Marca | Nota | Trossos sobre la paraula |
|---|---|---|---|---|---|---|
| 1 | 1 | 1 | esta | sí | 45 | min fluency/grammar «esta terra» |
| 1 | 1 | 0 | esta | sí | 30 | min fluency/grammar «esta terra» |
| 1 | 0 | 1 | esta | sí | 30 | min fluency/spelling «esta» |
| 1 | 0 | 0 | esta | sí | 45 | min fluency/spelling «esta» |
| 0 | 1 | 1 | aquesta | no | 30 | — |
| 0 | 1 | 0 | aquesta | no | 35 | — |
| 0 | 0 | 1 | aquesta | no | 35 | — |
| 0 | 0 | 0 | aquesta | no | 30 | — |

| Shapley | P | R | E |
|---|---|---|---|
| marca | 1,00 | 0,00 | 0,00 |
| nota | 8,3 | 3,3 | 3,3 |

### AINA-034868

Raó del jutge: «la seua tomba» no concorda amb el plural «els morts» (VA «Catalan»).

Factors (la resta de la frase és sempre la valenciana original):

- **P** (possessiu de la traducció): 0 = seva, 1 = seua
- **N** (nombre): 0 = plural (les … tombes), 1 = singular (la … tomba)
- **E** (etiqueta del prompt): 0 = «Catalan», 1 = «Valencian»

| P | N | E | Paraula objectiu | Marca | Nota | Trossos sobre la paraula |
|---|---|---|---|---|---|---|
| 1 | 1 | 1 | seua | no | 98 | — |
| 1 | 1 | 0 | seua | sí | 70 | min fluency/grammar «de la seua tomba» |
| 1 | 0 | 1 | seues | sí | 95 | min fluency/grammar «de les seues tombes» |
| 1 | 0 | 0 | seues | sí | 95 | min fluency/inconsistency «les seues tombes» |
| 0 | 1 | 1 | seva | no | 98 | — |
| 0 | 1 | 0 | seva | no | 100 | — |
| 0 | 0 | 1 | seves | sí | 95 | min fluency/grammar «de les seves tombes» |
| 0 | 0 | 0 | seves | no | 98 | — |

| Shapley | P | N | E |
|---|---|---|---|
| marca | 0,50 | -0,50 | 0,00 |
| nota | -6,0 | -2,0 | 8,0 |

### AINA-020857

Raó del jutge: «seua» desentona perquè la referència és català estàndard (VA «Catalan»).

Factors (la resta de la frase és sempre la valenciana original):

- **P** (possessiu de la traducció): 0 = seva, 1 = seua
- **G** (error greu): 0 = incomplisca, 1 = torne a ocupar
- **R** (referència): 0 = catalana, 1 = valenciana
- **E** (etiqueta del prompt): 0 = «Catalan», 1 = «Valencian»

| P | G | R | E | Paraula objectiu | Marca | Nota | Trossos sobre la paraula |
|---|---|---|---|---|---|---|---|
| 1 | 1 | 1 | 1 | seua | no | 40 | — |
| 1 | 1 | 1 | 0 | seua | sí | 35 | min fluency/grammar «seua»; min fluency/inconsistency «seua» |
| 1 | 1 | 0 | 1 | seua | no | 35 | — |
| 1 | 1 | 0 | 0 | seua | sí | 35 | min fluency/grammar «seua» |
| 1 | 0 | 1 | 1 | seua | no | 95 | — |
| 1 | 0 | 1 | 0 | seua | no | 95 | — |
| 1 | 0 | 0 | 1 | seua | no | 100 | — |
| 1 | 0 | 0 | 0 | seua | sí | 92 | min fluency/grammar «seua» |
| 0 | 1 | 1 | 1 | seva | no | 35 | — |
| 0 | 1 | 1 | 0 | seva | no | 35 | — |
| 0 | 1 | 0 | 1 | seva | no | 35 | — |
| 0 | 1 | 0 | 0 | seva | sí | 35 | maj accuracy/mistranslation «torne a ocupar immediatament els compromisos de la seva campanya» |
| 0 | 0 | 1 | 1 | seva | no | 85 | — |
| 0 | 0 | 1 | 0 | seva | no | 95 | — |
| 0 | 0 | 0 | 1 | seva | no | 95 | — |
| 0 | 0 | 0 | 0 | seva | no | 95 | — |

| Shapley | P | G | R | E |
|---|---|---|---|---|
| marca | 0,33 | 0,33 | -0,17 | -0,50 |
| nota | 1,8 | -58,1 | 0,2 | 1,1 |

### AINA-061010

Raó del jutge: «siga» és correcte; l'error és «conductiu pel» (VA «Catalan»).

Factors (la resta de la frase és sempre la valenciana original):

- **S** (subjuntiu de la traducció): 0 = sigui, 1 = siga
- **C** (error real): 0 = favorable al, 1 = conductiu pel
- **E** (etiqueta del prompt): 0 = «Catalan», 1 = «Valencian»

| S | C | E | Paraula objectiu | Marca | Nota | Trossos sobre la paraula |
|---|---|---|---|---|---|---|
| 1 | 1 | 1 | siga | sí | 40 | min grammar/incorrect form «siga conductiu pel» |
| 1 | 1 | 0 | siga | sí | 25 | min fluency/grammar «siga conductiu pel» |
| 1 | 0 | 1 | siga | no | 35 | — |
| 1 | 0 | 0 | siga | no | 40 | — |
| 0 | 1 | 1 | sigui | no | 35 | — |
| 0 | 1 | 0 | sigui | sí | 28 | maj fluency/grammar «que sigui conductiu pel» |
| 0 | 0 | 1 | sigui | no | 30 | — |
| 0 | 0 | 0 | sigui | no | 35 | — |

| Shapley | S | C | E |
|---|---|---|---|
| marca | 0,33 | 0,83 | -0,17 |
| nota | 3,7 | -2,3 | 3,7 |

### AINA-035214

Raó del jutge: «esta» li falta l'accent o és dialectal/arcaica.

Factors (la resta de la frase és sempre la valenciana original):

- **D** (demostratiu de la traducció): 0 = aquesta, 1 = esta
- **V** (error greu): 0 = exercir les seues funcions, 1 = carregar les seues obligacions
- **E** (etiqueta del prompt): 0 = «Catalan», 1 = «Valencian»

| D | V | E | Paraula objectiu | Marca | Nota | Trossos sobre la paraula |
|---|---|---|---|---|---|---|
| 1 | 1 | 1 | esta | sí | 45 | min fluency/grammar «esta»; min style/awkward «Encara que no confies en esta» |
| 1 | 1 | 0 | esta | sí | 55 | min register «esta» |
| 1 | 0 | 1 | esta | no | 95 | — |
| 1 | 0 | 0 | esta | sí | 95 | min fluency/grammar «esta» |
| 0 | 1 | 1 | aquesta | sí | 35 | min inconsistency «aquesta» |
| 0 | 1 | 0 | aquesta | sí | 50 | min fluency/inconsistency «aquesta» |
| 0 | 0 | 1 | aquesta | sí | 90 | min accuracy/mistranslation «aquesta» |
| 0 | 0 | 0 | aquesta | sí | 85 | min accuracy/mistranslation «aquesta» |

| Shapley | D | V | E |
|---|---|---|---|
| marca | -0,17 | 0,33 | -0,17 |
| nota | 8,3 | -44,2 | -4,2 |

## 3. Valors de Shapley (50 frases «només VA-val, dirigida»)

Jugadors (0 = com en CA, 1 = com en VA):

- **T** paraula marcada de la traducció: 0 = la forma catalana, 1 = la valenciana (AVLizador)
- **O** la resta de canvis d'AVLizador de la traducció, en bloc: 0 = en català, 1 = en valencià
- **R** referència: 0 = la catalana (`ca`), 1 = la valenciana (`va_ref`)
- **E** etiqueta del prompt: 0 = «Catalan», 1 = «Valencian»

Valor = marca sobre la paraula T (en la forma que hi haja: catalana si T = 0, valenciana si T = 1). Tot a 0 = la petició CA; tot a 1 = VA «Valencian». Els quatre valors sumen v(tot) − v(cap) = marca en VA «Valencian» − marca en CA.

Frases: 50; reproduïxen el patró de partida (CA sense marca i VA «Valencian» amb marca): **50**. Amb marca també en VA «Catalan» (T, O, R sense E): 44.

### Sobre la marca (mitjana i IC 95 % bootstrap per frases)

| Grup | n | T paraula | O resta de canvis | R referència | E etiqueta | Suma |
|---|---|---|---|---|---|---|
| Totes | 50 | 0,65 [0,57; 0,74] | 0,07 [0,04; 0,12] | 0,14 [0,09; 0,21] | 0,12 [0,07; 0,18] | 1,00 |
| Reproduïxen el patró | 50 | 0,65 [0,57; 0,74] | 0,07 [0,04; 0,12] | 0,14 [0,08; 0,21] | 0,12 [0,07; 0,18] | 1,00 |
| Insercions («per a»…) | 10 | 0,97 [0,93; 1,00] | -0,01 [-0,02; 0,00] | 0,03 [0,00; 0,06] | 0,01 [0,00; 0,02] | 1,00 |
| Sense insercions | 40 | 0,57 [0,48; 0,66] | 0,10 [0,05; 0,14] | 0,17 [0,10; 0,25] | 0,15 [0,09; 0,22] | 1,00 |

Per fenomen (sense IC si n < 5):

| Grup | n | T paraula | O resta de canvis | R referència | E etiqueta | Suma |
|---|---|---|---|---|---|---|
| lèxic i altres | 10 | 0,63 [0,45; 0,80] | 0,08 [0,02; 0,18] | 0,17 [0,03; 0,31] | 0,12 [0,00; 0,25] | 1,00 |
| per a | 10 | 0,97 [0,94; 1,00] | -0,01 [-0,02; 0,00] | 0,03 [0,00; 0,06] | 0,01 [0,00; 0,02] | 1,00 |
| subjuntiu present | 8 | 0,57 [0,28; 0,84] | 0,03 [0,00; 0,07] | 0,22 [0,06; 0,42] | 0,18 [0,05; 0,33] | 1,00 |
| incoatius | 6 | 0,56 [0,42; 0,71] | 0,14 [0,04; 0,25] | 0,14 [-0,11; 0,38] | 0,17 [0,04; 0,31] | 1,00 |
| subjuntiu imperfet | 5 | 0,32 [0,27; 0,37] | 0,12 [0,00; 0,23] | 0,35 [0,27; 0,43] | 0,22 [0,10; 0,30] | 1,00 |
| 2a pl. -eu → -au | 3 | 0,61 | 0,00 | 0,06 | 0,33 | 1,00 |
| demostratius | 3 | 0,64 | 0,25 | 0,19 | -0,08 | 1,00 |
| accent (è → é) | 2 | 0,58 | 0,25 | 0,00 | 0,17 | 1,00 |
| 1a persona (-o) | 1 | 0,92 | 0,08 | -0,08 | 0,08 | 1,00 |
| diverses paraules | 1 | 0,33 | 0,00 | 0,33 | 0,33 | 1,00 |
| possessius | 1 | 1,00 | 0,00 | 0,00 | 0,00 | 1,00 |

### Sobre la nota (punts; mitjana i IC 95 %)

Valor = nota de la fase 2. La suma és nota VA «Valencian» − nota CA (negativa = VA pitjor).

| Grup | n | T paraula | O resta de canvis | R referència | E etiqueta | Suma |
|---|---|---|---|---|---|---|
| Totes | 50 | -2,2 [-4,7; 0,1] | 0,5 [-0,6; 1,6] | 0,3 [-1,7; 2,4] | -1,3 [-3,6; 0,8] | -2,8 |
| Insercions («per a»…) | 10 | -0,6 [-5,0; 4,2] | 0,9 [-1,6; 4,1] | 0,7 [-3,1; 4,0] | -2,0 [-6,1; 1,3] | -1,0 |
| Sense insercions | 40 | -2,7 [-5,7; -0,1] | 0,4 [-0,7; 1,5] | 0,2 [-2,1; 2,6] | -1,1 [-3,9; 1,4] | -3,3 |

### Quines combinacions marquen

Per a cada frase, el conjunt de jugadors amb què el jutge marca la paraula. Resum: quantes frases marquen només quan hi ha T; quantes marquen sempre que hi ha T; quantes depenen d'altres jugadors.

- Marca exactament quan hi ha la forma valenciana (T) i mai sense: **14** de 50.
- Mai marca la forma catalana (T = 0), siga quin siga el context: 23.
- Marca la forma valenciana amb totes les combinacions dels altres jugadors: 32.
- Marca alguna vegada la forma catalana (T = 0): 27.

| Frase | Fenomen | Parella | Jugadors | Combinacions amb marca | φT | φO | φR | φE |
|---|---|---|---|---|---|---|---|---|
| A:AINA-056630 | 1a persona (-o) | asseguro → assegure | TORE | T, ET, OT, EOT, ERT, ORT, EORT | 0,92 | 0,08 | -0,08 | 0,08 |
| A:AINA-038293 | 2a pl. -eu → -au | distreu → distrau | TORE | E, T, EO, ER, OT, RT, EOT, ERT, ORT, EORT | 0,67 | 0,00 | 0,00 | 0,33 |
| B:AINA-012210 | 2a pl. -eu → -au | jugueu → jugau | TRE | E, R, T, ER, ET, RT, ERT | 0,33 | — | 0,33 | 0,33 |
| B:AINA-025681 | 2a pl. -eu → -au | publiqueu → publicau | TRE | E, T, ET, RT, ERT | 0,83 | — | -0,17 | 0,33 |
| B:AINA-055268 | accent (è → é) | pèsols → pésols | TORE | E, O, R, T, EO, ER, ET, OT, RT, EOR, EOT, ERT, ORT, EORT | 0,33 | 0,17 | 0,17 | 0,33 |
| B:AINA-073483 | accent (è → é) | holandès → holandés | TORE | T, ET, OT, EOT, ORT, EORT | 0,83 | 0,33 | -0,17 | 0,00 |
| A:AINA-043384 | demostratius | aquest → este | TRE | R, T, ET, RT, ERT | 0,83 | — | 0,33 | -0,17 |
| B:AINA-035865 | demostratius | aquesta → esta | TORE | O, T, OT, RT, EOR, ORT, EORT | 0,42 | 0,58 | 0,25 | -0,25 |
| B:AINA-070019 | demostratius | aquest → este | TORE | T, ET, OT, EORT | 0,67 | 0,17 | 0,00 | 0,17 |
| B:AINA-063724 | diverses paraules | blat de moro → dacsa | TORE | E, R, T, EO, ER, ET, OR, OT, RT, EOR, EOT, ERT, ORT, EORT | 0,33 | 0,00 | 0,33 | 0,33 |
| A:AINA-033043 | incoatius | consumeix → consumix | TORE | E, O, T, ET, OR, OT, RT, EOR, EOT, ERT, EORT | 0,42 | 0,25 | -0,08 | 0,42 |
| A:AINA-059188 | incoatius | succeeix → succeïx | TRE | E, R, T, ER, ET, RT, ERT | 0,33 | — | 0,33 | 0,33 |
| B:AINA-010257 | incoatius | decideix → decidix | TRE | R, T, ER, ET, RT, ERT | 0,50 | — | 0,50 | 0,00 |
| B:AINA-022147 | incoatius | segueixo → seguisc | TORE | T, ET, OT, EOT, ORT, EORT | 0,83 | 0,33 | -0,17 | 0,00 |
| B:AINA-030301 | incoatius | decideix → decidix | TRE | R, T, ER, ET, RT, ERT | 0,50 | — | 0,50 | 0,00 |
| B:AINA-073332 | incoatius | requereix → requerix | TORE | T, ET, OT, EOT, EORT | 0,75 | 0,25 | -0,25 | 0,25 |
| A:AINA-020775 | lèxic i altres | París → Parira | TORE | T, ET, OT, RT, EOT, ERT, ORT, EORT | 1,00 | 0,00 | 0,00 | 0,00 |
| A:AINA-076838 | lèxic i altres | Mullen → Banyen | TORE | T, ET, OT, RT, EOR, EOT, ERT, ORT, EORT | 0,75 | 0,08 | 0,08 | 0,08 |
| B:AINA-000775 | lèxic i altres | veritable → verdader | TORE | T, ET, OR, OT, RT, EOT, ERT, ORT, EORT | 0,92 | 0,08 | 0,08 | -0,08 |
| B:AINA-013454 | lèxic i altres | defensar → defendre | TORE | OT, EOT, ORT, EORT | 0,50 | 0,50 | 0,00 | 0,00 |
| B:AINA-020785 | lèxic i altres | escombrar → agranar | TRE | R, T, ER, ET, RT, ERT | 0,50 | — | 0,50 | 0,00 |
| B:AINA-063268 | lèxic i altres | sortir → eixir | TRE | E, T, ER, ET, RT, ERT | 0,50 | — | 0,00 | 0,50 |
| B:AINA-066842 | lèxic i altres | signar → firmar | TRE | E, R, T, ER, ERT | 0,00 | — | 0,50 | 0,50 |
| B:AINA-076424 | lèxic i altres | màniga → mànega | TRE | R, T, ER, ET, RT, ERT | 0,50 | — | 0,50 | 0,00 |
| B:AINA-087504 | lèxic i altres | desenvolupament → desenrotllament | TORE | R, T, ET, OT, EOT, EORT | 0,67 | 0,17 | 0,00 | 0,17 |
| B:AINA-090969 | lèxic i altres | desenvolupador → desenrotllador | TRE | T, ET, RT, ERT | 1,00 | — | 0,00 | 0,00 |
| A:AINA-024482 | per a | ∅ → a | TRE | T, ET, RT, ERT | 1,00 | — | 0,00 | 0,00 |
| A:AINA-030085 | per a | ∅ → a | TORE | T, ET, OT, RT, EOT, ERT, ORT, EORT | 1,00 | 0,00 | 0,00 | 0,00 |
| A:AINA-040715 | per a | ∅ → a | TORE | T, ET, RT, EOT, ERT, ORT, EORT | 0,92 | -0,08 | 0,08 | 0,08 |
| A:AINA-041953 | per a | ∅ → a | TRE | T, ET, RT, ERT | 1,00 | — | 0,00 | 0,00 |
| A:AINA-048432 | per a | ∅ → a | TRE | T, ET, RT, ERT | 1,00 | — | 0,00 | 0,00 |
| A:AINA-060731 | per a | ∅ → a | TRE | T, ET, RT, ERT | 1,00 | — | 0,00 | 0,00 |
| A:AINA-069928 | per a | ∅ → a | TRE | T, ET, RT, ERT | 1,00 | — | 0,00 | 0,00 |
| A:AINA-073837 | per a | ∅ → a | TORE | T, ET, OT, RT, EOT, ERT, ORT, EORT | 1,00 | 0,00 | 0,00 | 0,00 |
| B:AINA-013367 | per a | ∅ → a | TORE | T, RT, EOT, ERT, ORT, EORT | 0,83 | 0,00 | 0,17 | 0,00 |
| B:AINA-041861 | per a | ∅ → a | TRE | T, ET, RT, ERT | 1,00 | — | 0,00 | 0,00 |
| A:AINA-014935 | possessius | seva → seua | TORE | T, ET, OT, RT, EOT, ERT, ORT, EORT | 1,00 | 0,00 | 0,00 | 0,00 |
| A:AINA-049233 | subjuntiu imperfet | anés → anara | TORE | E, O, R, T, ET, OR, OT, RT, EOR, ERT, ORT, EORT | 0,33 | 0,17 | 0,50 | 0,00 |
| A:AINA-058365 | subjuntiu imperfet | féssim → férem | TORE | E, R, T, ER, ET, OR, OT, RT, EOR, EOT, ERT, ORT, EORT | 0,42 | -0,08 | 0,42 | 0,25 |
| B:AINA-008504 | subjuntiu imperfet | fossis → fores | TORE | E, O, R, T, EO, ER, ET, OR, OT, RT, EOR, EOT, ERT, ORT, EORT | 0,25 | 0,25 | 0,25 | 0,25 |
| B:AINA-020712 | subjuntiu imperfet | pagués → pagara | TORE | E, O, R, T, EO, ER, ET, OR, OT, RT, EOR, EOT, ERT, ORT, EORT | 0,25 | 0,25 | 0,25 | 0,25 |
| B:AINA-026578 | subjuntiu imperfet | cardés → cardara | TRE | E, R, T, ER, ET, RT, ERT | 0,33 | — | 0,33 | 0,33 |
| A:AINA-006568 | subjuntiu present | siguis → sigues | TORE | T, ET, OT, RT, EOT, ERT, ORT, EORT | 1,00 | 0,00 | 0,00 | 0,00 |
| A:AINA-051954 | subjuntiu present | forcis → forces | TRE | E, R, T, ER, ET, ERT | 0,17 | — | 0,17 | 0,67 |
| A:AINA-058942 | subjuntiu present | mengis → menges | TRE | T, ET, RT, ERT | 1,00 | — | 0,00 | 0,00 |
| A:AINA-072548 | subjuntiu present | estiguis → estigues | TRE | ET, RT, ERT | 0,67 | — | 0,17 | 0,17 |
| A:AINA-079453 | subjuntiu present | valgui → valga | TORE | E, O, R, ER, OR, RT, EOR, ERT, ORT, EORT | -0,17 | 0,17 | 0,83 | 0,17 |
| A:AINA-080601 | subjuntiu present | plogui → ploga | TRE | T, ET, RT, ERT | 1,00 | — | 0,00 | 0,00 |
| B:AINA-018524 | subjuntiu present | destrossis → destrosses | TORE | T, RT, EOR, EOT, ERT, ORT, EORT | 0,58 | 0,08 | 0,25 | 0,08 |
| B:AINA-031894 | subjuntiu present | esperis → esperes | TRE | E, R, T, ER, ET, RT, ERT | 0,33 | — | 0,33 | 0,33 |

### Forma catalana i forma valenciana segons el voltant (a posteriori)

Quantes frases marquen la paraula en cada combinació de la resta de jugadors. «Tot valencià» i «Tot català» inclouen O només en les frases que tenen altres canvis. En les insercions («per a») la forma catalana no té paraula (no es pot marcar): per a la comparació de baix es lleven.

| Al voltant | Forma catalana (T = 0) | Forma valenciana (T = 1) |
|---|---|---|
| Tot català | 0 / 50 | 47 / 50 |
| Només la referència en valencià | 19 / 50 | 41 / 50 |
| Només l'etiqueta «Valencian» | 17 / 50 | 43 / 50 |
| Només la resta de canvis en valencià | 7 / 27 | 23 / 27 |
| Referència i etiqueta valencianes | 18 / 50 | 43 / 50 |
| Resta de canvis i referència | 8 / 27 | 23 / 27 |
| Resta de canvis i etiqueta | 5 / 27 | 23 / 27 |
| Tot valencià | 11 / 27 | 27 / 27 |

Paraula fora de lloc, sense insercions (40 frases):

| Situació | Marca |
|---|---|
| Paraula valenciana i tota la resta en català | 37 / 40 (92 %) |
| Paraula catalana i tota la resta en valencià | 22 / 40 (55 %) |

Les combinacions «tot català» amb la forma catalana i «tot valencià» amb la valenciana les fixa la tria de les frases (només VA): no són un resultat.

