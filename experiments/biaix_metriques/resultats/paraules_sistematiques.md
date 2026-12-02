# Formes valencianes que el jutge marca com a error (tandes A i B)

Generat per `frases_marcades.py`. Per a cada aparició d'un canvi d'AVLizador,
**només VA** = el jutge marca la forma valenciana (passada VA-val, etiqueta
«Valencian»; o VA-cat, etiqueta «Catalan») i NO marca la catalana en la mateixa
frase (passada CA). És el candidat a error mal posat: cal revisar-ho a mà, perquè
AVLizador també pot equivocar-se. **Tots dos** = el jutge marca la paraula en les
dues versions (el problema sol ser la frase). % A / % B = «només VA-val» sobre les
aparicions de cada tanda: si és alt en les dues, la marca és habitual, no casual.
**Excés** = «només VA» − «només CA»: «només CA» és el cas simètric (el jutge marca una
versió i no l'altra per atzar), així que l'excés és el que es deu al valencià.
**Dirigida** = algun tros que toca el canvi té 3 paraules o menys (el jutge assenyala la
paraula); si no, el tros cobrix mitja frase i toca la paraula de passada. Ordenat per dirigides.
Les insercions («∅ → a») no es poden marcar en CA i compten sempre com a «només VA».
Les frases i les explicacions del jutge, en `paraules.html` (dades fora de git, G8).

## Resum

| Tanda | Aparicions de canvis | Només VA-val | dirigides | Tots dos | Només CA | Només VA-cat | dirigides |
|---|---|---|---|---|---|---|---|
| A | 1656 | 262 (16 %) | 156 | 605 | 120 | 315 (19 %) | 202 |
| B | 1664 | 283 (17 %) | 176 | 565 | 138 | 332 (20 %) | 217 |
| A+B | 3320 | 545 (16 %) | 332 | 1170 | 258 | 647 (19 %) | 419 |

## Per fenomen (agrupació aproximada per la forma de les paraules), ordenat per % d'excés

| Fenomen | n A+B | Només VA-val | dirigides | Només CA | **Excés VA-val** | % A | % B | Només VA-cat (dirigides) | Només CA (VA-cat) | **Excés VA-cat** | Tots dos | Categoria principal VA-val |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| per a | 190 | 124 (65 %) | 43 | 0 | +124 (65 %) | 68 % | 63 % | 133 (51) | 0 | +133 (70 %) | 0 | fluency/grammar |
| participi sigut | 28 | 9 (32 %) | 5 | 0 | +9 (32 %) | 27 % | 35 % | 12 (8) | 1 | +11 (39 %) | 12 | fluency/grammar |
| dos / dues | 14 | 4 (29 %) | 2 | 0 | +4 (29 %) | 29 % | 29 % | 2 (1) | 0 | +2 (14 %) | 7 | accuracy/mistranslation |
| 2a pl. -eu → -au | 33 | 10 (30 %) | 9 | 1 | +9 (27 %) | 35 % | 25 % | 12 (10) | 2 | +10 (30 %) | 7 | fluency/grammar |
| pronoms febles | 56 | 17 (30 %) | 8 | 5 | +12 (21 %) | 34 % | 25 % | 15 (10) | 3 | +12 (21 %) | 23 | fluency/grammar |
| 1a persona (-o) | 86 | 15 (17 %) | 9 | 7 | +8 (9 %) | 8 % | 26 % | 19 (13) | 4 | +15 (17 %) | 33 | accuracy/mistranslation |
| demostratius | 68 | 10 (15 %) | 8 | 4 | +6 (9 %) | 11 % | 19 % | 23 (19) | 4 | +19 (28 %) | 16 | accuracy/mistranslation |
| lèxic i altres | 1016 | 135 (13 %) | 97 | 80 | +55 (5 %) | 12 % | 15 % | 141 (104) | 58 | +83 (8 %) | 379 | accuracy/mistranslation |
| accent (è → é) | 229 | 23 (10 %) | 20 | 11 | +12 (5 %) | 12 % | 9 % | 28 (24) | 14 | +14 (6 %) | 97 | accuracy/mistranslation |
| subjuntiu present | 647 | 80 (12 %) | 53 | 54 | +26 (4 %) | 13 % | 12 % | 96 (66) | 52 | +44 (7 %) | 252 | accuracy/mistranslation |
| incoatius | 306 | 46 (15 %) | 32 | 34 | +12 (4 %) | 15 % | 15 % | 58 (42) | 16 | +42 (14 %) | 90 | fluency/grammar |
| diverses paraules | 154 | 25 (16 %) | 20 | 19 | +6 (4 %) | 11 % | 20 % | 30 (22) | 23 | +7 (5 %) | 69 | accuracy/mistranslation |
| participis -ert → -it | 37 | 5 (14 %) | 3 | 4 | +1 (3 %) | 12 % | 15 % | 2 (1) | 3 | -1 (-3 %) | 8 | accuracy/mistranslation |
| subjuntiu imperfet | 274 | 24 (9 %) | 18 | 19 | +5 (2 %) | 8 % | 9 % | 34 (21) | 19 | +15 (5 %) | 102 | accuracy/mistranslation |
| possessius | 119 | 13 (11 %) | 4 | 12 | +1 (1 %) | 11 % | 11 % | 31 (19) | 3 | +28 (24 %) | 46 | accuracy/mistranslation |
| infinitiu -re | 63 | 5 (8 %) | 1 | 8 | -3 (-5 %) | 11 % | 6 % | 11 (8) | 11 | +0 (0 %) | 29 | accuracy/mistranslation |

## Parelles (n A+B ≥ 5 o «només VA-val» ≥ 3), ordenades per «només VA-val» dirigides

| Parella (CA → VA) | Fenomen | n A+B | Només VA-val A+B | dirigides | Només CA | Excés VA-val | % A | % B | Només VA-cat A+B (dirigides) | Excés VA-cat | Tots dos (VA-val) | Categoria principal VA-val | Major / minor VA-val | XCOMET X-VA / X-CA |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ∅ → a (inserció) | per a | 190 | 124 (65 %) | 43 | 0 | +124 | 68 % | 63 % | 133 (51) | +133 | 0 | fluency/grammar | 67 / 83 | 131 / 0 |
| us → vos | pronoms febles | 52 | 13 (25 %) | 6 | 5 | +8 | 32 % | 14 % | 11 (8) | +8 | 23 | fluency/grammar | 28 / 21 | 30 / 22 |
| estat → sigut | participi sigut | 28 | 9 (32 %) | 5 | 0 | +9 | 27 % | 35 % | 12 (8) | +11 | 12 | fluency/grammar | 18 / 16 | 15 / 14 |
| aquesta → esta | demostratius | 23 | 5 (22 %) | 5 | 0 | +5 | 23 % | 20 % | 15 (13) | +15 | 5 | fluency/grammar | 2 / 10 | 7 / 6 |
| fos → fóra | subjuntiu imperfet | 22 | 5 (23 %) | 4 | 1 | +4 | 23 % | 22 % | 7 (4) | +5 | 10 | accuracy/mistranslation | 10 / 9 | 19 / 20 |
| serveis → servicis | lèxic i altres | 12 | 4 (33 %) | 4 | 0 | +4 | 0 % | 44 % | 4 (4) | +4 | 6 | accuracy/mistranslation | 3 / 9 | 6 / 6 |
| escombrar → agranar | lèxic i altres | 5 | 4 (80 %) | 4 | 0 | +4 | 50 % | 100 % | 4 (4) | +4 | 1 | fluency/grammar | 3 / 3 | 5 / 5 |
| publiqueu → publicau | 2a pl. -eu → -au | 5 | 4 (80 %) | 4 | 0 | +4 | 75 % | 100 % | 4 (4) | +4 | 1 | fluency/grammar | 5 / 4 | 4 / 4 |
| aquest → este | demostratius | 27 | 4 (15 %) | 3 | 0 | +4 | 8 % | 21 % | 5 (5) | +4 | 9 | accuracy/mistranslation | 7 / 9 | 9 / 8 |
| obre → obri | lèxic i altres | 5 | 3 (60 %) | 3 | 0 | +3 | 33 % | 100 % | 3 (3) | +3 | 1 | fluency/grammar | 3 / 5 | 4 / 4 |
| aparèixer → aparéixer | accent (è → é) | 5 | 3 (60 %) | 3 | 0 | +3 | 67 % | 50 % | 2 (2) | +1 | 2 | fluency/grammar | 3 / 5 | 4 / 1 |
| obriu → obrigueu | lèxic i altres | 4 | 3 (75 %) | 3 | 0 | +3 | 67 % | 100 % | 3 (3) | +3 | 0 | fluency/grammar | 3 / 0 | 3 / 2 |
| seva → seua | possessius | 48 | 7 (15 %) | 2 | 3 | +4 | 17 % | 11 % | 15 (8) | +15 | 19 | accuracy/mistranslation | 18 / 13 | 23 / 22 |
| sigui → siga | subjuntiu present | 35 | 6 (17 %) | 2 | 1 | +5 | 19 % | 14 % | 5 (4) | +2 | 19 | fluency/grammar | 18 / 15 | 24 / 23 |
| sortir → eixir | lèxic i altres | 15 | 4 (27 %) | 2 | 0 | +4 | 25 % | 29 % | 4 (3) | +4 | 8 | accuracy/mistranslation | 9 / 6 | 14 / 14 |
| dues → dos | dos / dues | 14 | 4 (29 %) | 2 | 0 | +4 | 29 % | 29 % | 2 (1) | +2 | 7 | accuracy/mistranslation | 6 / 10 | 4 / 3 |
| ∅ → li ' (inserció) | pronoms febles | 4 | 4 (100 %) | 2 | 0 | +4 | 100 % | 100 % | 4 (2) | +4 | 0 | fluency/grammar | 4 / 2 | 3 / 0 |
| establert → establit | participis -ert → -it | 12 | 3 (25 %) | 2 | 2 | +1 | 14 % | 40 % | 1 (1) | +0 | 3 | accuracy/mistranslation | 3 / 3 | 8 / 7 |
| diguis → digues | subjuntiu present | 9 | 3 (33 %) | 2 | 0 | +3 | 33 % | 33 % | 0 (0) | +0 | 3 | accuracy/mistranslation | 6 / 1 | 6 / 6 |
| interès → interés | accent (è → é) | 7 | 3 (43 %) | 2 | 0 | +3 | 33 % | 50 % | 2 (2) | +2 | 4 | fluency/grammar | 3 / 6 | 5 / 5 |
| admeto → admet | 1a persona (-o) | 6 | 3 (50 %) | 2 | 0 | +3 | 0 % | 60 % | 2 (1) | +2 | 0 | accuracy/mistranslation | 11 / 4 | 2 / 0 |
| anés → anara | subjuntiu imperfet | 6 | 3 (50 %) | 2 | 0 | +3 | 100 % | 25 % | 3 (1) | +3 | 1 | accuracy/mistranslation | 4 / 2 | 4 / 3 |
| gerro → pitxer | lèxic i altres | 5 | 3 (60 %) | 2 | 0 | +3 | 67 % | 50 % | 0 (0) | +0 | 0 | accuracy/mistranslation | 2 / 3 | 5 / 4 |
| eina → ferramenta | lèxic i altres | 4 | 3 (75 %) | 2 | 0 | +3 | 50 % | 100 % | 4 (3) | +4 | 0 | fluency/spelling | 1 / 2 | 0 / 1 |
| desenvolupament → desenrotllament | lèxic i altres | 17 | 2 (12 %) | 2 | 0 | +2 | 9 % | 17 % | 2 (2) | +2 | 8 | accuracy/mistranslation | 4 / 6 | 12 / 6 |
| noies → xiques | lèxic i altres | 14 | 2 (14 %) | 2 | 2 | +0 | 11 % | 20 % | 2 (2) | +2 | 3 | fluency/grammar | 2 / 9 | 13 / 10 |
| feina → faena | lèxic i altres | 12 | 2 (17 %) | 2 | 1 | +1 | 0 % | 22 % | 2 (2) | +1 | 8 | accuracy/mistranslation | 10 / 9 | 12 / 8 |
| avui → hui | lèxic i altres | 12 | 2 (17 %) | 2 | 0 | +2 | 0 % | 22 % | 2 (2) | +2 | 3 | fluency/spelling | 2 / 6 | 2 / 2 |
| signar → firmar | lèxic i altres | 10 | 2 (20 %) | 2 | 2 | +0 | 33 % | 14 % | 1 (0) | +0 | 2 | fluency/grammar | 1 / 6 | 6 / 6 |
| petita → xicoteta | lèxic i altres | 9 | 2 (22 %) | 2 | 0 | +2 | 0 % | 25 % | 2 (2) | +2 | 2 | fluency/spelling | 0 / 5 | 6 / 4 |
| veritable → verdader | lèxic i altres | 7 | 2 (29 %) | 2 | 0 | +2 | 20 % | 50 % | 2 (2) | +2 | 3 | accuracy/mistranslation | 7 / 2 | 5 / 4 |
| siguis → sigues | subjuntiu present | 7 | 2 (29 %) | 2 | 0 | +2 | 67 % | 0 % | 2 (2) | +1 | 3 | accuracy/mistranslation | 3 / 3 | 4 / 3 |
| mori → muira | lèxic i altres | 6 | 2 (33 %) | 2 | 0 | +2 | 33 % | 33 % | 1 (1) | +1 | 2 | accuracy/mistranslation | 4 / 1 | 3 / 2 |
| desenvolupador → desenrotllador | lèxic i altres | 6 | 2 (33 %) | 2 | 0 | +2 | 25 % | 50 % | 4 (4) | +4 | 1 | fluency/grammar | 1 / 3 | 5 / 3 |
| empassar → engolir | lèxic i altres | 6 | 2 (33 %) | 2 | 2 | +0 | 40 % | 0 % | 2 (1) | +2 | 1 | fluency/grammar | 4 / 1 | 4 / 4 |
| afegeix → afig | lèxic i altres | 5 | 2 (40 %) | 2 | 0 | +2 | 33 % | 50 % | 1 (0) | +1 | 2 | fluency/grammar | 2 / 3 | 5 / 5 |
| pèsols → pésols | accent (è → é) | 5 | 2 (40 %) | 2 | 0 | +2 | 0 % | 67 % | 1 (1) | +1 | 1 | fluency/spelling | 1 / 2 | 5 / 2 |
| requereix → requerix | incoatius | 5 | 2 (40 %) | 2 | 0 | +2 | 50 % | 33 % | 2 (2) | +2 | 1 | fluency/grammar | 0 / 3 | 3 / 2 |
| cobreix → cobrix | incoatius | 5 | 2 (40 %) | 2 | 0 | +2 | 33 % | 50 % | 2 (2) | +2 | 2 | fluency/grammar | 0 / 4 | 5 / 5 |
| servei → servici | lèxic i altres | 5 | 2 (40 %) | 2 | 3 | -1 | 0 % | 100 % | 2 (2) | +2 | 0 | fluency/spelling | 1 / 2 | 3 / 3 |
| teva → teua | possessius | 15 | 3 (20 %) | 1 | 4 | -1 | 14 % | 25 % | 3 (3) | +2 | 6 | accuracy/mistranslation | 6 / 8 | 11 / 9 |
| seves → seues | possessius | 19 | 2 (11 %) | 1 | 0 | +2 | 17 % | 0 % | 6 (5) | +6 | 8 | accuracy/mistranslation | 7 / 5 | 11 / 9 |
| facis → faces | subjuntiu present | 13 | 2 (15 %) | 1 | 4 | -2 | 17 % | 14 % | 2 (1) | -2 | 6 | accuracy/mistranslation | 10 / 2 | 11 / 10 |
| ordre → orde | lèxic i altres | 11 | 2 (18 %) | 1 | 1 | +1 | 20 % | 17 % | 1 (1) | +0 | 6 | accuracy/mistranslation | 5 / 3 | 8 / 7 |
| aviat → prompte | lèxic i altres | 10 | 2 (20 %) | 1 | 1 | +1 | 33 % | 14 % | 2 (2) | +1 | 4 | accuracy/mistranslation | 4 / 4 | 8 / 1 |
| buscar → cercar | lèxic i altres | 8 | 2 (25 %) | 1 | 1 | +1 | 50 % | 17 % | 3 (1) | +2 | 2 | accuracy/mistranslation | 2 / 2 | 7 / 6 |
| aquí → ací | lèxic i altres | 7 | 2 (29 %) | 1 | 0 | +2 | 20 % | 50 % | 1 (1) | +1 | 3 | style/awkward | 2 / 4 | 3 / 3 |
| lliurar → entregar | lèxic i altres | 6 | 2 (33 %) | 1 | 0 | +2 | 0 % | 50 % | 2 (0) | +2 | 1 | accuracy/mistranslation | 2 / 1 | 3 / 3 |
| crispetes → roses | lèxic i altres | 5 | 2 (40 %) | 1 | 0 | +2 | 25 % | 100 % | 1 (1) | +1 | 3 | accuracy/mistranslation | 6 / 3 | 5 / 4 |
| hagi → haja | subjuntiu present | 20 | 1 (5 %) | 1 | 2 | -1 | 0 % | 10 % | 4 (2) | +4 | 9 | accuracy/mistranslation | 7 / 5 | 12 / 10 |
| hagués → haguera | subjuntiu imperfet | 19 | 1 (5 %) | 1 | 3 | -2 | 17 % | 0 % | 2 (1) | +0 | 8 | accuracy/mistranslation | 9 / 1 | 12 / 13 |
| aixecar → alçar | lèxic i altres | 13 | 1 (8 %) | 1 | 1 | +0 | 10 % | 0 % | 1 (0) | +0 | 6 | accuracy/mistranslation | 8 / 1 | 9 / 8 |
| comitè → comité | accent (è → é) | 13 | 1 (8 %) | 1 | 0 | +1 | 20 % | 0 % | 3 (1) | +2 | 6 | terminology/inappropriate for context | 4 / 5 | 6 / 6 |
| estigués → estiguera | subjuntiu imperfet | 11 | 1 (9 %) | 1 | 0 | +1 | 0 % | 25 % | 1 (0) | +0 | 6 | accuracy/mistranslation | 3 / 4 | 7 / 8 |
| depèn → depén | accent (è → é) | 11 | 1 (9 %) | 1 | 1 | +0 | 20 % | 0 % | 3 (3) | +2 | 3 | fluency/grammar | 2 / 3 | 3 / 3 |
| petit → xicotet | lèxic i altres | 10 | 1 (10 %) | 1 | 2 | -1 | 0 % | 33 % | 1 (0) | +0 | 5 | accuracy/mistranslation | 11 / 2 | 7 / 7 |
| estiguis → estigues | subjuntiu present | 10 | 1 (10 %) | 1 | 1 | +0 | 12 % | 0 % | 1 (1) | +1 | 5 | fluency/grammar | 2 / 4 | 8 / 7 |
| patates → creïlles | lèxic i altres | 10 | 1 (10 %) | 1 | 2 | -1 | 0 % | 17 % | 1 (1) | +1 | 4 | accuracy/mistranslation | 2 / 7 | 10 / 6 |
| camperols → llauradors | lèxic i altres | 10 | 1 (10 %) | 1 | 1 | +0 | 25 % | 0 % | 1 (1) | +1 | 2 | accuracy/mistranslation | 1 / 2 | 10 / 6 |
| rentar → llavar | lèxic i altres | 10 | 1 (10 %) | 1 | 1 | +0 | 0 % | 17 % | 1 (1) | +0 | 8 | accuracy/mistranslation | 8 / 8 | 8 / 9 |
| estrella → estrela | lèxic i altres | 9 | 1 (11 %) | 1 | 3 | -2 | 0 % | 25 % | 1 (1) | -2 | 3 | fluency/spelling | 2 / 3 | 8 / 5 |
| desenvolupar → desenrotllar | lèxic i altres | 9 | 1 (11 %) | 1 | 1 | +0 | 0 % | 20 % | 3 (3) | +3 | 3 | fluency/grammar | 4 / 2 | 7 / 5 |
| obtenir → obtindre | infinitiu -re | 9 | 1 (11 %) | 1 | 1 | +0 | 0 % | 20 % | 2 (2) | +0 | 4 | fluency/grammar | 2 / 5 | 6 / 7 |
| trigar → tardar | lèxic i altres | 9 | 1 (11 %) | 1 | 2 | -1 | 0 % | 20 % | 0 (0) | -2 | 4 | accuracy/mistranslation | 2 / 3 | 7 / 6 |
| parlo → parle | 1a persona (-o) | 8 | 1 (12 %) | 1 | 1 | +0 | 0 % | 50 % | 2 (1) | +1 | 5 | accuracy/mistranslation | 7 / 1 | 7 / 6 |
| enfadis → enfades | subjuntiu present | 8 | 1 (12 %) | 1 | 0 | +1 | 0 % | 25 % | 0 (0) | -1 | 2 | grammar/inconsistency | 3 / 1 | 4 / 3 |
| cafè → café | accent (è → é) | 8 | 1 (12 %) | 1 | 1 | +0 | 14 % | 0 % | 2 (2) | +2 | 2 | accuracy/mistranslation | 4 / 2 | 1 / 1 |
| vídua → viuda | lèxic i altres | 7 | 1 (14 %) | 1 | 1 | +0 | 0 % | 33 % | 1 (1) | -1 | 5 | accuracy/mistranslation | 5 / 2 | 5 / 5 |
| distreu → distrau | 2a pl. -eu → -au | 7 | 1 (14 %) | 1 | 1 | +0 | 33 % | 0 % | 1 (0) | -1 | 2 | grammar | 0 / 4 | 7 / 5 |
| japonès → japonés | accent (è → é) | 7 | 1 (14 %) | 1 | 0 | +1 | 25 % | 0 % | 1 (1) | +1 | 2 | accuracy/mistranslation | 3 / 4 | 1 / 1 |
| signatures → firmes | lèxic i altres | 6 | 1 (17 %) | 1 | 0 | +1 | 33 % | 0 % | 1 (1) | +1 | 2 | fluency/grammar | 1 / 2 | 4 / 3 |
| perdis → perdes | subjuntiu present | 6 | 1 (17 %) | 1 | 0 | +1 | 0 % | 50 % | 1 (1) | +1 | 2 | accuracy/mistranslation | 2 / 2 | 3 / 4 |
| màniga → mànega | lèxic i altres | 6 | 1 (17 %) | 1 | 0 | +1 | 0 % | 33 % | 1 (1) | +1 | 5 | terminology/inappropriate for context | 4 / 3 | 6 / 6 |
| blat de moro → dacsa | diverses paraules | 6 | 1 (17 %) | 1 | 2 | -1 | 0 % | 33 % | 1 (1) | -1 | 0 | accuracy/mistranslation | 1 / 1 | 5 / 4 |
| dipòsits → depòsits | lèxic i altres | 5 | 1 (20 %) | 1 | 0 | +1 | 25 % | 0 % | 1 (1) | +1 | 3 | accuracy/mistranslation | 3 / 1 | 5 / 5 |
| cregués → creguera | subjuntiu imperfet | 5 | 1 (20 %) | 1 | 0 | +1 | 25 % | 0 % | 1 (1) | +1 | 2 | fluency/grammar | 0 / 3 | 4 / 3 |
| desenvolupaments → desenrotllaments | lèxic i altres | 5 | 1 (20 %) | 1 | 1 | +0 | 0 % | 33 % | 1 (1) | +1 | 1 | fluency/inconsistency | 0 / 2 | 3 / 2 |
| respongui → responga | subjuntiu present | 5 | 1 (20 %) | 1 | 0 | +1 | 0 % | 25 % | 1 (1) | +1 | 2 | accuracy/mistranslation | 2 / 1 | 2 / 4 |
| estrelles → estreles | lèxic i altres | 5 | 1 (20 %) | 1 | 0 | +1 | 0 % | 33 % | 0 (0) | +0 | 1 | accuracy/mistranslation | 3 / 1 | 2 / 1 |
| desenvolupadors → desenrotlladors | lèxic i altres | 5 | 1 (20 %) | 1 | 0 | +1 | 0 % | 33 % | 3 (2) | +3 | 0 | terminology/inappropriate for context | 0 / 1 | 3 / 1 |
| valgui → valga | subjuntiu present | 5 | 1 (20 %) | 1 | 0 | +1 | 50 % | 0 % | 1 (1) | +1 | 1 | fluency/grammar | 1 / 1 | 2 / 3 |
| esperis → esperes | subjuntiu present | 5 | 1 (20 %) | 1 | 0 | +1 | 0 % | 33 % | 1 (1) | +0 | 2 | accuracy/mistranslation | 4 / 1 | 4 / 4 |
| coliflor → floricol | lèxic i altres | 5 | 1 (20 %) | 1 | 1 | +0 | 0 % | 25 % | 2 (2) | +2 | 0 | terminology/inappropriate for context | 1 / 0 | 5 / 2 |
| jugueu → jugau | 2a pl. -eu → -au | 5 | 1 (20 %) | 1 | 0 | +1 | — | 20 % | 2 (1) | +2 | 3 | fluency/grammar | 3 / 5 | 5 / 4 |
| tinguis → tingues | subjuntiu present | 13 | 4 (31 %) | 0 | 0 | +4 | 43 % | 17 % | 4 (1) | +4 | 4 | fluency/punctuation | 3 / 7 | 8 / 7 |
| mantenir → mantindre | infinitiu -re | 12 | 2 (17 %) | 0 | 1 | +1 | 33 % | 0 % | 4 (3) | +3 | 3 | accuracy/mistranslation | 4 / 2 | 7 / 6 |
| escuma → espuma | lèxic i altres | 7 | 2 (29 %) | 0 | 0 | +2 | 0 % | 50 % | 2 (0) | +1 | 4 | accuracy/mistranslation | 2 / 5 | 6 / 6 |
| mereixo → meresc | 1a persona (-o) | 5 | 2 (40 %) | 0 | 0 | +2 | 100 % | 25 % | 1 (1) | +1 | 0 | fluency/punctuation | 0 / 3 | 2 / 2 |
| tenir → tindre | infinitiu -re | 30 | 1 (3 %) | 0 | 3 | -2 | 0 % | 6 % | 3 (2) | -2 | 18 | accuracy/mistranslation | 17 / 8 | 21 / 22 |
| meva → meua | possessius | 24 | 1 (4 %) | 0 | 3 | -2 | 0 % | 12 % | 3 (0) | +1 | 10 | fluency/grammar | 6 / 8 | 12 / 9 |
| faci → faça | subjuntiu present | 12 | 1 (8 %) | 0 | 0 | +1 | 25 % | 0 % | 2 (1) | +2 | 5 | accuracy/mistranslation | 9 / 3 | 7 / 6 |
| nens → xiquets | lèxic i altres | 11 | 1 (9 %) | 0 | 1 | +0 | 25 % | 0 % | 1 (1) | +1 | 6 | accuracy/mistranslation | 4 / 3 | 6 / 6 |
| prejudicis → prejuís | lèxic i altres | 11 | 1 (9 %) | 0 | 0 | +1 | 12 % | 0 % | 1 (0) | +1 | 5 | accuracy/omission | 5 / 4 | 9 / 7 |
| espero → espere | 1a persona (-o) | 10 | 1 (10 %) | 0 | 1 | +0 | 0 % | 20 % | 3 (3) | +2 | 3 | accuracy/omission | 3 / 1 | 4 / 2 |
| pugui → puga | subjuntiu present | 9 | 1 (11 %) | 0 | 1 | +0 | 20 % | 0 % | 2 (1) | +1 | 1 | fluency/grammar | 1 / 1 | 6 / 6 |
| confiïs → confies | lèxic i altres | 9 | 1 (11 %) | 0 | 3 | -2 | 17 % | 0 % | 3 (0) | +1 | 0 | style/awkward | 0 / 1 | 9 / 6 |
| aquestes → estes | demostratius | 8 | 1 (12 %) | 0 | 0 | +1 | 0 % | 33 % | 2 (0) | +2 | 1 | accuracy/mistranslation | 2 / 0 | 3 / 3 |
| vacances → vacacions | lèxic i altres | 7 | 1 (14 %) | 0 | 0 | +1 | 50 % | 0 % | 0 (0) | +0 | 4 | accuracy/mistranslation | 3 / 4 | 6 / 5 |
| preguntis → preguntes | subjuntiu present | 7 | 1 (14 %) | 0 | 0 | +1 | 0 % | 33 % | 0 (0) | -1 | 2 | accuracy/omission | 1 / 3 | 7 / 5 |
| terratrèmol → terratrémol | accent (è → é) | 5 | 1 (20 %) | 0 | 0 | +1 | 25 % | 0 % | 1 (0) | +1 | 2 | accuracy/mistranslation | 2 / 1 | 4 / 3 |
| enganyis → enganyes | subjuntiu present | 5 | 1 (20 %) | 0 | 0 | +1 | 0 % | 50 % | 1 (1) | +1 | 2 | fluency/grammar | 1 / 2 | 3 / 3 |
| beneeixi → beneïsca | incoatius | 5 | 1 (20 %) | 0 | 0 | +1 | 25 % | 0 % | 1 (0) | +1 | 0 | style/awkward | 1 / 2 | 5 / 5 |
| vingués → vinguera | subjuntiu imperfet | 5 | 1 (20 %) | 0 | 0 | +1 | 0 % | 50 % | 1 (0) | +1 | 2 | fluency/grammar | 0 / 3 | 4 / 3 |
| sortint → eixint | lèxic i altres | 5 | 1 (20 %) | 0 | 1 | +0 | 0 % | 50 % | 1 (1) | +1 | 2 | accuracy/mistranslation | 3 / 0 | 4 / 4 |
| oblidis → oblides | subjuntiu present | 5 | 1 (20 %) | 0 | 0 | +1 | 0 % | 33 % | 1 (0) | +0 | 3 | accuracy/mistranslation | 10 / 2 | 1 / 1 |
| senti → senta | subjuntiu present | 5 | 1 (20 %) | 0 | 1 | +0 | — | 20 % | 0 (0) | -1 | 1 | fluency/inconsistency | 0 / 2 | 4 / 4 |
| deixis → deixes | subjuntiu present | 13 | 0 (0 %) | 0 | 1 | -1 | 0 % | 0 % | 0 (0) | -1 | 4 | accuracy/mistranslation | 0 / 4 | 7 / 5 |
| ets → eres | lèxic i altres | 12 | 0 (0 %) | 0 | 1 | -1 | 0 % | 0 % | 0 (0) | -1 | 8 | accuracy/mistranslation | 4 / 6 | 9 / 11 |
| nen → xiquet | lèxic i altres | 11 | 0 (0 %) | 0 | 0 | +0 | 0 % | 0 % | 0 (0) | +0 | 6 | accuracy/addition | 5 / 3 | 8 / 8 |
| vostè → vosté | accent (è → é) | 11 | 0 (0 %) | 0 | 1 | -1 | 0 % | 0 % | 0 (0) | -2 | 10 | accuracy/mistranslation | 7 / 4 | 10 / 10 |
| aquests → estos | demostratius | 10 | 0 (0 %) | 0 | 4 | -4 | 0 % | 0 % | 1 (1) | -2 | 1 | accuracy/mistranslation | 0 / 1 | 6 / 6 |
| estigui → estiga | subjuntiu present | 10 | 0 (0 %) | 0 | 1 | -1 | 0 % | 0 % | 4 (4) | +3 | 3 | fluency/grammar | 1 / 3 | 8 / 8 |
| noia → xica | lèxic i altres | 9 | 0 (0 %) | 0 | 1 | -1 | 0 % | 0 % | 1 (1) | +0 | 2 | accuracy/mistranslation | 1 / 1 | 5 / 2 |
| pogués → poguera | subjuntiu imperfet | 8 | 0 (0 %) | 0 | 1 | -1 | 0 % | 0 % | 0 (0) | -1 | 1 | accuracy/mistranslation | 1 / 1 | 4 / 4 |
| sàpigues → sàpies | lèxic i altres | 8 | 0 (0 %) | 0 | 0 | +0 | 0 % | 0 % | 0 (0) | -1 | 4 | accuracy/mistranslation | 3 / 2 | 6 / 6 |
| relliscós → esvarós | lèxic i altres | 8 | 0 (0 %) | 0 | 0 | +0 | 0 % | 0 % | 0 (0) | +0 | 4 | grammar/agreement | 3 / 1 | 8 / 8 |
| néixer → nàixer | lèxic i altres | 8 | 0 (0 %) | 0 | 0 | +0 | 0 % | 0 % | 1 (1) | +1 | 3 | accuracy/mistranslation | 4 / 1 | 2 / 2 |
| ordres → ordes | lèxic i altres | 8 | 0 (0 %) | 0 | 0 | +0 | 0 % | 0 % | 0 (0) | +0 | 5 | accuracy/mistranslation | 5 / 3 | 7 / 6 |
| meitat → mitat | lèxic i altres | 8 | 0 (0 %) | 0 | 2 | -2 | 0 % | 0 % | 0 (0) | -3 | 4 | accuracy/mistranslation | 4 / 1 | 3 / 3 |
| pardals → teuladins | lèxic i altres | 8 | 0 (0 %) | 0 | 0 | +0 | 0 % | 0 % | 0 (0) | +0 | 6 | fluency/grammar | 9 / 2 | 7 / 7 |
| avergonyeixis → avergonyisques | incoatius | 7 | 0 (0 %) | 0 | 1 | -1 | 0 % | 0 % | 1 (1) | +0 | 3 | accuracy/mistranslation | 3 / 0 | 5 / 4 |
| llangardaix → fardatxo | lèxic i altres | 7 | 0 (0 %) | 0 | 2 | -2 | 0 % | 0 % | 0 (0) | -1 | 1 | accuracy/mistranslation | 1 / 0 | 7 / 7 |
| exigeixo → exigisc | incoatius | 7 | 0 (0 %) | 0 | 1 | -1 | 0 % | 0 % | 0 (0) | -1 | 1 | fluency/grammar | 0 / 1 | 2 / 1 |
| tingui → tinga | subjuntiu present | 7 | 0 (0 %) | 0 | 1 | -1 | 0 % | 0 % | 0 (0) | +0 | 4 | accuracy/mistranslation | 3 / 1 | 4 / 4 |
| teves → teues | possessius | 7 | 0 (0 %) | 0 | 0 | +0 | 0 % | 0 % | 3 (3) | +3 | 3 | accuracy/mistranslation | 2 / 1 | 1 / 0 |
| aixeca → alça | lèxic i altres | 7 | 0 (0 %) | 0 | 0 | +0 | 0 % | 0 % | 0 (0) | +0 | 7 | accuracy/mistranslation | 7 / 0 | 7 / 7 |
| doni → done | subjuntiu present | 6 | 0 (0 %) | 0 | 1 | -1 | 0 % | 0 % | 2 (2) | +0 | 2 | accuracy/mistranslation | 1 / 1 | 4 / 4 |
| inverteixo → invertisc | incoatius | 6 | 0 (0 %) | 0 | 0 | +0 | 0 % | 0 % | 0 (0) | +0 | 1 | accuracy/mistranslation | 1 / 0 | 4 / 5 |
| alè → alé | accent (è → é) | 6 | 0 (0 %) | 0 | 0 | +0 | 0 % | 0 % | 0 (0) | -1 | 4 | fluency/grammar | 2 / 3 | 6 / 6 |
| setè → sèptim | lèxic i altres | 6 | 0 (0 %) | 0 | 0 | +0 | 0 % | 0 % | 0 (0) | +0 | 3 | accuracy/mistranslation | 3 / 1 | 3 / 2 |
| signatura → firma | lèxic i altres | 6 | 0 (0 %) | 0 | 0 | +0 | 0 % | 0 % | 0 (0) | +0 | 2 | terminology/inappropriate for context | 1 / 1 | 3 / 4 |
| venir → vindre | infinitiu -re | 6 | 0 (0 %) | 0 | 3 | -3 | 0 % | 0 % | 0 (0) | -1 | 2 | accuracy/mistranslation | 2 / 0 | 5 / 5 |
| tingués → tinguera | subjuntiu imperfet | 6 | 0 (0 %) | 0 | 0 | +0 | 0 % | 0 % | 0 (0) | +0 | 2 | accuracy/mistranslation | 2 / 0 | 2 / 3 |
| siguin → siguen | subjuntiu present | 6 | 0 (0 %) | 0 | 2 | -2 | 0 % | 0 % | 0 (0) | -3 | 2 | accuracy/mistranslation | 2 / 0 | 4 / 4 |
| suspès → suspés | accent (è → é) | 6 | 0 (0 %) | 0 | 1 | -1 | 0 % | 0 % | 0 (0) | -1 | 2 | fluency/grammar | 2 / 0 | 2 / 2 |
| beguis → begues | subjuntiu present | 6 | 0 (0 %) | 0 | 1 | -1 | 0 % | 0 % | 0 (0) | -1 | 0 |  | 0 / 0 | 5 / 1 |
| haguéssim → haguérem | subjuntiu imperfet | 6 | 0 (0 %) | 0 | 3 | -3 | 0 % | 0 % | 0 (0) | -2 | 0 |  | 0 / 0 | 3 / 2 |
| judici → juí | lèxic i altres | 6 | 0 (0 %) | 0 | 0 | +0 | 0 % | 0 % | 0 (0) | +0 | 2 | accuracy/mistranslation | 3 / 0 | 5 / 2 |
| prometo → promet | 1a persona (-o) | 6 | 0 (0 %) | 0 | 0 | +0 | 0 % | 0 % | 0 (0) | +0 | 3 | accuracy/mistranslation | 3 / 0 | 3 / 1 |
| forquilla → forqueta | lèxic i altres | 6 | 0 (0 %) | 0 | 1 | -1 | 0 % | 0 % | 0 (0) | -1 | 1 | accuracy/mistranslation | 2 / 1 | 3 / 2 |
| gairebé → quasi | lèxic i altres | 6 | 0 (0 %) | 0 | 0 | +0 | 0 % | 0 % | 0 (0) | -1 | 2 | fluency/punctuation | 0 / 2 | 4 / 3 |
| vermell → roig | lèxic i altres | 6 | 0 (0 %) | 0 | 3 | -3 | 0 % | 0 % | 0 (0) | -2 | 3 | accuracy/mistranslation | 3 / 0 | 3 / 4 |
| cantonès → cantonés | accent (è → é) | 6 | 0 (0 %) | 0 | 1 | -1 | 0 % | 0 % | 0 (0) | -1 | 0 |  | 0 / 0 | 6 / 5 |
| meves → meues | possessius | 6 | 0 (0 %) | 0 | 2 | -2 | 0 % | 0 % | 1 (0) | +1 | 0 |  | 0 / 0 | 3 / 3 |
| francès → francés | accent (è → é) | 6 | 0 (0 %) | 0 | 0 | +0 | — | 0 % | 0 (0) | +0 | 1 | accuracy/mistranslation | 1 / 0 | 1 / 2 |
| comparteixo → compartisc | incoatius | 5 | 0 (0 %) | 0 | 0 | +0 | 0 % | 0 % | 0 (0) | +0 | 1 | accuracy/omission | 1 / 0 | 1 / 2 |
| ampolles → botelles | lèxic i altres | 5 | 0 (0 %) | 0 | 0 | +0 | 0 % | 0 % | 0 (0) | +0 | 1 | fluency/spelling | 0 / 1 | 2 / 1 |
| volgués → volguera | subjuntiu imperfet | 5 | 0 (0 %) | 0 | 0 | +0 | 0 % | 0 % | 1 (0) | +1 | 2 | fluency/grammar | 2 / 3 | 2 / 2 |
| fes → fera | lèxic i altres | 5 | 0 (0 %) | 0 | 0 | +0 | 0 % | — | 0 (0) | +0 | 3 | accuracy/mistranslation | 3 / 2 | 5 / 5 |
| vulguis → vulgues | subjuntiu present | 5 | 0 (0 %) | 0 | 0 | +0 | 0 % | 0 % | 0 (0) | +0 | 2 | accuracy/omission | 2 / 0 | 1 / 1 |
| petits → xicotets | lèxic i altres | 5 | 0 (0 %) | 0 | 1 | -1 | 0 % | 0 % | 0 (0) | +0 | 2 | fluency/grammar | 2 / 1 | 2 / 2 |
| torni → torne | subjuntiu present | 5 | 0 (0 %) | 0 | 0 | +0 | 0 % | 0 % | 0 (0) | -1 | 4 | fluency/punctuation | 4 / 2 | 3 / 3 |
| canviïs → canvies | lèxic i altres | 5 | 0 (0 %) | 0 | 0 | +0 | 0 % | 0 % | 1 (0) | +1 | 0 |  | 0 / 0 | 2 / 2 |
| prenguis → prengues | subjuntiu present | 5 | 0 (0 %) | 0 | 2 | -2 | 0 % | 0 % | 0 (0) | -2 | 0 |  | 0 / 0 | 5 / 5 |
| puguis → pugues | subjuntiu present | 5 | 0 (0 %) | 0 | 1 | -1 | 0 % | 0 % | 0 (0) | -1 | 2 | fluency/punctuation | 0 / 2 | 2 / 2 |
| surt → ix | lèxic i altres | 5 | 0 (0 %) | 0 | 0 | +0 | 0 % | 0 % | 0 (0) | +0 | 4 | mistranslation/accuracy | 3 / 2 | 5 / 4 |
| repeteixo → repetisc | incoatius | 5 | 0 (0 %) | 0 | 2 | -2 | 0 % | 0 % | 0 (0) | -1 | 0 |  | 0 / 0 | 2 / 1 |
| ofèn → ofén | accent (è → é) | 5 | 0 (0 %) | 0 | 0 | +0 | 0 % | 0 % | 0 (0) | +0 | 5 | fluency/grammar | 3 / 3 | 5 / 5 |
| contenir → contindre | infinitiu -re | 5 | 0 (0 %) | 0 | 0 | +0 | 0 % | 0 % | 1 (1) | -1 | 2 | fluency/grammar | 0 / 3 | 2 / 3 |
| treure → traure | lèxic i altres | 5 | 0 (0 %) | 0 | 0 | +0 | 0 % | 0 % | 0 (0) | +0 | 3 | accuracy/mistranslation | 3 / 0 | 5 / 4 |
| comparteixis → compartisques | incoatius | 5 | 0 (0 %) | 0 | 0 | +0 | 0 % | 0 % | 0 (0) | +0 | 1 | fluency/punctuation | 0 / 1 | 2 / 2 |
| paparra → caparra | lèxic i altres | 5 | 0 (0 %) | 0 | 0 | +0 | 0 % | 0 % | 0 (0) | +0 | 2 | accuracy/mistranslation | 2 / 0 | 5 / 5 |
| sorprès → sorprés | accent (è → é) | 5 | 0 (0 %) | 0 | 0 | +0 | 0 % | 0 % | 0 (0) | -1 | 3 | accuracy/mistranslation | 2 / 1 | 2 / 2 |
| pensis → penses | subjuntiu present | 5 | 0 (0 %) | 0 | 0 | +0 | 0 % | 0 % | 0 (0) | +0 | 4 | accuracy/mistranslation | 3 / 2 | 3 / 2 |
| assolellat → solejat | lèxic i altres | 5 | 0 (0 %) | 0 | 1 | -1 | 0 % | 0 % | 0 (0) | +0 | 2 | fluency/grammar | 1 / 3 | 2 / 2 |
| busquen → cerquen | lèxic i altres | 5 | 0 (0 %) | 0 | 0 | +0 | 0 % | 0 % | 2 (2) | +2 | 2 | accuracy/mistranslation | 2 / 0 | 3 / 3 |
| enfonsa → afona | lèxic i altres | 5 | 0 (0 %) | 0 | 0 | +0 | 0 % | 0 % | 0 (0) | +0 | 4 | fluency/grammar | 3 / 1 | 4 / 4 |
| preocupis → preocupes | subjuntiu present | 5 | 0 (0 %) | 0 | 0 | +0 | 0 % | 0 % | 0 (0) | +0 | 0 |  | 0 / 0 | 1 / 0 |
| nois → xics | lèxic i altres | 5 | 0 (0 %) | 0 | 0 | +0 | 0 % | 0 % | 1 (0) | +1 | 2 | accuracy/mistranslation | 1 / 1 | 3 / 2 |
