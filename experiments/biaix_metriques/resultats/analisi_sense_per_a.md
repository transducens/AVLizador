# Anàlisi del biaix de les mètriques (sense_per_a)

Generat per `analitza.py` el 04/12/2026 10:28. Fitxers: `jutge_qwen3.6-35b-a3b_7376c969_t4096.jsonl`, `xcomet_XCOMET-XL.jsonl`, `metricx_metricx-24-hybrid-xl-v2p6_ref.jsonl`, `metricx_metricx-24-hybrid-xl-v2p6_qe.jsonl`, `cometkiwi_wmt22-cometkiwi-da.jsonl`, `cometkiwi_wmt23-cometkiwi-da-xl.jsonl`.

CA − VA positiu = la mètrica puntua pitjor el valencià. IC: bootstrap de 10.000 remostrejos.

**Sense «per a»**: fora les 109 frases de 1000 on AVLizador va posar «per a» en la hipòtesi o en la referència (ja no ho fa des de la 3.0.0).

### Resum (totes les frases)

| Mètrica | CA | VA | CA − VA | IC 95 % | Wilcoxon p | VA < CA | dz | 1 canvi | ≥ 2 canvis | Spearman rho |
|---|---|---|---|---|---|---|---|---|---|---|
| Jutge (Qwen 3.6, GEMBA-ESA amb referència) | 51.32 | 50.28 | 1.04 | [0.12, 1.98] | 0.0535 | 41% | 0.074 | 0.32 | 1.83 | 0.028 |
| XCOMET-XL (amb referència) | 72.55 | 71.28 | 1.27 | [0.97, 1.58] | 0.0000 | 62% | 0.277 | 0.52 | 2.10 | 0.194 |
| metricx-24-hybrid-xl-v2p6 (ref, amb referència) | 71.95 | 71.68 | 0.28 | [0.02, 0.54] | 0.4035 | 49% | 0.072 | 0.22 | 0.34 | -0.019 |
| metricx-24-hybrid-xl-v2p6 (qe, sense referència) | 72.22 | 71.43 | 0.78 | [0.44, 1.14] | 0.0175 | 52% | 0.148 | 0.51 | 1.08 | -0.005 |
| wmt22-cometkiwi-da (sense referència) | 71.06 | 69.91 | 1.14 | [0.88, 1.42] | 0.0000 | 63% | 0.278 | 0.73 | 1.59 | 0.088 |
| wmt23-cometkiwi-da-xl (sense referència) | 54.28 | 52.44 | 1.84 | [1.44, 2.27] | 0.0000 | 65% | 0.295 | 0.97 | 2.79 | 0.177 |

### Penalitzen les mateixes frases? Spearman de CA − VA entre mètriques

| | Jutge | XCOMET-XL | metricx-24-hybrid-xl-v2p6 ref | metricx-24-hybrid-xl-v2p6 qe | wmt22-cometkiwi-da | wmt23-cometkiwi-da-xl |
|---|---|---|---|---|---|---|
| Jutge | 1.00 | -0.05 | 0.06 | 0.04 | 0.05 | 0.03 |
| XCOMET-XL | -0.05 | 1.00 | 0.11 | 0.12 | 0.18 | 0.40 |
| metricx-24-hybrid-xl-v2p6 ref | 0.06 | 0.11 | 1.00 | 0.69 | 0.14 | 0.16 |
| metricx-24-hybrid-xl-v2p6 qe | 0.04 | 0.12 | 0.69 | 1.00 | 0.17 | 0.18 |
| wmt22-cometkiwi-da | 0.05 | 0.18 | 0.14 | 0.17 | 1.00 | 0.22 |
| wmt23-cometkiwi-da-xl | 0.03 | 0.40 | 0.16 | 0.18 | 0.22 | 1.00 |

### Jutge (Qwen 3.6, GEMBA-ESA amb referència)

| Grup | n | CA | VA | CA − VA | IC 95 % | Wilcoxon p | VA < CA | = | VA > CA |
|---|---|---|---|---|---|---|---|---|---|
| tot | 891 | 51.32 | 50.28 | 1.04 | [0.12, 1.98] | 0.0535 | 41% | 21% | 38% |
| un | 465 | 53.37 | 53.05 | 0.32 | [-0.92, 1.57] | 0.6438 | 39% | 21% | 40% |
| varis | 426 | 49.09 | 47.26 | 1.83 | [0.48, 3.21] | 0.0216 | 42% | 22% | 36% |

Spearman (CA − VA) ~ trossos canviats en la hipòtesi: rho 0.028, p 0.4078.
Mida de l'efecte aparellada: DE de CA − VA 14.02, dz 0.074.

| Condició | Trossos d'error | Toquen una paraula canviada | Proporció | Esperat per atzar |
|---|---|---|---|---|
| CA | 2734 | 770 | 0.282 | 0.100 |
| VA | 3067 | 932 | 0.304 | 0.100 |

Formes valencianes canviades per AVLizador més marcades com a error (VA): «vos» 28, «siga» 26, «seua» 21, «sigut» 16, «xicotet» 10, «meua» 10, «teuladins» 10, «fóra» 10, «roses» 10, «oblides» 10, «d» 9, «recorde» 9, «eixir» 8, «parle» 8, «haja» 8, «alçar» 7, «dos» 7, «tindre» 7, «publicau» 7, «faces» 6, «tingues» 6, «esta» 6, «este» 6, «café» 6, «desenrotllament» 6.

### XCOMET-XL (amb referència)

| Grup | n | CA | VA | CA − VA | IC 95 % | Wilcoxon p | VA < CA | = | VA > CA |
|---|---|---|---|---|---|---|---|---|---|
| tot | 891 | 72.55 | 71.28 | 1.27 | [0.97, 1.58] | 0.0000 | 62% | 1% | 36% |
| un | 465 | 74.84 | 74.32 | 0.52 | [0.18, 0.86] | 0.0007 | 56% | 2% | 42% |
| varis | 426 | 70.05 | 67.95 | 2.10 | [1.60, 2.60] | 0.0000 | 69% | 0% | 31% |

Spearman (CA − VA) ~ trossos canviats en la hipòtesi: rho 0.194, p 0.0000.
Mida de l'efecte aparellada: DE de CA − VA 4.60, dz 0.277.

| Condició | Trossos d'error | Toquen una paraula canviada | Proporció | Esperat per atzar |
|---|---|---|---|---|
| CA | 2512 | 629 | 0.250 | 0.100 |
| VA | 2552 | 712 | 0.279 | 0.100 |

Formes valencianes canviades per AVLizador més marcades com a error (VA): «vos» 17, «siga» 16, «seua» 13, «seues» 8, «sigut» 8, «eixir» 8, «haja» 8, «d» 8, «parle» 7, «fardatxo» 7, «teuladins» 7, «fóra» 7, «meua» 6, «xiques» 6, «alçar» 6, «confies» 6, «estigues» 6, «xicotet» 5, «estos» 5, «fera» 5, «arena» 5, «este» 5, «tindre» 5, «estiguera» 4, «estrela» 4.

### metricx-24-hybrid-xl-v2p6 (ref, amb referència)

| Grup | n | CA | VA | CA − VA | IC 95 % | Wilcoxon p | VA < CA | = | VA > CA |
|---|---|---|---|---|---|---|---|---|---|
| tot | 891 | 71.95 | 71.68 | 0.28 | [0.02, 0.54] | 0.4035 | 49% | 0% | 51% |
| un | 465 | 72.60 | 72.37 | 0.22 | [-0.08, 0.53] | 0.4412 | 50% | 0% | 50% |
| varis | 426 | 71.25 | 70.91 | 0.34 | [-0.06, 0.75] | 0.6126 | 49% | 0% | 51% |

Spearman (CA − VA) ~ trossos canviats en la hipòtesi: rho -0.019, p 0.5702.
Mida de l'efecte aparellada: DE de CA − VA 3.88, dz 0.072.

### metricx-24-hybrid-xl-v2p6 (qe, sense referència)

| Grup | n | CA | VA | CA − VA | IC 95 % | Wilcoxon p | VA < CA | = | VA > CA |
|---|---|---|---|---|---|---|---|---|---|
| tot | 891 | 72.22 | 71.43 | 0.78 | [0.44, 1.14] | 0.0175 | 52% | 0% | 48% |
| un | 465 | 72.74 | 72.23 | 0.51 | [0.14, 0.90] | 0.1432 | 52% | 0% | 47% |
| varis | 426 | 71.64 | 70.56 | 1.08 | [0.51, 1.70] | 0.0528 | 52% | 0% | 48% |

Spearman (CA − VA) ~ trossos canviats en la hipòtesi: rho -0.005, p 0.8788.
Mida de l'efecte aparellada: DE de CA − VA 5.28, dz 0.148.

### wmt22-cometkiwi-da (sense referència)

| Grup | n | CA | VA | CA − VA | IC 95 % | Wilcoxon p | VA < CA | = | VA > CA |
|---|---|---|---|---|---|---|---|---|---|
| tot | 891 | 71.06 | 69.91 | 1.14 | [0.88, 1.42] | 0.0000 | 63% | 0% | 37% |
| un | 465 | 71.58 | 70.85 | 0.73 | [0.41, 1.06] | 0.0000 | 62% | 0% | 38% |
| varis | 426 | 70.48 | 68.89 | 1.59 | [1.17, 2.05] | 0.0000 | 65% | 0% | 35% |

Spearman (CA − VA) ~ trossos canviats en la hipòtesi: rho 0.088, p 0.0087.
Mida de l'efecte aparellada: DE de CA − VA 4.12, dz 0.278.

### wmt23-cometkiwi-da-xl (sense referència)

| Grup | n | CA | VA | CA − VA | IC 95 % | Wilcoxon p | VA < CA | = | VA > CA |
|---|---|---|---|---|---|---|---|---|---|
| tot | 891 | 54.28 | 52.44 | 1.84 | [1.44, 2.27] | 0.0000 | 65% | 0% | 34% |
| un | 465 | 54.76 | 53.79 | 0.97 | [0.52, 1.43] | 0.0000 | 60% | 0% | 40% |
| varis | 426 | 53.76 | 50.97 | 2.79 | [2.12, 3.49] | 0.0000 | 72% | 0% | 28% |

Spearman (CA − VA) ~ trossos canviats en la hipòtesi: rho 0.177, p 0.0000.
Mida de l'efecte aparellada: DE de CA − VA 6.25, dz 0.295.

### Control: mètriques de superfície (corpus)

| Condició | BLEU | chrF | TER |
|---|---|---|---|
| CA | 39.27 | 63.53 | 45.39 |
| VA | 39.34 | 63.38 | 45.36 |
