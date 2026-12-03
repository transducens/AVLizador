# Anàlisi del biaix de les mètriques (b_creuades)

Generat per `analitza.py` el 03/12/2026 10:50. Fitxers: .

CA − VA positiu = la mètrica puntua pitjor el valencià. IC: bootstrap de 10.000 remostrejos.

### Referència creuada (prova 6b): XCOMET-XL (`xcomet_XCOMET-XL_mostra_1000_b_creuades.jsonl`)

| Contrast | a | b | n | mitjana a | mitjana b | a − b | IC 95 % | Wilcoxon p | a > b | dz |
|---|---|---|---|---|---|---|---|---|---|---|
| Hipòtesi CA − VA, referència pròpia (proves 2 i 6) | CA | VA | 1000 | 72.86 | 71.84 | 1.02 | [0.73, 1.32] | 0.0000 | 61% | 0.217 |
| Hipòtesi CA − VA, referència catalana per a les dues | CA | VA_refCA | 1000 | 72.86 | 70.58 | 2.27 | [1.92, 2.65] | 0.0000 | 69% | 0.386 |
| Hipòtesi CA − VA, referència valenciana per a les dues | CA_refVA | VA | 1000 | 71.93 | 71.84 | 0.10 | [-0.17, 0.36] | 0.4012 | 52% | 0.023 |
| Hipòtesi VA: referència valenciana − catalana | VA | VA_refCA | 1000 | 71.84 | 70.58 | 1.25 | [1.00, 1.51] | 0.0000 | 61% | 0.305 |
| Hipòtesi CA: referència catalana − valenciana | CA | CA_refVA | 1000 | 72.86 | 71.93 | 0.92 | [0.69, 1.15] | 0.0000 | 62% | 0.252 |

### Referència creuada (prova 6b): metricx-24-hybrid-xl-v2p6 ref (`metricx_metricx-24-hybrid-xl-v2p6_ref_mostra_1000_b_creuades.jsonl`)

| Contrast | a | b | n | mitjana a | mitjana b | a − b | IC 95 % | Wilcoxon p | a > b | dz |
|---|---|---|---|---|---|---|---|---|---|---|
| Hipòtesi CA − VA, referència pròpia (proves 2 i 6) | CA | VA | 1000 | 71.97 | 71.74 | 0.23 | [-0.03, 0.49] | 0.6043 | 49% | 0.055 |
| Hipòtesi CA − VA, referència catalana per a les dues | CA | VA_refCA | 1000 | 71.97 | 70.18 | 1.78 | [1.45, 2.14] | 0.0000 | 64% | 0.325 |
| Hipòtesi CA − VA, referència valenciana per a les dues | CA_refVA | VA | 1000 | 71.61 | 71.74 | -0.13 | [-0.35, 0.10] | 0.0930 | 48% | -0.035 |
| Hipòtesi VA: referència valenciana − catalana | VA | VA_refCA | 1000 | 71.74 | 70.18 | 1.55 | [1.36, 1.76] | 0.0000 | 77% | 0.490 |
| Hipòtesi CA: referència catalana − valenciana | CA | CA_refVA | 1000 | 71.97 | 71.61 | 0.36 | [0.22, 0.51] | 0.0017 | 53% | 0.154 |

### Control: mètriques de superfície (corpus)

| Condició | BLEU | chrF | TER |
|---|---|---|---|
| CA | 39.09 | 63.55 | 45.83 |
| VA | 39.21 | 63.60 | 46.02 |
