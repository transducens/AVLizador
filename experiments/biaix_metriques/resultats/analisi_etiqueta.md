# Anàlisi del biaix de les mètriques (etiqueta)

Generat per `analitza.py` el 01/12/2026 15:48. Fitxers: `jutge_qwen3.6-35b-a3b_7376c969_t4096.jsonl`, `xcomet_XCOMET-XL.jsonl`.

CA − VA positiu = la mètrica puntua pitjor el valencià. IC: bootstrap de 10.000 remostrejos.

### Jutge (Qwen 3.6, GEMBA-ESA amb referència) — VA de `jutge_qwen3.6-35b-a3b_7376c969_t4096_etiqueta-Catalan.jsonl`

| Grup | n | CA | VA | CA − VA | IC 95 % | Wilcoxon p | VA < CA | = | VA > CA |
|---|---|---|---|---|---|---|---|---|---|
| tot | 1000 | 50.42 | 49.78 | 0.64 | [-0.24, 1.51] | 0.2258 | 42% | 19% | 40% |
| un | 500 | 52.68 | 52.16 | 0.52 | [-0.74, 1.78] | 0.4728 | 39% | 21% | 40% |
| varis | 500 | 48.15 | 47.40 | 0.75 | [-0.48, 1.97] | 0.3152 | 44% | 17% | 39% |

Spearman (CA − VA) ~ trossos canviats en la hipòtesi: rho 0.012, p 0.7035.

| Condició | Trossos d'error | Toquen una paraula canviada | Proporció | Esperat per atzar |
|---|---|---|---|---|
| CA | 3115 | 844 | 0.271 | 0.095 |
| VA | 3393 | 1196 | 0.352 | 0.102 |

Formes valencianes canviades per AVLizador més marcades com a error (VA): «a» 122, «vos» 43, «seua» 32, «tindre» 18, «siga» 18, «este» 16, «esta» 16, «haja» 14, «sigut» 13, «eixir» 13, «seues» 13, «meua» 12, «parle» 12, «fóra» 12, «teuladins» 11, «teua» 9, «café» 9, «xicotet» 8, «alçar» 8, «llavar» 8, «publicau» 8, «utilitze» 7, «d» 7, «agranar» 7, «estiguera» 6.

### XCOMET-XL (amb referència)

| Grup | n | CA | VA | CA − VA | IC 95 % | Wilcoxon p | VA < CA | = | VA > CA |
|---|---|---|---|---|---|---|---|---|---|
| tot | 1000 | 71.88 | 70.58 | 1.30 | [1.03, 1.59] | 0.0000 | 63% | 1% | 36% |
| un | 500 | 74.43 | 73.86 | 0.56 | [0.23, 0.88] | 0.0001 | 57% | 2% | 41% |
| varis | 500 | 69.34 | 67.30 | 2.05 | [1.61, 2.50] | 0.0000 | 69% | 0% | 30% |

Spearman (CA − VA) ~ trossos canviats en la hipòtesi: rho 0.184, p 0.0000.

| Condició | Trossos d'error | Toquen una paraula canviada | Proporció | Esperat per atzar |
|---|---|---|---|---|
| CA | 2881 | 691 | 0.240 | 0.095 |
| VA | 2948 | 848 | 0.288 | 0.102 |

Formes valencianes canviades per AVLizador més marcades com a error (VA): «a» 96, «vos» 21, «seua» 16, «siga» 16, «fóra» 11, «tindre» 10, «d» 10, «xiques» 9, «eixir» 9, «seues» 8, «parle» 8, «sigut» 8, «haja» 8, «fardatxo» 7, «teuladins» 7, «alçar» 7, «meua» 6, «confies» 6, «estigues» 6, «arena» 6, «este» 6, «llavar» 6, «xicotet» 5, «estiguera» 5, «estos» 5.

### Efecte de l'etiqueta sola (prova 4): VA «Valencian» − VA «Catalan»

Mateix text VA; «Catalan» de `jutge_qwen3.6-35b-a3b_7376c969_t4096_etiqueta-Catalan.jsonl`. Negatiu = l'etiqueta «Valencian» puntua pitjor.

| Grup | n | VA «Valencian» | VA «Catalan» | Diferència | IC 95 % | Wilcoxon p | DE | Notes iguals | Canvien ≥ 10 punts |
|---|---|---|---|---|---|---|---|---|---|
| tot | 1000 | 49.44 | 49.78 | -0.34 | [-1.12, 0.46] | 0.4381 | 12.6 | 21% | 46% |
| un | 500 | 52.40 | 52.16 | 0.24 | [-0.89, 1.36] | 0.7806 | 12.7 | 22% | 46% |
| varis | 500 | 46.49 | 47.40 | -0.91 | [-2.01, 0.18] | 0.1764 | 12.5 | 21% | 46% |

### Control: mètriques de superfície (corpus)

| Condició | BLEU | chrF | TER |
|---|---|---|---|
| CA | 38.43 | 63.06 | 46.20 |
| VA | 38.37 | 62.98 | 46.42 |
