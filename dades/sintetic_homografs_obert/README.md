# Corpus sintètic d'homògrafs amb un model obert (sintètic v2)

## Noms i origen

En les taules de resultats els dos corpus sintètics es diuen així:

| Nom | Carpeta | Frases | Origen |
|---|---|---|---|
| sintètic v1 (25/11) | `dades/sintetic_homografs/` | 820 | escrit amb Claude (Anthropic) a partir de `INSTRUCCIONS_GENERACIO.md` |
| sintètic v2 (01/12, Qwen 3.6) | `dades/sintetic_homografs_obert/corpus/` | 2.780 | català generat i verificat amb Qwen 3.6 35B-A3B (Ollama, Q4_K_M) en Abaco; valencià fet per AVLizador |

Textos per a KenLM (normalitzats, x3; `prepara_sintetic.py`):
`sintetic_v2_x3.txt` (v2) i `sintetic_v12_x3.txt` (v1 + v2, 3.600 frases
sense repetides). Prova: `prova_sintetic_obert.sh`.

## Generació (01/12/2026)

400 frases brutes per grup (3.600), job 3585 d'Abaco (2 tasques de 3 GPU,
~1 h 45 min). Frases per sentit en `corpus/` i descarts de cada pas en
`estadistiques_filtra.json` i `estadistiques_valencia.json`. Les de
`calces.bragues` i `reeixida.nom` porten `verificada: false` (cap model obert
coneix eixos sentits): cal revisar-ne una mostra a mà.

Prova prèvia (30 frases per grup): `prova_20261201/` (fora de git).

## Com es genera

`pipeline/03_seleccio_de_model/model_llengua/sintetic_obert/genera.py`
(i `genera.sh` per a Abaco), en quatre passos:

1. `genera`: el model obert (Qwen 3.6 35B-A3B) escriu només la frase
   **catalana**, amb el sentit, la glossa i els contextos de la fitxa, i les
   regles de les instruccions del corpus anterior (8-30 paraules, una sola
   aparició, cap altra paraula ambigua, registres variats).
2. `filtra`: les mateixes regles comprovades per codi, més les quasi
   repetides i les massa semblants als benchmarks d'avaluació (homògrafs,
   manual, 151).
3. `verifica`: el model tria el sentit de cada frase entre tots els del grup,
   sense saber quin s'havia demanat; només es queden les que coincidixen.
4. `valencia` (en local): el valencià el fa AVLizador (el motor) i a la
   paraula ambigua s'hi posa la forma del sentit (`punts.aplica_candidat`,
   que ja concorda l'article i els adjectius: «un cop» → «una vegada»).

Eixides: `brut/`, `filtrades/`, `verificades/` i `corpus/<grup>.jsonl`, amb
els camps del corpus anterior (`id`, `grup`, `classe`, `forma_cat`,
`forma_val`, `catala`, `valencia`) més `sentit` i `model`.

## Fitxes de sentits (`fitxes_sentits/<grup>.json`)

Una per grup d'homògrafs que arriba al model de llengua en cat→val
(`model_llengua.punts.carrega_punts()`): cop, nou, deu, manca, calces,
rentadora, reeixida, panotxa, fartanera. Hi ha totes les lectures de cada
forma, també les que no són al camp `lemas` del lèxic (el verb en «deu» i
«manca»).

Camps de cada sentit:

| Camp | Què és |
|---|---|
| `id` | `<grup>.<sentit>` |
| `tradueix` | `true`: en valencià canvia per la forma del lèxic; `false`: es queda igual |
| `categoria`, `genere_cat`, `genere_val` | categoria de la lectura i gènere a cada costat (`genere_val` només si es tradueix) |
| `formes` | forma catalana → forma valenciana d'esta lectura |
| `glossa_ca`, `glossa_es`, `glossa_en` | significat curt (anirà dins del prompt) |
| `contextos` | entorns típics, per a variar les frases |
| `concordanca` | què canvia al voltant (article, adjectius) |
| `exemples` | parells català/valencià escrits per a les fitxes (no són dels benchmarks) |
| `evitar` | usos que no s'han de generar |
| `frequencia`, `pes` | freqüència aproximada i part proposada de les frases del grup (proposta, per decidir) |
| `generar` | `false`: el sentit només s'apunta, no es genera |

Les glosses són nostres, no copiades de diccionaris. Contrastades amb el DNV
l'01/12/2026 (el que diu el DNV va en `notes`/`nota`). El DIEC2 no s'ha pogut
llegir (la web només torna la llista d'entrades, no el text).

Resultat del DNV: «anou moscada» i «anou del coll» són del fruit (es
tradueixen); «brollador» no té sentit figurat; «portar les calces» no hi és;
«colp» no vol dir «vegada»; «calces» (= bragues), «panotxa», «reeixit» i
«fartanera» també són normatius en valencià (traduir-los és decisió del
projecte).

## Per decidir

- `rentadora`: el DNV no té «rentador»; «llavador -a» vol dir «que llava».
  Si l'adjectiu i la persona també són «llavadora» en valencià, no hi ha cap
  sentit que es quede igual.
- `pes` de cada sentit i si es generen els sentits rars (panotxa murciana,
  rentadora persona), que ja es va proposar traure.
