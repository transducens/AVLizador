# Anàlisi del biaix de les mètriques (creuades)

Generat per `analitza.py` el 03/12/2026 10:50. Fitxers: .

CA − VA positiu = la mètrica puntua pitjor el valencià. IC: bootstrap de 10.000 remostrejos.

### Referència creuada (prova 6b): XCOMET-XL (`xcomet_XCOMET-XL_creuades.jsonl`)

| Contrast | a | b | n | mitjana a | mitjana b | a − b | IC 95 % | Wilcoxon p | a > b | dz |
|---|---|---|---|---|---|---|---|---|---|---|
| Hipòtesi CA − VA, referència pròpia (proves 2 i 6) | CA | VA | 1000 | 71.88 | 70.58 | 1.30 | [1.03, 1.59] | 0.0000 | 63% | 0.290 |
| Hipòtesi CA − VA, referència catalana per a les dues | CA | VA_refCA | 1000 | 71.88 | 69.63 | 2.25 | [1.92, 2.59] | 0.0000 | 69% | 0.417 |
| Hipòtesi CA − VA, referència valenciana per a les dues | CA_refVA | VA | 1000 | 70.98 | 70.58 | 0.40 | [0.11, 0.68] | 0.0006 | 54% | 0.085 |
| Hipòtesi VA: referència valenciana − catalana | VA | VA_refCA | 1000 | 70.58 | 69.63 | 0.95 | [0.73, 1.17] | 0.0000 | 60% | 0.261 |
| Hipòtesi CA: referència catalana − valenciana | CA | CA_refVA | 1000 | 71.88 | 70.98 | 0.91 | [0.69, 1.14] | 0.0000 | 62% | 0.249 |

### Referència creuada (prova 6b): metricx-24-hybrid-xl-v2p6 ref (`metricx_metricx-24-hybrid-xl-v2p6_ref_creuades.jsonl`)

| Contrast | a | b | n | mitjana a | mitjana b | a − b | IC 95 % | Wilcoxon p | a > b | dz |
|---|---|---|---|---|---|---|---|---|---|---|
| Hipòtesi CA − VA, referència pròpia (proves 2 i 6) | CA | VA | 1000 | 71.37 | 71.18 | 0.20 | [-0.04, 0.43] | 0.8885 | 48% | 0.052 |
| Hipòtesi CA − VA, referència catalana per a les dues | CA | VA_refCA | 1000 | 71.37 | 69.65 | 1.72 | [1.42, 2.02] | 0.0000 | 64% | 0.352 |
| Hipòtesi CA − VA, referència valenciana per a les dues | CA_refVA | VA | 1000 | 71.07 | 71.18 | -0.11 | [-0.33, 0.12] | 0.0021 | 45% | -0.030 |
| Hipòtesi VA: referència valenciana − catalana | VA | VA_refCA | 1000 | 71.18 | 69.65 | 1.53 | [1.33, 1.73] | 0.0000 | 77% | 0.470 |
| Hipòtesi CA: referència catalana − valenciana | CA | CA_refVA | 1000 | 71.37 | 71.07 | 0.31 | [0.17, 0.45] | 0.0009 | 52% | 0.138 |

### Control: mètriques de superfície (corpus)

| Condició | BLEU | chrF | TER |
|---|---|---|---|
| CA | 38.43 | 63.06 | 46.20 |
| VA | 38.37 | 62.98 | 46.42 |
