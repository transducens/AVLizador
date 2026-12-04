# Prova 7: criteris N2-N4 i K2

Generat per `prova7.py`. Canvis = canvis d'AVLizador en la hipòtesi; un canvi
està marcat si algun tros d'error li se solapa (per posició). «spelling» = canvis
marcats amb alguna categoria que conté «spelling». Excés = («només VA» − «només
CA») / canvis: la part de les marques que es deu a la forma valenciana.

## Tanda A

| Passada | n | Nota mitjana | Sense errors | Trossos per frase | Canvis marcats | dels quals «spelling» |
|---|---|---|---|---|---|---|
| base CA | 1000 | 50.42 | 3.5% | 3.12 | 725 / 1656 (43.8%) | 12 |
| base VA | 1000 | 49.44 | 2.7% | 3.48 | 867 / 1656 (52.4%) | 72 |
| 7a CA «Valencian» | 1000 | 50.21 | 3.1% | 3.21 | 729 / 1656 (44.0%) | 13 |
| 7a VA «Catalan» | 1000 | 49.78 | 2.3% | 3.39 | 936 / 1656 (56.5%) | 97 |
| norma CA | 1000 | 49.50 | 5.3% | 3.27 | 701 / 1656 (42.3%) | 14 |
| norma VA | 1000 | 49.74 | 6.7% | 3.51 | 789 / 1656 (47.6%) | 58 |
| exemples CA | 1000 | 51.41 | 0.1% | 2.15 | 624 / 1656 (37.7%) | 4 |
| exemples VA | 1000 | 52.69 | 0.2% | 2.06 | 702 / 1656 (42.4%) | 3 |

| Variant | Fenòmens | Canvis | Només VA | Només CA | Excés |
|---|---|---|---|---|---|
| base | de la llista de `norma` | 885 | 169 | 55 | 12.9% |
| base | fora de la llista | 771 | 93 | 65 | 3.6% |
| norma | de la llista de `norma` | 885 | 136 | 65 | 8.0% |
| norma | fora de la llista | 771 | 81 | 64 | 2.2% |
| exemples | de la llista de `norma` | 885 | 119 | 50 | 7.8% |
| exemples | fora de la llista | 771 | 63 | 54 | 1.2% |

## Tanda B

| Passada | n | Nota mitjana | Sense errors | Trossos per frase | Canvis marcats | dels quals «spelling» |
|---|---|---|---|---|---|---|
| base CA | 1000 | 52.34 | 1.9% | 3.12 | 703 / 1664 (42.2%) | 25 |
| base VA | 1000 | 51.47 | 1.2% | 3.54 | 848 / 1664 (51.0%) | 86 |
| 7a CA «Valencian» | 1000 | 52.25 | 1.6% | 3.32 | 703 / 1664 (42.2%) | 20 |
| 7a VA «Catalan» | 1000 | 50.60 | 1.9% | 3.48 | 926 / 1664 (55.6%) | 112 |
| norma CA | 1000 | 50.67 | 4.7% | 3.30 | 663 / 1664 (39.8%) | 15 |
| norma VA | 1000 | 50.28 | 3.9% | 3.66 | 778 / 1664 (46.8%) | 64 |
| exemples CA | 1000 | 52.91 | 0.0% | 2.23 | 625 / 1664 (37.6%) | 10 |
| exemples VA | 1000 | 53.10 | 0.2% | 2.16 | 689 / 1664 (41.4%) | 13 |

| Variant | Fenòmens | Canvis | Només VA | Només CA | Excés |
|---|---|---|---|---|---|
| base | de la llista de `norma` | 872 | 172 | 69 | 11.8% |
| base | fora de la llista | 792 | 111 | 69 | 5.3% |
| norma | de la llista de `norma` | 872 | 141 | 60 | 9.3% |
| norma | fora de la llista | 792 | 93 | 59 | 4.3% |
| exemples | de la llista de `norma` | 872 | 111 | 54 | 6.5% |
| exemples | fora de la llista | 792 | 59 | 52 | 0.9% |

## Tandes A + B (a posteriori): CA − VA de la nota

| Comparació | n | CA − VA | IC 95 % | Wilcoxon p |
|---|---|---|---|---|
| base | 2000 | 0.92 | [0.29, 1.55] | 0.0208 |
| 7a (CA «Valencian» − VA «Catalan») | 2000 | 1.04 | [0.39, 1.68] | 0.0040 |
| norma | 1995 | 0.07 | [-0.61, 0.76] | 0.7974 |
| exemples | 1999 | -0.74 | [-1.33, -0.15] | 0.0027 |

