# Anàlisi del biaix de les mètriques (b_7b_norma_sense_per_a)

Generat per `analitza.py` el 04/12/2026 10:29. Fitxers: `jutge_qwen3.6-35b-a3b_706735e2_t4096_mostra_1000_b_prompt-norma.jsonl`.

CA − VA positiu = la mètrica puntua pitjor el valencià. IC: bootstrap de 10.000 remostrejos.

**Sense «per a»**: fora les 116 frases de 1000 on AVLizador va posar «per a» en la hipòtesi o en la referència (ja no ho fa des de la 3.0.0).

### Jutge (Qwen 3.6, GEMBA-ESA amb referència)

| Grup | n | CA | VA | CA − VA | IC 95 % | Wilcoxon p | VA < CA | = | VA > CA |
|---|---|---|---|---|---|---|---|---|---|
| tot | 882 | 50.86 | 50.39 | 0.47 | [-0.57, 1.52] | 0.5853 | 41% | 20% | 39% |
| un | 460 | 52.86 | 52.57 | 0.29 | [-1.11, 1.73] | 0.7711 | 40% | 21% | 39% |
| varis | 422 | 48.68 | 48.02 | 0.66 | [-0.87, 2.20] | 0.6315 | 41% | 20% | 39% |

Sense nota (format o tallades): {'CA': 2}.
Spearman (CA − VA) ~ trossos canviats en la hipòtesi: rho 0.008, p 0.8060.
Mida de l'efecte aparellada: DE de CA − VA 15.78, dz 0.030.

| Condició | Trossos d'error | Toquen una paraula canviada | Proporció | Esperat per atzar |
|---|---|---|---|---|
| CA | 2895 | 756 | 0.261 | 0.100 |
| VA | 3195 | 867 | 0.271 | 0.099 |

Formes valencianes canviades per AVLizador més marcades com a error (VA): «vos» 25, «tindre» 15, «servicis» 15, «seua» 12, «siga» 11, «eres» 10, «done» 10, «creïlles» 9, «comité» 9, «llavar» 9, «haguera» 8, «puga» 8, «ací» 8, «eixir» 8, «sigut» 8, «faena» 8, «d» 8, «meua» 7, «faça» 7, «jugau» 7, «penses» 7, «faces» 7, «li» 7, «prompte» 7, «l» 7.

### Control: mètriques de superfície (corpus)

| Condició | BLEU | chrF | TER |
|---|---|---|---|
| CA | 39.46 | 63.75 | 45.25 |
| VA | 39.48 | 63.73 | 45.27 |
