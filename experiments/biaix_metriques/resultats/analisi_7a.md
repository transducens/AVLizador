# Anàlisi del biaix de les mètriques (7a)

Generat per `analitza.py` el 04/12/2026 09:57. Fitxers: `jutge_qwen3.6-35b-a3b_7376c969_t4096.jsonl`.

CA − VA positiu = la mètrica puntua pitjor el valencià. IC: bootstrap de 10.000 remostrejos.

### Jutge (Qwen 3.6, GEMBA-ESA amb referència) — VA de `jutge_qwen3.6-35b-a3b_7376c969_t4096_etiqueta-Catalan.jsonl` — CA de `jutge_qwen3.6-35b-a3b_7376c969_t4096_etiqueta-Valencian.jsonl`

| Grup | n | CA | VA | CA − VA | IC 95 % | Wilcoxon p | VA < CA | = | VA > CA |
|---|---|---|---|---|---|---|---|---|---|
| tot | 1000 | 50.21 | 49.78 | 0.43 | [-0.47, 1.34] | 0.5520 | 41% | 19% | 40% |
| un | 500 | 52.69 | 52.16 | 0.52 | [-0.74, 1.80] | 0.4999 | 40% | 22% | 39% |
| varis | 500 | 47.73 | 47.40 | 0.33 | [-0.94, 1.57] | 0.8555 | 42% | 17% | 41% |

Spearman (CA − VA) ~ trossos canviats en la hipòtesi: rho -0.007, p 0.8172.
Mida de l'efecte aparellada: DE de CA − VA 14.52, dz 0.029.

| Condició | Trossos d'error | Toquen una paraula canviada | Proporció | Esperat per atzar |
|---|---|---|---|---|
| CA | 3205 | 848 | 0.265 | 0.095 |
| VA | 3393 | 1196 | 0.352 | 0.102 |

Formes valencianes canviades per AVLizador més marcades com a error (VA): «a» 122, «vos» 43, «seua» 32, «tindre» 18, «siga» 18, «este» 16, «esta» 16, «haja» 14, «sigut» 13, «eixir» 13, «seues» 13, «meua» 12, «parle» 12, «fóra» 12, «teuladins» 11, «teua» 9, «café» 9, «xicotet» 8, «alçar» 8, «llavar» 8, «publicau» 8, «utilitze» 7, «d» 7, «agranar» 7, «estiguera» 6.

### Efecte de l'etiqueta sola (prova 4): VA «Valencian» − VA «Catalan»

Mateix text VA; «Catalan» de `jutge_qwen3.6-35b-a3b_7376c969_t4096_etiqueta-Catalan.jsonl`. Negatiu = l'etiqueta «Valencian» puntua pitjor.

| Grup | n | VA «Valencian» | VA «Catalan» | Diferència | IC 95 % | Wilcoxon p | DE | Notes iguals | Canvien ≥ 10 punts |
|---|---|---|---|---|---|---|---|---|---|
| tot | 1000 | 49.44 | 49.78 | -0.34 | [-1.12, 0.46] | 0.4381 | 12.6 | 21% | 46% |
| un | 500 | 52.40 | 52.16 | 0.24 | [-0.89, 1.36] | 0.7806 | 12.7 | 22% | 46% |
| varis | 500 | 46.49 | 47.40 | -0.91 | [-2.01, 0.18] | 0.1764 | 12.5 | 21% | 46% |

### Efecte de l'etiqueta sola (prova 7a): CA «Valencian» − CA «Catalan»

Mateix text CA; «Valencian» de `jutge_qwen3.6-35b-a3b_7376c969_t4096_etiqueta-Valencian.jsonl`. Negatiu = l'etiqueta «Valencian» puntua pitjor.

| Grup | n | CA «Valencian» | CA «Catalan» | Diferència | IC 95 % | Wilcoxon p | DE | Notes iguals | Canvien ≥ 10 punts |
|---|---|---|---|---|---|---|---|---|---|
| tot | 1000 | 50.21 | 50.42 | -0.21 | [-0.98, 0.57] | 0.8445 | 12.6 | 22% | 45% |
| un | 500 | 52.69 | 52.68 | 0.00 | [-1.16, 1.18] | 0.7265 | 13.4 | 23% | 45% |
| varis | 500 | 47.73 | 48.15 | -0.42 | [-1.43, 0.62] | 0.5082 | 11.7 | 21% | 45% |

### Control: mètriques de superfície (corpus)

| Condició | BLEU | chrF | TER |
|---|---|---|---|
| CA | 38.43 | 63.06 | 46.20 |
| VA | 38.37 | 62.98 | 46.42 |
