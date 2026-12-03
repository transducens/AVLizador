# Anàlisi del biaix de les mètriques (creuades)

Generat per `analitza.py` el 03/12/2026 11:44. Fitxers: .

CA − VA positiu = la mètrica puntua pitjor el valencià. IC: bootstrap de 10.000 remostrejos.

### Referència creuada (prova 6b): XCOMET-XL (`xcomet_XCOMET-XL_creuades.jsonl`)

| Contrast | a | b | n | mitjana a | mitjana b | a − b | IC 95 % | Wilcoxon p | a > b | dz |
|---|---|---|---|---|---|---|---|---|---|---|
| Hipòtesi CA − VA, referència pròpia (proves 2 i 6) | CA | VA | 1000 | 71.88 | 70.58 | 1.30 | [1.03, 1.59] | 0.0000 | 63% | 0.290 |
| Hipòtesi CA − VA, referència catalana per a les dues | CA | VA_refCA | 1000 | 71.88 | 69.63 | 2.25 | [1.92, 2.59] | 0.0000 | 69% | 0.417 |
| Hipòtesi CA − VA, referència valenciana per a les dues | CA_refVA | VA | 1000 | 70.98 | 70.58 | 0.40 | [0.11, 0.68] | 0.0006 | 54% | 0.085 |
| Hipòtesi VA: referència valenciana − catalana | VA | VA_refCA | 1000 | 70.58 | 69.63 | 0.95 | [0.73, 1.17] | 0.0000 | 60% | 0.261 |
| Hipòtesi CA: referència catalana − valenciana | CA | CA_refVA | 1000 | 71.88 | 70.98 | 0.91 | [0.69, 1.14] | 0.0000 | 62% | 0.249 |

Què es mou en canviar la referència (a posteriori; «no es mou» = |Δ| ≤ 1 punts):

| Hipòtesi | Canvi de referència | Mitjana Δ | Mediana Δ | Puja | Baixa | Puja > 1 | Baixa > 1 | No es mou |
|---|---|---|---|---|---|---|---|---|
| CA | catalana → valenciana | -0.91 | -0.24 | 36% | 62% | 15% | 33% | 52% |
| VA | valenciana → catalana | -0.95 | -0.26 | 39% | 60% | 17% | 34% | 49% |

Les dues alhora (referències intercanviades): CA no es mou / VA no es mou 35%; CA baixa / VA baixa 17%; CA no es mou / VA baixa 11%; CA baixa / VA no es mou 9%; CA baixa / VA puja 7%; CA no es mou / VA puja 6%; CA puja / VA baixa 6%; CA puja / VA no es mou 6%; CA puja / VA puja 3%.

Bretxa CA − VA: amb les referències pròpies +1.30; amb les dues intercanviades +1.35.

### Referència creuada (prova 6b): metricx-24-hybrid-xl-v2p6 ref (`metricx_metricx-24-hybrid-xl-v2p6_ref_creuades.jsonl`)

| Contrast | a | b | n | mitjana a | mitjana b | a − b | IC 95 % | Wilcoxon p | a > b | dz |
|---|---|---|---|---|---|---|---|---|---|---|
| Hipòtesi CA − VA, referència pròpia (proves 2 i 6) | CA | VA | 1000 | 71.37 | 71.18 | 0.20 | [-0.04, 0.43] | 0.8885 | 48% | 0.052 |
| Hipòtesi CA − VA, referència catalana per a les dues | CA | VA_refCA | 1000 | 71.37 | 69.65 | 1.72 | [1.42, 2.02] | 0.0000 | 64% | 0.352 |
| Hipòtesi CA − VA, referència valenciana per a les dues | CA_refVA | VA | 1000 | 71.07 | 71.18 | -0.11 | [-0.33, 0.12] | 0.0021 | 45% | -0.030 |
| Hipòtesi VA: referència valenciana − catalana | VA | VA_refCA | 1000 | 71.18 | 69.65 | 1.53 | [1.33, 1.73] | 0.0000 | 77% | 0.470 |
| Hipòtesi CA: referència catalana − valenciana | CA | CA_refVA | 1000 | 71.37 | 71.07 | 0.31 | [0.17, 0.45] | 0.0009 | 52% | 0.138 |

Què es mou en canviar la referència (a posteriori; «no es mou» = |Δ| ≤ 1 punts):

| Hipòtesi | Canvi de referència | Mitjana Δ | Mediana Δ | Puja | Baixa | Puja > 1 | Baixa > 1 | No es mou |
|---|---|---|---|---|---|---|---|---|
| CA | catalana → valenciana | -0.31 | -0.04 | 48% | 52% | 17% | 23% | 60% |
| VA | valenciana → catalana | -1.53 | -0.81 | 23% | 77% | 8% | 44% | 48% |

Les dues alhora (referències intercanviades): CA no es mou / VA no es mou 38%; CA no es mou / VA baixa 20%; CA puja / VA baixa 14%; CA baixa / VA baixa 10%; CA baixa / VA no es mou 8%; CA baixa / VA puja 5%; CA puja / VA no es mou 2%; CA no es mou / VA puja 2%; CA puja / VA puja 1%.

Bretxa CA − VA: amb les referències pròpies +0.20; amb les dues intercanviades +1.42.

### Control: mètriques de superfície (corpus)

| Condició | BLEU | chrF | TER |
|---|---|---|---|
| CA | 38.43 | 63.06 | 46.20 |
| VA | 38.37 | 62.98 | 46.42 |
