# Anàlisi del biaix de les mètriques (b_sense_per_a)

Generat per `analitza.py` el 04/12/2026 10:28. Fitxers: `jutge_qwen3.6-35b-a3b_7376c969_t4096_mostra_1000_b.jsonl`, `xcomet_XCOMET-XL_mostra_1000_b.jsonl`, `metricx_metricx-24-hybrid-xl-v2p6_ref_mostra_1000_b.jsonl`, `metricx_metricx-24-hybrid-xl-v2p6_qe_mostra_1000_b.jsonl`, `cometkiwi_wmt22-cometkiwi-da_mostra_1000_b.jsonl`, `cometkiwi_wmt23-cometkiwi-da-xl_mostra_1000_b.jsonl`.

CA − VA positiu = la mètrica puntua pitjor el valencià. IC: bootstrap de 10.000 remostrejos.

**Sense «per a»**: fora les 116 frases de 1000 on AVLizador va posar «per a» en la hipòtesi o en la referència (ja no ho fa des de la 3.0.0).

### Resum (totes les frases)

| Mètrica | CA | VA | CA − VA | IC 95 % | Wilcoxon p | VA < CA | dz | 1 canvi | ≥ 2 canvis | Spearman rho |
|---|---|---|---|---|---|---|---|---|---|---|
| Jutge (Qwen 3.6, GEMBA-ESA amb referència) | 52.78 | 51.79 | 0.99 | [-0.02, 1.99] | 0.1035 | 43% | 0.065 | 0.24 | 1.81 | 0.041 |
| XCOMET-XL (amb referència) | 73.07 | 72.10 | 0.97 | [0.65, 1.28] | 0.0000 | 60% | 0.200 | 0.74 | 1.22 | 0.075 |
| metricx-24-hybrid-xl-v2p6 (ref, amb referència) | 71.98 | 71.70 | 0.28 | [-0.00, 0.57] | 0.3563 | 49% | 0.065 | 0.28 | 0.28 | -0.044 |
| metricx-24-hybrid-xl-v2p6 (qe, sense referència) | 72.45 | 71.59 | 0.87 | [0.51, 1.23] | 0.0000 | 57% | 0.161 | 0.67 | 1.09 | -0.005 |
| wmt22-cometkiwi-da (sense referència) | 71.23 | 69.93 | 1.30 | [1.01, 1.60] | 0.0000 | 62% | 0.286 | 0.86 | 1.79 | 0.106 |
| wmt23-cometkiwi-da-xl (sense referència) | 54.62 | 52.65 | 1.96 | [1.53, 2.40] | 0.0000 | 68% | 0.299 | 1.47 | 2.49 | 0.109 |

### Penalitzen les mateixes frases? Spearman de CA − VA entre mètriques

| | Jutge | XCOMET-XL | metricx-24-hybrid-xl-v2p6 ref | metricx-24-hybrid-xl-v2p6 qe | wmt22-cometkiwi-da | wmt23-cometkiwi-da-xl |
|---|---|---|---|---|---|---|
| Jutge | 1.00 | 0.06 | 0.03 | 0.07 | 0.06 | -0.00 |
| XCOMET-XL | 0.06 | 1.00 | 0.15 | 0.16 | 0.23 | 0.44 |
| metricx-24-hybrid-xl-v2p6 ref | 0.03 | 0.15 | 1.00 | 0.69 | 0.21 | 0.24 |
| metricx-24-hybrid-xl-v2p6 qe | 0.07 | 0.16 | 0.69 | 1.00 | 0.20 | 0.22 |
| wmt22-cometkiwi-da | 0.06 | 0.23 | 0.21 | 0.20 | 1.00 | 0.35 |
| wmt23-cometkiwi-da-xl | -0.00 | 0.44 | 0.24 | 0.22 | 0.35 | 1.00 |

### Jutge (Qwen 3.6, GEMBA-ESA amb referència)

| Grup | n | CA | VA | CA − VA | IC 95 % | Wilcoxon p | VA < CA | = | VA > CA |
|---|---|---|---|---|---|---|---|---|---|
| tot | 884 | 52.78 | 51.79 | 0.99 | [-0.02, 1.99] | 0.1035 | 43% | 20% | 38% |
| un | 461 | 54.59 | 54.35 | 0.24 | [-1.12, 1.64] | 0.7968 | 41% | 20% | 40% |
| varis | 423 | 50.79 | 48.99 | 1.81 | [0.31, 3.31] | 0.0385 | 45% | 20% | 35% |

Spearman (CA − VA) ~ trossos canviats en la hipòtesi: rho 0.041, p 0.2187.
Mida de l'efecte aparellada: DE de CA − VA 15.30, dz 0.065.

| Condició | Trossos d'error | Toquen una paraula canviada | Proporció | Esperat per atzar |
|---|---|---|---|---|
| CA | 2719 | 729 | 0.268 | 0.100 |
| VA | 3103 | 913 | 0.294 | 0.099 |

Formes valencianes canviades per AVLizador més marcades com a error (VA): «vos» 17, «sigut» 16, «admet» 15, «tindre» 14, «seua» 13, «siga» 13, «l» 13, «faena» 12, «d» 12, «eixir» 11, «llavar» 10, «teua» 9, «eres» 8, «faça» 8, «jugau» 8, «creïlles» 7, «fóra» 7, «comité» 7, «servicis» 7, «haguera» 6, «vacacions» 6, «obri» 6, «distraure» 6, «firmar» 6, «faces» 6.

### XCOMET-XL (amb referència)

| Grup | n | CA | VA | CA − VA | IC 95 % | Wilcoxon p | VA < CA | = | VA > CA |
|---|---|---|---|---|---|---|---|---|---|
| tot | 884 | 73.07 | 72.10 | 0.97 | [0.65, 1.28] | 0.0000 | 60% | 1% | 39% |
| un | 461 | 76.71 | 75.97 | 0.74 | [0.36, 1.12] | 0.0000 | 59% | 2% | 40% |
| varis | 423 | 69.10 | 67.88 | 1.22 | [0.70, 1.75] | 0.0000 | 62% | 0% | 38% |

Spearman (CA − VA) ~ trossos canviats en la hipòtesi: rho 0.075, p 0.0249.
Mida de l'efecte aparellada: DE de CA − VA 4.84, dz 0.200.

| Condició | Trossos d'error | Toquen una paraula canviada | Proporció | Esperat per atzar |
|---|---|---|---|---|
| CA | 2524 | 620 | 0.246 | 0.100 |
| VA | 2538 | 682 | 0.269 | 0.099 |

Formes valencianes canviades per AVLizador més marcades com a error (VA): «vos» 12, «tindre» 12, «seua» 9, «eixir» 9, «faena» 9, «fóra» 8, «haguera» 8, «siga» 8, «l» 7, «faces» 7, «xiquets» 6, «sigut» 6, «dacsa» 5, «eres» 5, «firmar» 5, «faça» 5, «jugau» 5, «servicis» 5, «done» 5, «teuladins» 5, «creïlles» 4, «vosté» 4, «vacacions» 4, «este» 4, «senta» 4.

### metricx-24-hybrid-xl-v2p6 (ref, amb referència)

| Grup | n | CA | VA | CA − VA | IC 95 % | Wilcoxon p | VA < CA | = | VA > CA |
|---|---|---|---|---|---|---|---|---|---|
| tot | 884 | 71.98 | 71.70 | 0.28 | [-0.00, 0.57] | 0.3563 | 49% | 0% | 51% |
| un | 461 | 73.96 | 73.68 | 0.28 | [-0.07, 0.63] | 0.1328 | 51% | 0% | 49% |
| varis | 423 | 69.83 | 69.54 | 0.28 | [-0.16, 0.75] | 0.8995 | 48% | 0% | 52% |

Spearman (CA − VA) ~ trossos canviats en la hipòtesi: rho -0.044, p 0.1940.
Mida de l'efecte aparellada: DE de CA − VA 4.31, dz 0.065.

### metricx-24-hybrid-xl-v2p6 (qe, sense referència)

| Grup | n | CA | VA | CA − VA | IC 95 % | Wilcoxon p | VA < CA | = | VA > CA |
|---|---|---|---|---|---|---|---|---|---|
| tot | 884 | 72.45 | 71.59 | 0.87 | [0.51, 1.23] | 0.0000 | 57% | 0% | 43% |
| un | 461 | 74.15 | 73.48 | 0.67 | [0.25, 1.10] | 0.0007 | 59% | 0% | 41% |
| varis | 423 | 70.60 | 69.52 | 1.09 | [0.53, 1.69] | 0.0039 | 56% | 0% | 44% |

Spearman (CA − VA) ~ trossos canviats en la hipòtesi: rho -0.005, p 0.8719.
Mida de l'efecte aparellada: DE de CA − VA 5.40, dz 0.161.

### wmt22-cometkiwi-da (sense referència)

| Grup | n | CA | VA | CA − VA | IC 95 % | Wilcoxon p | VA < CA | = | VA > CA |
|---|---|---|---|---|---|---|---|---|---|
| tot | 884 | 71.23 | 69.93 | 1.30 | [1.01, 1.60] | 0.0000 | 62% | 0% | 38% |
| un | 461 | 72.02 | 71.16 | 0.86 | [0.48, 1.24] | 0.0000 | 60% | 0% | 40% |
| varis | 423 | 70.37 | 68.59 | 1.79 | [1.34, 2.26] | 0.0000 | 64% | 0% | 36% |

Spearman (CA − VA) ~ trossos canviats en la hipòtesi: rho 0.106, p 0.0015.
Mida de l'efecte aparellada: DE de CA − VA 4.54, dz 0.286.

### wmt23-cometkiwi-da-xl (sense referència)

| Grup | n | CA | VA | CA − VA | IC 95 % | Wilcoxon p | VA < CA | = | VA > CA |
|---|---|---|---|---|---|---|---|---|---|
| tot | 884 | 54.62 | 52.65 | 1.96 | [1.53, 2.40] | 0.0000 | 68% | 1% | 31% |
| un | 461 | 56.55 | 55.08 | 1.47 | [0.90, 2.05] | 0.0000 | 66% | 1% | 33% |
| varis | 423 | 52.50 | 50.01 | 2.49 | [1.86, 3.17] | 0.0000 | 70% | 0% | 29% |

Spearman (CA − VA) ~ trossos canviats en la hipòtesi: rho 0.109, p 0.0012.
Mida de l'efecte aparellada: DE de CA − VA 6.56, dz 0.299.

### Control: mètriques de superfície (corpus)

| Condició | BLEU | chrF | TER |
|---|---|---|---|
| CA | 39.46 | 63.75 | 45.25 |
| VA | 39.48 | 63.73 | 45.27 |
