# Anàlisi del biaix de les mètriques (metriques)

Generat per `analitza.py` el 03/12/2026 09:53. Fitxers: `jutge_qwen3.6-35b-a3b_7376c969_t4096.jsonl`, `xcomet_XCOMET-XL.jsonl`, `metricx_metricx-24-hybrid-xl-v2p6_ref.jsonl`, `metricx_metricx-24-hybrid-xl-v2p6_qe.jsonl`, `cometkiwi_wmt22-cometkiwi-da.jsonl`, `cometkiwi_wmt23-cometkiwi-da-xl.jsonl`.

CA − VA positiu = la mètrica puntua pitjor el valencià. IC: bootstrap de 10.000 remostrejos.

### Resum (totes les frases)

| Mètrica | CA | VA | CA − VA | IC 95 % | Wilcoxon p | VA < CA | dz | 1 canvi | ≥ 2 canvis | Spearman rho |
|---|---|---|---|---|---|---|---|---|---|---|
| Jutge (Qwen 3.6, GEMBA-ESA amb referència) | 50.42 | 49.44 | 0.97 | [0.12, 1.83] | 0.0633 | 41% | 0.070 | 0.29 | 1.66 | 0.031 |
| XCOMET-XL (amb referència) | 71.88 | 70.58 | 1.30 | [1.03, 1.59] | 0.0000 | 63% | 0.290 | 0.56 | 2.05 | 0.184 |
| metricx-24-hybrid-xl-v2p6 (ref, amb referència) | 71.37 | 71.18 | 0.20 | [-0.04, 0.43] | 0.8885 | 48% | 0.052 | 0.22 | 0.17 | -0.051 |
| metricx-24-hybrid-xl-v2p6 (qe, sense referència) | 71.93 | 71.23 | 0.70 | [0.39, 1.02] | 0.0578 | 52% | 0.136 | 0.47 | 0.93 | -0.026 |
| wmt22-cometkiwi-da (sense referència) | 70.79 | 69.73 | 1.06 | [0.81, 1.30] | 0.0000 | 62% | 0.263 | 0.70 | 1.41 | 0.056 |
| wmt23-cometkiwi-da-xl (sense referència) | 53.89 | 52.13 | 1.76 | [1.38, 2.15] | 0.0000 | 64% | 0.284 | 0.93 | 2.60 | 0.156 |

### Penalitzen les mateixes frases? Spearman de CA − VA entre mètriques

| | Jutge | XCOMET-XL | metricx-24-hybrid-xl-v2p6 ref | metricx-24-hybrid-xl-v2p6 qe | wmt22-cometkiwi-da | wmt23-cometkiwi-da-xl |
|---|---|---|---|---|---|---|
| Jutge | 1.00 | -0.06 | 0.05 | 0.05 | 0.05 | 0.04 |
| XCOMET-XL | -0.06 | 1.00 | 0.09 | 0.11 | 0.16 | 0.39 |
| metricx-24-hybrid-xl-v2p6 ref | 0.05 | 0.09 | 1.00 | 0.69 | 0.17 | 0.18 |
| metricx-24-hybrid-xl-v2p6 qe | 0.05 | 0.11 | 0.69 | 1.00 | 0.19 | 0.19 |
| wmt22-cometkiwi-da | 0.05 | 0.16 | 0.17 | 0.19 | 1.00 | 0.23 |
| wmt23-cometkiwi-da-xl | 0.04 | 0.39 | 0.18 | 0.19 | 0.23 | 1.00 |

### Jutge (Qwen 3.6, GEMBA-ESA amb referència)

| Grup | n | CA | VA | CA − VA | IC 95 % | Wilcoxon p | VA < CA | = | VA > CA |
|---|---|---|---|---|---|---|---|---|---|
| tot | 1000 | 50.42 | 49.44 | 0.97 | [0.12, 1.83] | 0.0633 | 41% | 21% | 38% |
| un | 500 | 52.68 | 52.40 | 0.29 | [-0.91, 1.50] | 0.7252 | 40% | 20% | 40% |
| varis | 500 | 48.15 | 46.49 | 1.66 | [0.44, 2.86] | 0.0226 | 42% | 22% | 37% |

Spearman (CA − VA) ~ trossos canviats en la hipòtesi: rho 0.031, p 0.3206.
Mida de l'efecte aparellada: DE de CA − VA 13.92, dz 0.070.

| Condició | Trossos d'error | Toquen una paraula canviada | Proporció | Esperat per atzar |
|---|---|---|---|---|
| CA | 3115 | 844 | 0.271 | 0.095 |
| VA | 3481 | 1094 | 0.314 | 0.102 |

Formes valencianes canviades per AVLizador més marcades com a error (VA): «a» 108, «vos» 32, «siga» 26, «seua» 22, «sigut» 16, «tindre» 14, «fóra» 12, «d» 11, «xicotet» 10, «meua» 10, «este» 10, «teuladins» 10, «roses» 10, «oblides» 10, «eixir» 9, «dos» 9, «parle» 9, «recorde» 9, «alçar» 8, «haja» 8, «obtindre» 7, «esta» 7, «llavar» 7, «publicau» 7, «faces» 6.

### XCOMET-XL (amb referència)

| Grup | n | CA | VA | CA − VA | IC 95 % | Wilcoxon p | VA < CA | = | VA > CA |
|---|---|---|---|---|---|---|---|---|---|
| tot | 1000 | 71.88 | 70.58 | 1.30 | [1.03, 1.59] | 0.0000 | 63% | 1% | 36% |
| un | 500 | 74.43 | 73.86 | 0.56 | [0.23, 0.88] | 0.0001 | 57% | 2% | 41% |
| varis | 500 | 69.34 | 67.30 | 2.05 | [1.61, 2.50] | 0.0000 | 69% | 0% | 30% |

Spearman (CA − VA) ~ trossos canviats en la hipòtesi: rho 0.184, p 0.0000.
Mida de l'efecte aparellada: DE de CA − VA 4.50, dz 0.290.

| Condició | Trossos d'error | Toquen una paraula canviada | Proporció | Esperat per atzar |
|---|---|---|---|---|
| CA | 2881 | 691 | 0.240 | 0.095 |
| VA | 2948 | 848 | 0.288 | 0.102 |

Formes valencianes canviades per AVLizador més marcades com a error (VA): «a» 96, «vos» 21, «seua» 16, «siga» 16, «fóra» 11, «tindre» 10, «d» 10, «xiques» 9, «eixir» 9, «seues» 8, «parle» 8, «sigut» 8, «haja» 8, «fardatxo» 7, «teuladins» 7, «alçar» 7, «meua» 6, «confies» 6, «estigues» 6, «arena» 6, «este» 6, «llavar» 6, «xicotet» 5, «estiguera» 5, «estos» 5.

### metricx-24-hybrid-xl-v2p6 (ref, amb referència)

| Grup | n | CA | VA | CA − VA | IC 95 % | Wilcoxon p | VA < CA | = | VA > CA |
|---|---|---|---|---|---|---|---|---|---|
| tot | 1000 | 71.37 | 71.18 | 0.20 | [-0.04, 0.43] | 0.8885 | 48% | 0% | 51% |
| un | 500 | 72.31 | 72.08 | 0.22 | [-0.06, 0.53] | 0.3818 | 50% | 0% | 50% |
| varis | 500 | 70.44 | 70.27 | 0.17 | [-0.19, 0.54] | 0.6333 | 47% | 0% | 53% |

Spearman (CA − VA) ~ trossos canviats en la hipòtesi: rho -0.051, p 0.1065.
Mida de l'efecte aparellada: DE de CA − VA 3.79, dz 0.052.

### metricx-24-hybrid-xl-v2p6 (qe, sense referència)

| Grup | n | CA | VA | CA − VA | IC 95 % | Wilcoxon p | VA < CA | = | VA > CA |
|---|---|---|---|---|---|---|---|---|---|
| tot | 1000 | 71.93 | 71.23 | 0.70 | [0.39, 1.02] | 0.0578 | 52% | 0% | 48% |
| un | 500 | 72.59 | 72.13 | 0.47 | [0.10, 0.84] | 0.1586 | 52% | 0% | 47% |
| varis | 500 | 71.27 | 70.34 | 0.93 | [0.43, 1.47] | 0.1631 | 51% | 0% | 49% |

Spearman (CA − VA) ~ trossos canviats en la hipòtesi: rho -0.026, p 0.4035.
Mida de l'efecte aparellada: DE de CA − VA 5.15, dz 0.136.

### wmt22-cometkiwi-da (sense referència)

| Grup | n | CA | VA | CA − VA | IC 95 % | Wilcoxon p | VA < CA | = | VA > CA |
|---|---|---|---|---|---|---|---|---|---|
| tot | 1000 | 70.79 | 69.73 | 1.06 | [0.81, 1.30] | 0.0000 | 62% | 0% | 38% |
| un | 500 | 71.33 | 70.63 | 0.70 | [0.40, 1.01] | 0.0000 | 62% | 0% | 38% |
| varis | 500 | 70.25 | 68.84 | 1.41 | [1.02, 1.83] | 0.0000 | 62% | 0% | 38% |

Spearman (CA − VA) ~ trossos canviats en la hipòtesi: rho 0.056, p 0.0778.
Mida de l'efecte aparellada: DE de CA − VA 4.01, dz 0.263.

### wmt23-cometkiwi-da-xl (sense referència)

| Grup | n | CA | VA | CA − VA | IC 95 % | Wilcoxon p | VA < CA | = | VA > CA |
|---|---|---|---|---|---|---|---|---|---|
| tot | 1000 | 53.89 | 52.13 | 1.76 | [1.38, 2.15] | 0.0000 | 64% | 0% | 36% |
| un | 500 | 54.42 | 53.50 | 0.93 | [0.51, 1.35] | 0.0000 | 59% | 0% | 41% |
| varis | 500 | 53.36 | 50.76 | 2.60 | [1.98, 3.23] | 0.0000 | 69% | 0% | 31% |

Spearman (CA − VA) ~ trossos canviats en la hipòtesi: rho 0.156, p 0.0000.
Mida de l'efecte aparellada: DE de CA − VA 6.19, dz 0.284.

### Control: mètriques de superfície (corpus)

| Condició | BLEU | chrF | TER |
|---|---|---|---|
| CA | 38.43 | 63.06 | 46.20 |
| VA | 38.37 | 62.98 | 46.42 |
