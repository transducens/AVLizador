# Anàlisi del biaix de les mètriques (b_7a)

Generat per `analitza.py` el 04/12/2026 09:57. Fitxers: `jutge_qwen3.6-35b-a3b_7376c969_t4096_mostra_1000_b.jsonl`.

CA − VA positiu = la mètrica puntua pitjor el valencià. IC: bootstrap de 10.000 remostrejos.

### Jutge (Qwen 3.6, GEMBA-ESA amb referència) — VA de `jutge_qwen3.6-35b-a3b_7376c969_t4096_mostra_1000_b_etiqueta-Catalan.jsonl` — CA de `jutge_qwen3.6-35b-a3b_7376c969_t4096_mostra_1000_b_etiqueta-Valencian.jsonl`

| Grup | n | CA | VA | CA − VA | IC 95 % | Wilcoxon p | VA < CA | = | VA > CA |
|---|---|---|---|---|---|---|---|---|---|
| tot | 1000 | 52.25 | 50.60 | 1.65 | [0.72, 2.57] | 0.0005 | 44% | 20% | 36% |
| un | 500 | 53.76 | 53.42 | 0.34 | [-0.98, 1.66] | 0.5070 | 41% | 22% | 37% |
| varis | 500 | 50.74 | 47.78 | 2.95 | [1.69, 4.26] | 0.0000 | 47% | 18% | 35% |

Spearman (CA − VA) ~ trossos canviats en la hipòtesi: rho 0.068, p 0.0322.
Mida de l'efecte aparellada: DE de CA − VA 14.77, dz 0.112.

| Condició | Trossos d'error | Toquen una paraula canviada | Proporció | Esperat per atzar |
|---|---|---|---|---|
| CA | 3322 | 802 | 0.241 | 0.095 |
| VA | 3476 | 1150 | 0.331 | 0.102 |

Formes valencianes canviades per AVLizador més marcades com a error (VA): «a» 113, «vos» 23, «sigut» 22, «tindre» 21, «seua» 20, «siga» 17, «esta» 13, «servicis» 12, «faena» 12, «comité» 11, «eixir» 11, «haguera» 10, «teua» 10, «defendre» 10, «faça» 9, «vosté» 8, «mantindre» 8, «fóra» 8, «subcomité» 8, «xiquets» 8, «meua» 8, «jugau» 8, «creïlles» 7, «eres» 7, «desenrotllar» 7.

### Efecte de l'etiqueta sola (prova 4): VA «Valencian» − VA «Catalan»

Mateix text VA; «Catalan» de `jutge_qwen3.6-35b-a3b_7376c969_t4096_mostra_1000_b_etiqueta-Catalan.jsonl`. Negatiu = l'etiqueta «Valencian» puntua pitjor.

| Grup | n | VA «Valencian» | VA «Catalan» | Diferència | IC 95 % | Wilcoxon p | DE | Notes iguals | Canvien ≥ 10 punts |
|---|---|---|---|---|---|---|---|---|---|
| tot | 1000 | 51.47 | 50.60 | 0.87 | [0.03, 1.69] | 0.0124 | 13.4 | 21% | 49% |
| un | 500 | 53.58 | 53.42 | 0.16 | [-1.03, 1.38] | 0.3682 | 13.9 | 21% | 50% |
| varis | 500 | 49.36 | 47.78 | 1.57 | [0.44, 2.70] | 0.0080 | 12.9 | 20% | 48% |

### Efecte de l'etiqueta sola (prova 7a): CA «Valencian» − CA «Catalan»

Mateix text CA; «Valencian» de `jutge_qwen3.6-35b-a3b_7376c969_t4096_mostra_1000_b_etiqueta-Valencian.jsonl`. Negatiu = l'etiqueta «Valencian» puntua pitjor.

| Grup | n | CA «Valencian» | CA «Catalan» | Diferència | IC 95 % | Wilcoxon p | DE | Notes iguals | Canvien ≥ 10 punts |
|---|---|---|---|---|---|---|---|---|---|
| tot | 1000 | 52.25 | 52.34 | -0.09 | [-0.89, 0.73] | 0.8888 | 13.1 | 21% | 47% |
| un | 500 | 53.76 | 54.13 | -0.37 | [-1.59, 0.86] | 0.6515 | 13.9 | 22% | 47% |
| varis | 500 | 50.74 | 50.54 | 0.19 | [-0.87, 1.26] | 0.7776 | 12.2 | 20% | 47% |

### Control: mètriques de superfície (corpus)

| Condició | BLEU | chrF | TER |
|---|---|---|---|
| CA | 39.09 | 63.55 | 45.83 |
| VA | 39.21 | 63.60 | 46.02 |
