# Anàlisi del biaix de les mètriques (7c_exemples_sense_per_a)

Generat per `analitza.py` el 04/12/2026 10:29. Fitxers: `jutge_qwen3.6-35b-a3b_7527a4f2_t4096_prompt-exemples.jsonl`.

CA − VA positiu = la mètrica puntua pitjor el valencià. IC: bootstrap de 10.000 remostrejos.

**Sense «per a»**: fora les 109 frases de 1000 on AVLizador va posar «per a» en la hipòtesi o en la referència (ja no ho fa des de la 3.0.0).

### Jutge (Qwen 3.6, GEMBA-ESA amb referència)

| Grup | n | CA | VA | CA − VA | IC 95 % | Wilcoxon p | VA < CA | = | VA > CA |
|---|---|---|---|---|---|---|---|---|---|
| tot | 891 | 51.93 | 52.97 | -1.04 | [-1.92, -0.17] | 0.0066 | 36% | 21% | 43% |
| un | 465 | 53.51 | 54.34 | -0.83 | [-2.05, 0.34] | 0.1506 | 37% | 21% | 42% |
| varis | 426 | 50.20 | 51.48 | -1.27 | [-2.57, 0.00] | 0.0160 | 35% | 21% | 43% |

Spearman (CA − VA) ~ trossos canviats en la hipòtesi: rho -0.017, p 0.6067.
Mida de l'efecte aparellada: DE de CA − VA 13.41, dz -0.078.

| Condició | Trossos d'error | Toquen una paraula canviada | Proporció | Esperat per atzar |
|---|---|---|---|---|
| CA | 1895 | 536 | 0.283 | 0.100 |
| VA | 1821 | 552 | 0.303 | 0.100 |

Formes valencianes canviades per AVLizador més marcades com a error (VA): «siga» 16, «seua» 15, «vos» 14, «haja» 8, «teuladins» 7, «sigut» 6, «alçar» 6, «d» 6, «xicotet» 5, «meua» 5, «parle» 5, «estigues» 5, «de» 5, «dos» 5, «estiguera» 4, «verdader» 4, «estos» 4, «teua» 4, «l» 4, «mantindre» 4, «arena» 4, «fóra» 4, «café» 4, «eixir» 4, «tindre» 4.

### Control: mètriques de superfície (corpus)

| Condició | BLEU | chrF | TER |
|---|---|---|---|
| CA | 39.27 | 63.53 | 45.39 |
| VA | 39.34 | 63.38 | 45.36 |
