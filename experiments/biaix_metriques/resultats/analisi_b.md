# Anàlisi del biaix de les mètriques (b)

Generat per `analitza.py` el 30/11/2026 12:41. Fitxers: `jutge_qwen3.6-35b-a3b_7376c969_t4096_mostra_1000_b.jsonl`, `xcomet_XCOMET-XL_mostra_1000_b.jsonl`.

CA − VA positiu = la mètrica puntua pitjor el valencià. IC: bootstrap de 10.000 remostrejos.

### Jutge (Qwen 3.6, GEMBA-ESA amb referència)

| Grup | n | CA | VA | CA − VA | IC 95 % | Wilcoxon p | VA < CA | = | VA > CA |
|---|---|---|---|---|---|---|---|---|---|
| tot | 1000 | 52.34 | 51.47 | 0.87 | [-0.03, 1.80] | 0.1541 | 43% | 20% | 38% |
| un | 500 | 54.13 | 53.58 | 0.55 | [-0.73, 1.86] | 0.5025 | 41% | 20% | 39% |
| varis | 500 | 50.54 | 49.36 | 1.19 | [-0.15, 2.53] | 0.1709 | 44% | 20% | 36% |

Spearman (CA − VA) ~ trossos canviats en la hipòtesi: rho 0.019, p 0.5547.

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

| Condició | Trossos d'error | Toquen una paraula canviada | Proporció | Esperat per atzar |
|---|---|---|---|---|
| CA | 2900 | 673 | 0.232 | 0.095 |
| VA | 2946 | 820 | 0.278 | 0.102 |

Formes valencianes canviades per AVLizador més marcades com a error (VA): «a» 98, «vos» 13, «tindre» 12, «seua» 9, «siga» 9, «eixir» 9, «faena» 9, «fóra» 8, «haguera» 8, «l» 7, «faces» 7, «sigut» 7, «cercar» 6, «eres» 6, «xiquets» 6, «mantindre» 5, «dacsa» 5, «vosté» 5, «este» 5, «firmar» 5, «faça» 5, «xiquet» 5, «jugau» 5, «servicis» 5, «llavar» 5.

### Control: mètriques de superfície (corpus)

| Condició | BLEU | chrF | TER |
|---|---|---|---|
| CA | 39.09 | 63.55 | 45.83 |
| VA | 39.21 | 63.60 | 46.02 |
