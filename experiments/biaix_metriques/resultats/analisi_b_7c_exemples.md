# Anàlisi del biaix de les mètriques (b_7c_exemples)

Generat per `analitza.py` el 04/12/2026 09:57. Fitxers: `jutge_qwen3.6-35b-a3b_7527a4f2_t4096_mostra_1000_b_prompt-exemples.jsonl`.

CA − VA positiu = la mètrica puntua pitjor el valencià. IC: bootstrap de 10.000 remostrejos.

### Jutge (Qwen 3.6, GEMBA-ESA amb referència)

| Grup | n | CA | VA | CA − VA | IC 95 % | Wilcoxon p | VA < CA | = | VA > CA |
|---|---|---|---|---|---|---|---|---|---|
| tot | 1000 | 52.91 | 53.10 | -0.19 | [-1.02, 0.65] | 0.3967 | 38% | 22% | 40% |
| un | 500 | 54.47 | 54.51 | -0.04 | [-1.16, 1.07] | 0.8968 | 39% | 21% | 39% |
| varis | 500 | 51.36 | 51.69 | -0.34 | [-1.58, 0.92] | 0.1937 | 36% | 23% | 42% |

Spearman (CA − VA) ~ trossos canviats en la hipòtesi: rho -0.048, p 0.1290.
Mida de l'efecte aparellada: DE de CA − VA 13.47, dz -0.014.

| Condició | Trossos d'error | Toquen una paraula canviada | Proporció | Esperat per atzar |
|---|---|---|---|---|
| CA | 2235 | 580 | 0.260 | 0.095 |
| VA | 2163 | 662 | 0.306 | 0.102 |

Formes valencianes canviades per AVLizador més marcades com a error (VA): «a» 71, «vos» 17, «siga» 12, «seua» 10, «tindre» 9, «sigut» 9, «l» 8, «haguera» 6, «fóra» 6, «eres» 6, «faça» 6, «vosté» 6, «llavar» 6, «eixir» 6, «faena» 6, «d» 6, «mantindre» 5, «este» 5, «xiquets» 5, «servicis» 5, «faces» 5, «desenrotllament» 5, «es» 5, «mitat» 4, «penses» 4.

### Control: mètriques de superfície (corpus)

| Condició | BLEU | chrF | TER |
|---|---|---|---|
| CA | 39.09 | 63.55 | 45.83 |
| VA | 39.21 | 63.60 | 46.02 |
