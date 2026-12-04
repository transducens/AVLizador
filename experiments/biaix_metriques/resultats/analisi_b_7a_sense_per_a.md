# Anàlisi del biaix de les mètriques (b_7a_sense_per_a)

Generat per `analitza.py` el 04/12/2026 10:29. Fitxers: `jutge_qwen3.6-35b-a3b_7376c969_t4096_mostra_1000_b.jsonl`.

CA − VA positiu = la mètrica puntua pitjor el valencià. IC: bootstrap de 10.000 remostrejos.

**Sense «per a»**: fora les 116 frases de 1000 on AVLizador va posar «per a» en la hipòtesi o en la referència (ja no ho fa des de la 3.0.0).

### Jutge (Qwen 3.6, GEMBA-ESA amb referència) — VA de `jutge_qwen3.6-35b-a3b_7376c969_t4096_mostra_1000_b_etiqueta-Catalan.jsonl` — CA de `jutge_qwen3.6-35b-a3b_7376c969_t4096_mostra_1000_b_etiqueta-Valencian.jsonl`

| Grup | n | CA | VA | CA − VA | IC 95 % | Wilcoxon p | VA < CA | = | VA > CA |
|---|---|---|---|---|---|---|---|---|---|
| tot | 884 | 52.48 | 50.86 | 1.62 | [0.62, 2.62] | 0.0030 | 44% | 19% | 37% |
| un | 461 | 54.29 | 53.89 | 0.40 | [-0.97, 1.77] | 0.4835 | 41% | 22% | 37% |
| varis | 423 | 50.50 | 47.55 | 2.95 | [1.51, 4.42] | 0.0004 | 47% | 17% | 36% |

Spearman (CA − VA) ~ trossos canviats en la hipòtesi: rho 0.051, p 0.1311.
Mida de l'efecte aparellada: DE de CA − VA 15.11, dz 0.107.

| Condició | Trossos d'error | Toquen una paraula canviada | Proporció | Esperat per atzar |
|---|---|---|---|---|
| CA | 2895 | 743 | 0.257 | 0.100 |
| VA | 3027 | 976 | 0.322 | 0.099 |

Formes valencianes canviades per AVLizador més marcades com a error (VA): «vos» 21, «seua» 20, «sigut» 20, «tindre» 19, «siga» 16, «esta» 13, «faena» 12, «comité» 11, «eixir» 11, «teua» 10, «servicis» 10, «haguera» 9, «faça» 9, «fóra» 8, «subcomité» 8, «xiquets» 8, «meua» 8, «jugau» 8, «creïlles» 7, «vosté» 7, «eres» 7, «estiga» 7, «done» 6, «defendre» 6, «faces» 6.

### Efecte de l'etiqueta sola (prova 4): VA «Valencian» − VA «Catalan»

Mateix text VA; «Catalan» de `jutge_qwen3.6-35b-a3b_7376c969_t4096_mostra_1000_b_etiqueta-Catalan.jsonl`. Negatiu = l'etiqueta «Valencian» puntua pitjor.

| Grup | n | VA «Valencian» | VA «Catalan» | Diferència | IC 95 % | Wilcoxon p | DE | Notes iguals | Canvien ≥ 10 punts |
|---|---|---|---|---|---|---|---|---|---|
| tot | 884 | 51.79 | 50.86 | 0.93 | [0.02, 1.82] | 0.0141 | 13.7 | 20% | 50% |
| un | 461 | 54.35 | 53.89 | 0.46 | [-0.82, 1.78] | 0.1624 | 14.1 | 21% | 51% |
| varis | 423 | 48.99 | 47.55 | 1.43 | [0.20, 2.69] | 0.0369 | 13.2 | 19% | 48% |

### Efecte de l'etiqueta sola (prova 7a): CA «Valencian» − CA «Catalan»

Mateix text CA; «Valencian» de `jutge_qwen3.6-35b-a3b_7376c969_t4096_mostra_1000_b_etiqueta-Valencian.jsonl`. Negatiu = l'etiqueta «Valencian» puntua pitjor.

| Grup | n | CA «Valencian» | CA «Catalan» | Diferència | IC 95 % | Wilcoxon p | DE | Notes iguals | Canvien ≥ 10 punts |
|---|---|---|---|---|---|---|---|---|---|
| tot | 884 | 52.48 | 52.78 | -0.30 | [-1.17, 0.56] | 0.4877 | 13.1 | 21% | 48% |
| un | 461 | 54.29 | 54.59 | -0.31 | [-1.61, 1.00] | 0.7261 | 14.1 | 22% | 48% |
| varis | 423 | 50.50 | 50.79 | -0.29 | [-1.44, 0.87] | 0.5310 | 12.0 | 20% | 48% |

### Control: mètriques de superfície (corpus)

| Condició | BLEU | chrF | TER |
|---|---|---|---|
| CA | 39.46 | 63.75 | 45.25 |
| VA | 39.48 | 63.73 | 45.27 |
