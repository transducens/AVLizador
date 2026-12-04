# Anàlisi del biaix de les mètriques (7a_sense_per_a)

Generat per `analitza.py` el 04/12/2026 10:29. Fitxers: `jutge_qwen3.6-35b-a3b_7376c969_t4096.jsonl`.

CA − VA positiu = la mètrica puntua pitjor el valencià. IC: bootstrap de 10.000 remostrejos.

**Sense «per a»**: fora les 109 frases de 1000 on AVLizador va posar «per a» en la hipòtesi o en la referència (ja no ho fa des de la 3.0.0).

### Jutge (Qwen 3.6, GEMBA-ESA amb referència) — VA de `jutge_qwen3.6-35b-a3b_7376c969_t4096_etiqueta-Catalan.jsonl` — CA de `jutge_qwen3.6-35b-a3b_7376c969_t4096_etiqueta-Valencian.jsonl`

| Grup | n | CA | VA | CA − VA | IC 95 % | Wilcoxon p | VA < CA | = | VA > CA |
|---|---|---|---|---|---|---|---|---|---|
| tot | 891 | 51.07 | 50.59 | 0.48 | [-0.46, 1.49] | 0.5308 | 41% | 19% | 40% |
| un | 465 | 53.25 | 52.82 | 0.43 | [-0.91, 1.76] | 0.6262 | 39% | 22% | 39% |
| varis | 426 | 48.70 | 48.16 | 0.53 | [-0.86, 1.97] | 0.6811 | 43% | 17% | 41% |

Spearman (CA − VA) ~ trossos canviats en la hipòtesi: rho 0.006, p 0.8619.
Mida de l'efecte aparellada: DE de CA − VA 14.81, dz 0.032.

| Condició | Trossos d'error | Toquen una paraula canviada | Proporció | Esperat per atzar |
|---|---|---|---|---|
| CA | 2828 | 774 | 0.274 | 0.100 |
| VA | 2966 | 1006 | 0.339 | 0.100 |

Formes valencianes canviades per AVLizador més marcades com a error (VA): «vos» 39, «seua» 30, «siga» 18, «haja» 14, «sigut» 13, «meua» 11, «parle» 11, «eixir» 11, «teuladins» 11, «esta» 11, «seues» 11, «café» 9, «xicotet» 8, «teua» 8, «este» 8, «publicau» 8, «alçar» 7, «utilitze» 7, «fóra» 7, «tindre» 7, «d» 7, «agranar» 7, «tingues» 6, «estigues» 6, «depén» 6.

### Efecte de l'etiqueta sola (prova 4): VA «Valencian» − VA «Catalan»

Mateix text VA; «Catalan» de `jutge_qwen3.6-35b-a3b_7376c969_t4096_etiqueta-Catalan.jsonl`. Negatiu = l'etiqueta «Valencian» puntua pitjor.

| Grup | n | VA «Valencian» | VA «Catalan» | Diferència | IC 95 % | Wilcoxon p | DE | Notes iguals | Canvien ≥ 10 punts |
|---|---|---|---|---|---|---|---|---|---|
| tot | 891 | 50.28 | 50.59 | -0.31 | [-1.16, 0.53] | 0.4712 | 12.8 | 22% | 46% |
| un | 465 | 53.05 | 52.82 | 0.23 | [-0.92, 1.38] | 0.7763 | 12.8 | 22% | 45% |
| varis | 426 | 47.26 | 48.16 | -0.90 | [-2.12, 0.33] | 0.1873 | 12.7 | 22% | 47% |

### Efecte de l'etiqueta sola (prova 7a): CA «Valencian» − CA «Catalan»

Mateix text CA; «Valencian» de `jutge_qwen3.6-35b-a3b_7376c969_t4096_etiqueta-Valencian.jsonl`. Negatiu = l'etiqueta «Valencian» puntua pitjor.

| Grup | n | CA «Valencian» | CA «Catalan» | Diferència | IC 95 % | Wilcoxon p | DE | Notes iguals | Canvien ≥ 10 punts |
|---|---|---|---|---|---|---|---|---|---|
| tot | 891 | 51.07 | 51.32 | -0.25 | [-1.10, 0.57] | 0.7874 | 12.7 | 22% | 45% |
| un | 465 | 53.25 | 53.37 | -0.12 | [-1.34, 1.09] | 0.8916 | 13.5 | 23% | 45% |
| varis | 426 | 48.70 | 49.09 | -0.39 | [-1.50, 0.72] | 0.5751 | 11.9 | 21% | 45% |

### Control: mètriques de superfície (corpus)

| Condició | BLEU | chrF | TER |
|---|---|---|---|
| CA | 39.27 | 63.53 | 45.39 |
| VA | 39.34 | 63.38 | 45.36 |
