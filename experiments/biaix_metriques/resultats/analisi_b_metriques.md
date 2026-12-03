# Anàlisi del biaix de les mètriques (b_metriques)

Generat per `analitza.py` el 03/12/2026 09:53. Fitxers: `jutge_qwen3.6-35b-a3b_7376c969_t4096_mostra_1000_b.jsonl`, `xcomet_XCOMET-XL_mostra_1000_b.jsonl`, `metricx_metricx-24-hybrid-xl-v2p6_ref_mostra_1000_b.jsonl`, `metricx_metricx-24-hybrid-xl-v2p6_qe_mostra_1000_b.jsonl`, `cometkiwi_wmt22-cometkiwi-da_mostra_1000_b.jsonl`, `cometkiwi_wmt23-cometkiwi-da-xl_mostra_1000_b.jsonl`.

CA − VA positiu = la mètrica puntua pitjor el valencià. IC: bootstrap de 10.000 remostrejos.

### Resum (totes les frases)

| Mètrica | CA | VA | CA − VA | IC 95 % | Wilcoxon p | VA < CA | dz | 1 canvi | ≥ 2 canvis | Spearman rho |
|---|---|---|---|---|---|---|---|---|---|---|
| Jutge (Qwen 3.6, GEMBA-ESA amb referència) | 52.34 | 51.47 | 0.87 | [-0.03, 1.80] | 0.1541 | 43% | 0.058 | 0.55 | 1.19 | 0.019 |
| XCOMET-XL (amb referència) | 72.86 | 71.84 | 1.02 | [0.73, 1.32] | 0.0000 | 61% | 0.217 | 0.76 | 1.28 | 0.085 |
| metricx-24-hybrid-xl-v2p6 (ref, amb referència) | 71.97 | 71.74 | 0.23 | [-0.03, 0.49] | 0.6043 | 49% | 0.055 | 0.24 | 0.22 | -0.047 |
| metricx-24-hybrid-xl-v2p6 (qe, sense referència) | 72.65 | 71.83 | 0.82 | [0.51, 1.15] | 0.0000 | 57% | 0.158 | 0.62 | 1.02 | -0.009 |
| wmt22-cometkiwi-da (sense referència) | 71.27 | 70.10 | 1.17 | [0.90, 1.45] | 0.0000 | 60% | 0.268 | 0.79 | 1.55 | 0.078 |
| wmt23-cometkiwi-da-xl (sense referència) | 54.84 | 53.02 | 1.82 | [1.44, 2.21] | 0.0000 | 67% | 0.290 | 1.41 | 2.23 | 0.094 |

### Penalitzen les mateixes frases? Spearman de CA − VA entre mètriques

| | Jutge | XCOMET-XL | metricx-24-hybrid-xl-v2p6 ref | metricx-24-hybrid-xl-v2p6 qe | wmt22-cometkiwi-da | wmt23-cometkiwi-da-xl |
|---|---|---|---|---|---|---|
| Jutge | 1.00 | 0.07 | 0.02 | 0.05 | 0.05 | 0.00 |
| XCOMET-XL | 0.07 | 1.00 | 0.13 | 0.13 | 0.20 | 0.42 |
| metricx-24-hybrid-xl-v2p6 ref | 0.02 | 0.13 | 1.00 | 0.68 | 0.20 | 0.23 |
| metricx-24-hybrid-xl-v2p6 qe | 0.05 | 0.13 | 0.68 | 1.00 | 0.21 | 0.21 |
| wmt22-cometkiwi-da | 0.05 | 0.20 | 0.20 | 0.21 | 1.00 | 0.33 |
| wmt23-cometkiwi-da-xl | 0.00 | 0.42 | 0.23 | 0.21 | 0.33 | 1.00 |

### Jutge (Qwen 3.6, GEMBA-ESA amb referència)

| Grup | n | CA | VA | CA − VA | IC 95 % | Wilcoxon p | VA < CA | = | VA > CA |
|---|---|---|---|---|---|---|---|---|---|
| tot | 1000 | 52.34 | 51.47 | 0.87 | [-0.03, 1.80] | 0.1541 | 43% | 20% | 38% |
| un | 500 | 54.13 | 53.58 | 0.55 | [-0.73, 1.86] | 0.5025 | 41% | 20% | 39% |
| varis | 500 | 50.54 | 49.36 | 1.19 | [-0.15, 2.53] | 0.1709 | 44% | 20% | 36% |

Spearman (CA − VA) ~ trossos canviats en la hipòtesi: rho 0.019, p 0.5547.
Mida de l'efecte aparellada: DE de CA − VA 15.05, dz 0.058.

| Condició | Trossos d'error | Toquen una paraula canviada | Proporció | Esperat per atzar |
|---|---|---|---|---|
| CA | 3124 | 787 | 0.252 | 0.095 |
| VA | 3542 | 1094 | 0.309 | 0.102 |

Formes valencianes canviades per AVLizador més marcades com a error (VA): «a» 120, «sigut» 20, «vos» 19, «tindre» 16, «admet» 15, «siga» 14, «seua» 13, «l» 13, «llavar» 12, «faena» 12, «d» 12, «eixir» 11, «mantindre» 10, «teua» 9, «servicis» 9, «eres» 8, «faça» 8, «jugau» 8, «haguera» 7, «creïlles» 7, «fóra» 7, «comité» 7, «firmar» 7, «dos» 7, «hui» 7.

### XCOMET-XL (amb referència)

| Grup | n | CA | VA | CA − VA | IC 95 % | Wilcoxon p | VA < CA | = | VA > CA |
|---|---|---|---|---|---|---|---|---|---|
| tot | 1000 | 72.86 | 71.84 | 1.02 | [0.73, 1.32] | 0.0000 | 61% | 1% | 38% |
| un | 500 | 76.33 | 75.58 | 0.76 | [0.41, 1.11] | 0.0000 | 60% | 1% | 39% |
| varis | 500 | 69.38 | 68.10 | 1.28 | [0.83, 1.74] | 0.0000 | 63% | 0% | 37% |

Spearman (CA − VA) ~ trossos canviats en la hipòtesi: rho 0.085, p 0.0072.
Mida de l'efecte aparellada: DE de CA − VA 4.70, dz 0.217.

| Condició | Trossos d'error | Toquen una paraula canviada | Proporció | Esperat per atzar |
|---|---|---|---|---|
| CA | 2900 | 673 | 0.232 | 0.095 |
| VA | 2946 | 820 | 0.278 | 0.102 |

Formes valencianes canviades per AVLizador més marcades com a error (VA): «a» 98, «vos» 13, «tindre» 12, «seua» 9, «siga» 9, «eixir» 9, «faena» 9, «fóra» 8, «haguera» 8, «l» 7, «faces» 7, «sigut» 7, «cercar» 6, «eres» 6, «xiquets» 6, «mantindre» 5, «dacsa» 5, «vosté» 5, «este» 5, «firmar» 5, «faça» 5, «xiquet» 5, «jugau» 5, «servicis» 5, «llavar» 5.

### metricx-24-hybrid-xl-v2p6 (ref, amb referència)

| Grup | n | CA | VA | CA − VA | IC 95 % | Wilcoxon p | VA < CA | = | VA > CA |
|---|---|---|---|---|---|---|---|---|---|
| tot | 1000 | 71.97 | 71.74 | 0.23 | [-0.03, 0.49] | 0.6043 | 49% | 0% | 51% |
| un | 500 | 73.79 | 73.55 | 0.24 | [-0.08, 0.55] | 0.2021 | 50% | 0% | 50% |
| varis | 500 | 70.15 | 69.93 | 0.22 | [-0.17, 0.62] | 0.6695 | 47% | 0% | 52% |

Spearman (CA − VA) ~ trossos canviats en la hipòtesi: rho -0.047, p 0.1349.
Mida de l'efecte aparellada: DE de CA − VA 4.13, dz 0.055.

### metricx-24-hybrid-xl-v2p6 (qe, sense referència)

| Grup | n | CA | VA | CA − VA | IC 95 % | Wilcoxon p | VA < CA | = | VA > CA |
|---|---|---|---|---|---|---|---|---|---|
| tot | 1000 | 72.65 | 71.83 | 0.82 | [0.51, 1.15] | 0.0000 | 57% | 0% | 43% |
| un | 500 | 74.24 | 73.62 | 0.62 | [0.23, 1.01] | 0.0007 | 58% | 0% | 42% |
| varis | 500 | 71.06 | 70.04 | 1.02 | [0.54, 1.54] | 0.0029 | 55% | 0% | 45% |

Spearman (CA − VA) ~ trossos canviats en la hipòtesi: rho -0.009, p 0.7651.
Mida de l'efecte aparellada: DE de CA − VA 5.19, dz 0.158.

### wmt22-cometkiwi-da (sense referència)

| Grup | n | CA | VA | CA − VA | IC 95 % | Wilcoxon p | VA < CA | = | VA > CA |
|---|---|---|---|---|---|---|---|---|---|
| tot | 1000 | 71.27 | 70.10 | 1.17 | [0.90, 1.45] | 0.0000 | 60% | 0% | 40% |
| un | 500 | 71.77 | 70.99 | 0.79 | [0.44, 1.15] | 0.0000 | 59% | 0% | 41% |
| varis | 500 | 70.77 | 69.21 | 1.55 | [1.16, 1.97] | 0.0000 | 61% | 0% | 39% |

Spearman (CA − VA) ~ trossos canviats en la hipòtesi: rho 0.078, p 0.0140.
Mida de l'efecte aparellada: DE de CA − VA 4.36, dz 0.268.

### wmt23-cometkiwi-da-xl (sense referència)

| Grup | n | CA | VA | CA − VA | IC 95 % | Wilcoxon p | VA < CA | = | VA > CA |
|---|---|---|---|---|---|---|---|---|---|
| tot | 1000 | 54.84 | 53.02 | 1.82 | [1.44, 2.21] | 0.0000 | 67% | 0% | 32% |
| un | 500 | 56.45 | 55.05 | 1.41 | [0.88, 1.93] | 0.0000 | 65% | 1% | 34% |
| varis | 500 | 53.22 | 50.99 | 2.23 | [1.68, 2.78] | 0.0000 | 69% | 0% | 31% |

Spearman (CA − VA) ~ trossos canviats en la hipòtesi: rho 0.094, p 0.0031.
Mida de l'efecte aparellada: DE de CA − VA 6.26, dz 0.290.

### Control: mètriques de superfície (corpus)

| Condició | BLEU | chrF | TER |
|---|---|---|---|
| CA | 39.09 | 63.55 | 45.83 |
| VA | 39.21 | 63.60 | 46.02 |
