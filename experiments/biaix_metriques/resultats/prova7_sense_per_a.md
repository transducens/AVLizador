# Prova 7: criteris N2-N4 i K2

Generat per `prova7.py`. Canvis = canvis d'AVLizador en la hipòtesi; un canvi
està marcat si algun tros d'error li se solapa (per posició). «spelling» = canvis
marcats amb alguna categoria que conté «spelling». Excés = («només VA» − «només
CA») / canvis: la part de les marques que es deu a la forma valenciana.

Tanda A sense «per a»: 891 frases de 1000.

## Tanda A

| Passada | n | Nota mitjana | Sense errors | Trossos per frase | Canvis marcats | dels quals «spelling» |
|---|---|---|---|---|---|---|
| base CA | 891 | 51.32 | 3.9% | 3.07 | 662 / 1432 (46.2%) | 9 |
| base VA | 891 | 50.28 | 3.0% | 3.44 | 738 / 1432 (51.5%) | 66 |
| 7a CA «Valencian» | 891 | 51.07 | 3.5% | 3.17 | 665 / 1432 (46.4%) | 13 |
| 7a VA «Catalan» | 891 | 50.59 | 2.6% | 3.33 | 789 / 1432 (55.1%) | 86 |
| norma CA | 891 | 50.33 | 5.9% | 3.25 | 638 / 1432 (44.6%) | 13 |
| norma VA | 891 | 50.56 | 7.3% | 3.44 | 672 / 1432 (46.9%) | 55 |
| exemples CA | 891 | 51.93 | 0.1% | 2.13 | 571 / 1432 (39.9%) | 4 |
| exemples VA | 891 | 52.97 | 0.2% | 2.04 | 600 / 1432 (41.9%) | 3 |

| Variant | Fenòmens | Canvis | Només VA | Només CA | Excés |
|---|---|---|---|---|---|
| base | de la llista de `norma` | 713 | 94 | 48 | 6.5% |
| base | fora de la llista | 719 | 91 | 61 | 4.2% |
| norma | de la llista de `norma` | 713 | 73 | 57 | 2.2% |
| norma | fora de la llista | 719 | 78 | 60 | 2.5% |
| exemples | de la llista de `norma` | 713 | 65 | 44 | 2.9% |
| exemples | fora de la llista | 719 | 59 | 51 | 1.1% |

Tanda B sense «per a»: 884 frases de 1000.

## Tanda B

| Passada | n | Nota mitjana | Sense errors | Trossos per frase | Canvis marcats | dels quals «spelling» |
|---|---|---|---|---|---|---|
| base CA | 884 | 52.78 | 2.1% | 3.08 | 650 / 1439 (45.2%) | 22 |
| base VA | 884 | 51.79 | 1.4% | 3.51 | 719 / 1439 (50.0%) | 74 |
| 7a CA «Valencian» | 884 | 52.48 | 1.8% | 3.27 | 655 / 1439 (45.5%) | 17 |
| 7a VA «Catalan» | 884 | 50.86 | 2.0% | 3.42 | 782 / 1439 (54.3%) | 99 |
| norma CA | 884 | 50.86 | 5.1% | 3.27 | 619 / 1439 (43.0%) | 15 |
| norma VA | 884 | 50.44 | 4.2% | 3.61 | 666 / 1439 (46.3%) | 55 |
| exemples CA | 884 | 53.03 | 0.0% | 2.23 | 579 / 1439 (40.2%) | 9 |
| exemples VA | 884 | 53.12 | 0.2% | 2.14 | 601 / 1439 (41.8%) | 13 |

| Variant | Fenòmens | Canvis | Només VA | Només CA | Excés |
|---|---|---|---|---|---|
| base | de la llista de `norma` | 712 | 95 | 64 | 4.4% |
| base | fora de la llista | 727 | 98 | 60 | 5.2% |
| norma | de la llista de `norma` | 712 | 73 | 57 | 2.2% |
| norma | fora de la llista | 727 | 82 | 51 | 4.3% |
| exemples | de la llista de `norma` | 712 | 61 | 50 | 1.5% |
| exemples | fora de la llista | 727 | 54 | 43 | 1.5% |

## Tandes A + B (a posteriori): CA − VA de la nota

| Comparació | n | CA − VA | IC 95 % | Wilcoxon p |
|---|---|---|---|---|
| base | 1775 | 1.02 | [0.34, 1.69] | 0.0120 |
| 7a (CA «Valencian» − VA «Catalan») | 1775 | 1.05 | [0.35, 1.76] | 0.0107 |
| norma | 1770 | 0.09 | [-0.64, 0.84] | 0.7937 |
| exemples | 1775 | -0.57 | [-1.19, 0.06] | 0.0131 |

