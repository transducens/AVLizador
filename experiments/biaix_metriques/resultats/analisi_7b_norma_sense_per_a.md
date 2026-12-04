# Anàlisi del biaix de les mètriques (7b_norma_sense_per_a)

Generat per `analitza.py` el 04/12/2026 10:29. Fitxers: `jutge_qwen3.6-35b-a3b_706735e2_t4096_prompt-norma.jsonl`.

CA − VA positiu = la mètrica puntua pitjor el valencià. IC: bootstrap de 10.000 remostrejos.

**Sense «per a»**: fora les 109 frases de 1000 on AVLizador va posar «per a» en la hipòtesi o en la referència (ja no ho fa des de la 3.0.0).

### Jutge (Qwen 3.6, GEMBA-ESA amb referència)

| Grup | n | CA | VA | CA − VA | IC 95 % | Wilcoxon p | VA < CA | = | VA > CA |
|---|---|---|---|---|---|---|---|---|---|
| tot | 888 | 50.27 | 50.56 | -0.28 | [-1.30, 0.75] | 0.8669 | 39% | 22% | 39% |
| un | 462 | 52.31 | 53.03 | -0.73 | [-2.12, 0.68] | 0.5505 | 38% | 24% | 38% |
| varis | 426 | 48.06 | 47.87 | 0.19 | [-1.27, 1.65] | 0.6996 | 39% | 20% | 40% |

Sense nota (format o tallades): {'VA': 3}.
Spearman (CA − VA) ~ trossos canviats en la hipòtesi: rho 0.019, p 0.5802.
Mida de l'efecte aparellada: DE de CA − VA 15.39, dz -0.018.

| Condició | Trossos d'error | Toquen una paraula canviada | Proporció | Esperat per atzar |
|---|---|---|---|---|
| CA | 2893 | 807 | 0.279 | 0.100 |
| VA | 3062 | 888 | 0.290 | 0.100 |

Formes valencianes canviades per AVLizador més marcades com a error (VA): «vos» 28, «seua» 21, «siga» 13, «sigut» 12, «publicau» 11, «teuladins» 10, «fardatxo» 10, «meua» 9, «eixir» 9, «de» 9, «d» 9, «haja» 9, «dos» 8, «terratrémol» 8, «parle» 8, «cobrix» 8, «fóra» 8, «roses» 8, «seues» 7, «arena» 7, «tindre» 7, «prejuís» 7, «esta» 6, «alçar» 6, «sèptim» 6.

### Control: mètriques de superfície (corpus)

| Condició | BLEU | chrF | TER |
|---|---|---|---|
| CA | 39.27 | 63.53 | 45.39 |
| VA | 39.34 | 63.38 | 45.36 |
