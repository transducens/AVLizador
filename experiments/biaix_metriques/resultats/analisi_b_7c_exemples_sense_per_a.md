# Anàlisi del biaix de les mètriques (b_7c_exemples_sense_per_a)

Generat per `analitza.py` el 04/12/2026 10:29. Fitxers: `jutge_qwen3.6-35b-a3b_7527a4f2_t4096_mostra_1000_b_prompt-exemples.jsonl`.

CA − VA positiu = la mètrica puntua pitjor el valencià. IC: bootstrap de 10.000 remostrejos.

**Sense «per a»**: fora les 116 frases de 1000 on AVLizador va posar «per a» en la hipòtesi o en la referència (ja no ho fa des de la 3.0.0).

### Jutge (Qwen 3.6, GEMBA-ESA amb referència)

| Grup | n | CA | VA | CA − VA | IC 95 % | Wilcoxon p | VA < CA | = | VA > CA |
|---|---|---|---|---|---|---|---|---|---|
| tot | 884 | 53.03 | 53.12 | -0.10 | [-0.99, 0.81] | 0.4376 | 38% | 22% | 40% |
| un | 461 | 54.80 | 54.95 | -0.15 | [-1.31, 1.02] | 0.8948 | 39% | 21% | 40% |
| varis | 423 | 51.09 | 51.13 | -0.04 | [-1.38, 1.34] | 0.3339 | 36% | 23% | 41% |

Spearman (CA − VA) ~ trossos canviats en la hipòtesi: rho -0.042, p 0.2123.
Mida de l'efecte aparellada: DE de CA − VA 13.56, dz -0.007.

| Condició | Trossos d'error | Toquen una paraula canviada | Proporció | Esperat per atzar |
|---|---|---|---|---|
| CA | 1968 | 538 | 0.273 | 0.100 |
| VA | 1890 | 564 | 0.298 | 0.099 |

Formes valencianes canviades per AVLizador més marcades com a error (VA): «vos» 14, «siga» 12, «seua» 10, «sigut» 9, «tindre» 8, «l» 7, «haguera» 6, «fóra» 6, «eres» 6, «faça» 6, «eixir» 6, «faena» 6, «d» 6, «xiquets» 5, «servicis» 5, «faces» 5, «desenrotllament» 5, «es» 5, «este» 4, «mitat» 4, «vosté» 4, «llavar» 4, «penses» 4, «prompte» 4, «estiga» 4.

### Control: mètriques de superfície (corpus)

| Condició | BLEU | chrF | TER |
|---|---|---|---|
| CA | 39.46 | 63.75 | 45.25 |
| VA | 39.48 | 63.73 | 45.27 |
