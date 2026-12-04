# Anàlisi del biaix de les mètriques (7c_exemples)

Generat per `analitza.py` el 04/12/2026 09:57. Fitxers: `jutge_qwen3.6-35b-a3b_7527a4f2_t4096_prompt-exemples.jsonl`.

CA − VA positiu = la mètrica puntua pitjor el valencià. IC: bootstrap de 10.000 remostrejos.

### Jutge (Qwen 3.6, GEMBA-ESA amb referència)

| Grup | n | CA | VA | CA − VA | IC 95 % | Wilcoxon p | VA < CA | = | VA > CA |
|---|---|---|---|---|---|---|---|---|---|
| tot | 999 | 51.40 | 52.69 | -1.29 | [-2.11, -0.48] | 0.0007 | 35% | 22% | 43% |
| un | 500 | 53.07 | 53.82 | -0.75 | [-1.88, 0.40] | 0.1693 | 37% | 21% | 42% |
| varis | 499 | 49.73 | 51.56 | -1.84 | [-3.01, -0.64] | 0.0007 | 34% | 22% | 44% |

Sense nota (format o tallades): {'VA': 1}.
Spearman (CA − VA) ~ trossos canviats en la hipòtesi: rho -0.040, p 0.2066.
Mida de l'efecte aparellada: DE de CA − VA 13.33, dz -0.097.

| Condició | Trossos d'error | Toquen una paraula canviada | Proporció | Esperat per atzar |
|---|---|---|---|---|
| CA | 2154 | 591 | 0.274 | 0.095 |
| VA | 2062 | 652 | 0.316 | 0.102 |

Formes valencianes canviades per AVLizador més marcades com a error (VA): «a» 69, «vos» 16, «seua» 16, «siga» 16, «tindre» 8, «d» 8, «haja» 8, «teuladins» 7, «alçar» 7, «xicotet» 6, «parle» 6, «este» 6, «sigut» 6, «fóra» 6, «dos» 6, «meua» 5, «verdader» 5, «xiques» 5, «estigues» 5, «de» 5, «arena» 5, «eixir» 5, «estiguera» 4, «estos» 4, «teua» 4.

### Control: mètriques de superfície (corpus)

| Condició | BLEU | chrF | TER |
|---|---|---|---|
| CA | 38.43 | 63.06 | 46.20 |
| VA | 38.37 | 62.98 | 46.42 |
