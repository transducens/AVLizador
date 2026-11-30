# Anàlisi del biaix de les mètriques

Generat per `analitza.py` el 30/11/2026 08:21. Fitxers: `jutge_qwen3.6-35b-a3b_7376c969_t4096.jsonl`, `xcomet_XCOMET-XL.jsonl`.

CA − VA positiu = la mètrica puntua pitjor el valencià. IC: bootstrap de 10.000 remostrejos.

### Jutge (Qwen 3.6, GEMBA-ESA amb referència)

| Grup | n | CA | VA | CA − VA | IC 95 % | Wilcoxon p | VA < CA | = | VA > CA |
|---|---|---|---|---|---|---|---|---|---|
| tot | 1000 | 50.42 | 49.44 | 0.97 | [0.12, 1.83] | 0.0633 | 41% | 21% | 38% |
| un | 500 | 52.68 | 52.40 | 0.29 | [-0.91, 1.50] | 0.7252 | 40% | 20% | 40% |
| varis | 500 | 48.15 | 46.49 | 1.66 | [0.44, 2.86] | 0.0226 | 42% | 22% | 37% |

Spearman (CA − VA) ~ trossos canviats en la hipòtesi: rho 0.031, p 0.3206.

| Condició | Trossos d'error | Toquen una paraula canviada | Proporció | Esperat per atzar |
|---|---|---|---|---|
| CA | 3115 | 844 | 0.271 | 0.095 |
| VA | 3481 | 1094 | 0.314 | 0.102 |

Formes valencianes canviades per AVLizador més marcades com a error (VA): «a» 108, «vos» 32, «siga» 26, «seua» 22, «sigut» 16, «tindre» 14, «fóra» 12, «d» 11, «xicotet» 10, «meua» 10, «este» 10, «teuladins» 10, «roses» 10, «oblides» 10, «eixir» 9, «dos» 9, «parle» 9, «recorde» 9, «alçar» 8, «haja» 8, «obtindre» 7, «esta» 7, «llavar» 7, «publicau» 7, «faces» 6.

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

### Control: mètriques de superfície (corpus)

| Condició | BLEU | chrF | TER |
|---|---|---|---|
| CA | 38.43 | 63.06 | 46.20 |
| VA | 38.37 | 62.98 | 46.42 |
