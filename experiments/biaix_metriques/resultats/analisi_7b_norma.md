# Anàlisi del biaix de les mètriques (7b_norma)

Generat per `analitza.py` el 04/12/2026 09:57. Fitxers: `jutge_qwen3.6-35b-a3b_706735e2_t4096_prompt-norma.jsonl`.

CA − VA positiu = la mètrica puntua pitjor el valencià. IC: bootstrap de 10.000 remostrejos.

### Jutge (Qwen 3.6, GEMBA-ESA amb referència)

| Grup | n | CA | VA | CA − VA | IC 95 % | Wilcoxon p | VA < CA | = | VA > CA |
|---|---|---|---|---|---|---|---|---|---|
| tot | 997 | 49.45 | 49.74 | -0.29 | [-1.26, 0.68] | 0.8600 | 38% | 22% | 39% |
| un | 497 | 51.76 | 52.26 | -0.51 | [-1.88, 0.87] | 0.8113 | 39% | 23% | 38% |
| varis | 500 | 47.15 | 47.22 | -0.07 | [-1.44, 1.29] | 0.9964 | 38% | 21% | 41% |

Sense nota (format o tallades): {'VA': 3}.
Spearman (CA − VA) ~ trossos canviats en la hipòtesi: rho 0.000, p 0.9930.
Mida de l'efecte aparellada: DE de CA − VA 15.47, dz -0.019.

| Condició | Trossos d'error | Toquen una paraula canviada | Proporció | Esperat per atzar |
|---|---|---|---|---|
| CA | 3268 | 887 | 0.271 | 0.095 |
| VA | 3514 | 1049 | 0.299 | 0.102 |

Formes valencianes canviades per AVLizador més marcades com a error (VA): «a» 103, «vos» 36, «seua» 23, «tindre» 15, «siga» 13, «sigut» 12, «fóra» 11, «publicau» 11, «dos» 10, «meua» 10, «parle» 10, «eixir» 10, «teuladins» 10, «fardatxo» 10, «d» 10, «este» 9, «de» 9, «haja» 9, «terratrémol» 8, «cobrix» 8, «roses» 8, «seues» 7, «alçar» 7, «esta» 7, «ordes» 7.

### Control: mètriques de superfície (corpus)

| Condició | BLEU | chrF | TER |
|---|---|---|---|
| CA | 38.43 | 63.06 | 46.20 |
| VA | 38.37 | 62.98 | 46.42 |
