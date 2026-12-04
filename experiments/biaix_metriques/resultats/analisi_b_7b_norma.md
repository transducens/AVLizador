# Anàlisi del biaix de les mètriques (b_7b_norma)

Generat per `analitza.py` el 04/12/2026 09:57. Fitxers: `jutge_qwen3.6-35b-a3b_706735e2_t4096_mostra_1000_b_prompt-norma.jsonl`.

CA − VA positiu = la mètrica puntua pitjor el valencià. IC: bootstrap de 10.000 remostrejos.

### Jutge (Qwen 3.6, GEMBA-ESA amb referència)

| Grup | n | CA | VA | CA − VA | IC 95 % | Wilcoxon p | VA < CA | = | VA > CA |
|---|---|---|---|---|---|---|---|---|---|
| tot | 998 | 50.67 | 50.24 | 0.44 | [-0.51, 1.42] | 0.5796 | 41% | 20% | 39% |
| un | 499 | 52.41 | 52.19 | 0.22 | [-1.14, 1.61] | 0.8335 | 40% | 21% | 39% |
| varis | 499 | 48.94 | 48.28 | 0.65 | [-0.73, 2.08] | 0.5676 | 42% | 19% | 39% |

Sense nota (format o tallades): {'CA': 2}.
Spearman (CA − VA) ~ trossos canviats en la hipòtesi: rho 0.012, p 0.7149.
Mida de l'efecte aparellada: DE de CA − VA 15.71, dz 0.028.

| Condició | Trossos d'error | Toquen una paraula canviada | Proporció | Esperat per atzar |
|---|---|---|---|---|
| CA | 3301 | 814 | 0.247 | 0.095 |
| VA | 3664 | 1035 | 0.282 | 0.102 |

Formes valencianes canviades per AVLizador més marcades com a error (VA): «a» 112, «vos» 27, «tindre» 18, «servicis» 17, «seua» 12, «siga» 12, «llavar» 11, «eres» 10, «done» 10, «sigut» 10, «haguera» 9, «creïlles» 9, «este» 9, «comité» 9, «mantindre» 8, «ací» 8, «puga» 8, «eixir» 8, «l» 8, «dos» 8, «seues» 8, «faena» 8, «d» 8, «meua» 7, «faça» 7.

### Control: mètriques de superfície (corpus)

| Condició | BLEU | chrF | TER |
|---|---|---|---|
| CA | 39.09 | 63.55 | 45.83 |
| VA | 39.21 | 63.60 | 46.02 |
