# Anàlisi del biaix de les mètriques (b_etiqueta)

Generat per `analitza.py` el 02/12/2026 08:17. Fitxers: `jutge_qwen3.6-35b-a3b_7376c969_t4096_mostra_1000_b.jsonl`, `xcomet_XCOMET-XL_mostra_1000_b.jsonl`.

CA − VA positiu = la mètrica puntua pitjor el valencià. IC: bootstrap de 10.000 remostrejos.

### Jutge (Qwen 3.6, GEMBA-ESA amb referència) — VA de `jutge_qwen3.6-35b-a3b_7376c969_t4096_mostra_1000_b_etiqueta-Catalan.jsonl`

| Grup | n | CA | VA | CA − VA | IC 95 % | Wilcoxon p | VA < CA | = | VA > CA |
|---|---|---|---|---|---|---|---|---|---|
| tot | 1000 | 52.34 | 50.60 | 1.74 | [0.83, 2.66] | 0.0003 | 44% | 19% | 37% |
| un | 500 | 54.13 | 53.42 | 0.71 | [-0.51, 1.98] | 0.2398 | 41% | 19% | 40% |
| varis | 500 | 50.54 | 47.78 | 2.76 | [1.48, 4.07] | 0.0001 | 47% | 19% | 34% |

Spearman (CA − VA) ~ trossos canviats en la hipòtesi: rho 0.058, p 0.0674.

| Condició | Trossos d'error | Toquen una paraula canviada | Proporció | Esperat per atzar |
|---|---|---|---|---|
| CA | 3124 | 787 | 0.252 | 0.095 |
| VA | 3476 | 1150 | 0.331 | 0.102 |

Formes valencianes canviades per AVLizador més marcades com a error (VA): «a» 113, «vos» 23, «sigut» 22, «tindre» 21, «seua» 20, «siga» 17, «esta» 13, «servicis» 12, «faena» 12, «comité» 11, «eixir» 11, «haguera» 10, «teua» 10, «defendre» 10, «faça» 9, «vosté» 8, «mantindre» 8, «fóra» 8, «subcomité» 8, «xiquets» 8, «meua» 8, «jugau» 8, «creïlles» 7, «eres» 7, «desenrotllar» 7.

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

### Efecte de l'etiqueta sola (prova 4): VA «Valencian» − VA «Catalan»

Mateix text VA; «Catalan» de `jutge_qwen3.6-35b-a3b_7376c969_t4096_mostra_1000_b_etiqueta-Catalan.jsonl`. Negatiu = l'etiqueta «Valencian» puntua pitjor.

| Grup | n | VA «Valencian» | VA «Catalan» | Diferència | IC 95 % | Wilcoxon p | DE | Notes iguals | Canvien ≥ 10 punts |
|---|---|---|---|---|---|---|---|---|---|
| tot | 1000 | 51.47 | 50.60 | 0.87 | [0.03, 1.69] | 0.0124 | 13.4 | 21% | 49% |
| un | 500 | 53.58 | 53.42 | 0.16 | [-1.03, 1.38] | 0.3682 | 13.9 | 21% | 50% |
| varis | 500 | 49.36 | 47.78 | 1.57 | [0.44, 2.70] | 0.0080 | 12.9 | 20% | 48% |

### Control: mètriques de superfície (corpus)

| Condició | BLEU | chrF | TER |
|---|---|---|---|
| CA | 39.09 | 63.55 | 45.83 |
| VA | 39.21 | 63.60 | 46.02 |
