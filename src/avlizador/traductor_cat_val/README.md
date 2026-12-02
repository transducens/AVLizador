*[Llegeix-ho en castellà](README.es.md)*

# Traductor català → valencià (`avlizador.traductor_cat_val`)

Subpaquet del paquet `avlizador` (`src/avlizador/traductor_cat_val/`).
Fins al 30/10/2026 era el paquet `traductor/` de l'arrel del repositori
(l'"etapa 5" del projecte). Instal·lació, ordres i resultats generals:
[README de l'arrel](../../../README.md).

## Estructura i estat actual (30/10/2026)

**Esta secció i les quatre últimes (sincronitzar les dades, afegir
dades, avaluar, proves) descriuen el paquet tal com està hui.** Tot el
que hi ha entremig ("DECISIÓ D'ARQUITECTURA", "Les 9 capes"…) és el
registre històric de com s'hi va arribar: nomena fitxers i capes que ja
no existixen. En eixe registre, on diu `traductor/` hui és
`src/avlizador/traductor_cat_val/`; `traductor/sync_data.py` és
`scripts/sync_data.py`; `traductor/llm/` i `traductor/cli.py` són en
`pipeline/08_traduccio_corpus/postprocessat_llm/capa_llm/`, i les fonts
de `diccionarios/` (o `lexic/`), en `dades/lexic/`.

**Prioritat: català → valencià** (decisió de l'usuari, 20/10/2026). És una
de les dos eines que s'entreguen a la Conselleria (l'altra és el GD,
`avlizador.grau_dialectal`), en equips només amb CPU. **Sistema
principal = motor + KenLM + classificador de sentit** (des del 13/11/2026;
del 30/10 al 12/11, motor + FLOR-760M, que des de la versió 2.0.0 ja no
és en el paquet); el motor sol, com a comparació o si falta KenLM.

### Què hi ha en el paquet

```
traductor_cat_val/
├── __init__.py               API: translate_cat_val (motor + KenLM; sense kenlm o sense els fitxers,
│                             motor sol amb l'avís AvisSenseModelLlengua), translate_cat_val_motor
├── translate_invers.py       cat→val (sistema principal i motor sol)
├── translate.py              val→cat: fora de l'API pública; el GD usa els seus carregadors
├── data/                     còpies que genera scripts/sync_data.py; no editar a mà:
│   ├── lexic_general.json          lèxic, numerals, possessius, demostratius, homògrafs
│   ├── conjugacions_dialectals.json  formes verbals (les dos, des de dades/lexic/)
│   ├── catalan_sin_top_loc_prefijos_participios.txt  diccionari morfològic (gènere)
│   └── apertium/             fitxers compilats d'apertium-cat per a l'etiquetador (des
│                             d'apertium/apertium-cat/; 02/12/2026)
├── rules/
│   ├── __init__.py           Token, tokenize/detokenize, apòstrofs, concordança, homògrafs
│   ├── pos_tagger.py         etiquetatge: categoria, gènere, lema, forma verbal (Apertium; sense
│   │                         Apertium, spaCy); spaCy fa el parser de dependències
│   ├── apertium.py           les cadenes d'Apertium (lt-proc | cg-proc | apertium-tagger)
│   ├── cat_val/              motor català → valencià (11 capes, vore rules/cat_val/README.md)
│   └── val_cat/              motor valencià → català (aparcat des del 20/10; l'usa el GD)
└── model_llengua/            homògrafs cat→val: KenLM + classificador (extra [kenlm])
```

Fora del paquet: `scripts/sync_data.py` (arrel),
`pipeline/03_seleccio_de_model/model_llengua/` (avaluació del model de
llengua i benchmark d'homògrafs) i
`pipeline/08_traduccio_corpus/postprocessat_llm/capa_llm/` (capes de LLM
per preguntes, aparcades).

### El sistema català → valencià

```
text català
  │
  ├─ 1. tokenize() + pos_tagger.etiqueta() — Apertium (o spaCy) una sola vegada per frase
  │      (sense marca_noms_propis: en cat→val les paraules en majúscula també es tradueixen)
  │
  ├─ 2. MOTOR (rules/cat_val/engine.py, RuleEngineInvers) — cada capa salta el que ja és traduït:
  │      LexicInversRule ............ parells del lèxic; `canonica` en cas de dubte; frases de 2-3
  │                                   paraules ("blat de moro" → dacsa); homògrafs resolubles amb
  │                                   l'etiqueta; concordança i apòstrof de l'article
  │      ConjugacionsDictInversRule . formes verbals, incoatius inclosos (serveix → servix);
  │                                   amb lectura no verbal, només si l'etiqueta diu verb
  │      PossessiusInversRule ....... meva → meua
  │      NumeralsInversRule ......... vuitanta → huitanta
  │      ConcordancaDosDuesInversRule les dues → les dos
  │      DemostratiusInversRule ..... aquest → este, aqueix → eixe
  │      AccentuacioInversRule ...... francès → francés
  │      PerAInfinitiuInversRule .... per fer → per a fer
  │
  └─ 3. model_llengua (translate_cat_val_kenlm) — només si hi ha una paraula ambigua del lèxic:
         cop / cops (colision_homonima) ........ KenLM puntua "Una vegada…" davant "Un colp…";
                                                   si guanya per menys de 2, decidix el classificador de sentit
         homògrafs (homonimia_lexica: nou, manca, calces, gandula…) l'etiqueta per categoria dels
                                                   `lemas` i pronom personal davant; si no, KenLM
                                                   (marge 1 amb la catalana per defecte; si guanya per menys
                                                   de 2 i la paraula té classificador, decidix este)
```

Detall de la capa 3: `model_llengua/README.md`. Detall de les capes del
motor: `rules/cat_val/README.md`.

### Ús

```python
from avlizador.traductor_cat_val import translate_cat_val, translate_cat_val_motor
translate_cat_val("Un cop acabada la reunió.")         # sistema principal: motor + KenLM (extra [kenlm]; model de Hugging Face)
translate_cat_val_motor("Aquest xiquet és molt bo.")   # motor sol (etiquetador, sense model)
```

```bash
avlizador tradueix "Aquest xiquet és molt bo."
avlizador tradueix --motor "Aquest xiquet és molt bo."
```

### Resultats actuals (cat→val, 13/11/2026)

Exactes (`avalua_sistema_20261113_1308`), KenLM + classificador / FLOR-760M /
motor sol: homògrafs + 151 (`homografs`) **227** / 217 / 181 de 253;
homògrafs v2 **111** / 96 / 82 de 160; manual mescla **232** / 231 / 218 de
458 (TER 5,58 / 5,59 / 5,90); 151 144 / **145** / 142; BOE estricte 1.894 /
1.894 / 1.800; gplsi 1.550 / **1.551** / 1.533. Motius i detall:
`documentacio/resultats_model_llengua_kenlm.md`.

Taula anterior (30/10/2026), amb el sistema d'aleshores (motor +
FLOR-760M); entre parèntesis, el motor sol on es va mesurar. Totes les mètriques (BLEU, chrF, TER, WER),
en `pipeline/03_seleccio_de_model/resultats_benchmarks_cat_val.md`.

| benchmark (`avlizador avalua --llista`) | exactes |
|---|---|
| **manual mescla** (`manual`, el d'avaluació) | **227/458** (214), TER 5,61 (5,91) |
| manual BOE (`manual_boe`) | 32/246 (32) |
| manual AVL (`manual_avl`) | 195/212 (182) |
| 151 (`151`) | 146/154 |
| homògrafs + 151 (`homografs`) | 226/253 |
| BOE estricte, mostra 2.000 (`boe_estricte`, regressions) | 1.880/2.000 |
| BOE ampli, mostra 2.000 (`boe_ampli`, forats) | 1.203/2.000 |
| gplsi (`gplsi`) | 1.544/1.958 |

Recursos: motor ~700 MB de RAM amb `ca_core_news_md`, ~250 frases/s en 1
nucli. La capa de model amb KenLM hi afig ~74 MB i ~0,1 ms per frase
candidata; amb FLOR, 1,5 GB i ~1,5 s per frase amb "cop".

### Regles de treball vigents

- Les dades només ixen de `dades/lexic/` via `python scripts/sync_data.py`;
  res de llistes de paraules a mà. Les fonts del lèxic només s'editen
  amb permís explícit, cas a cas.
- En cas de dubte entre candidats, mana `canonica: true`. Les entrades
  `_PENDENT` s'usen com les altres.
- Tota regla o dada nova es valida amb `pytest` i amb els benchmarks
  (`avlizador avalua`), mai només amb un.

**22/10/2026 — `data/` només té ja els dos fitxers del proveïdor**
(`lexic_general.json` i `conjugacions_dialectals.json`, còpies de
`diccionarios/` via `sync_data.py`). Es van retirar els fitxers fets a
mà, i el que diu este README sobre ells és històric:
- `flexio_genere_avl.json` → res: el lèxic ja porta les formes de femení
  i plural (i el fitxer tapava "xiques" amb "xices").
- `canvi_genere_lexic_avl.json` → spaCy dona el gènere de la paraula nova
  i es corregix el determinant i l'apòstrof
  (`rules/pos_tagger.py::genere_tras_substitucio`).
- `categoria_gramatical_lexic.json` → els homògrafs els decidix el propi
  lèxic (`problema: "homonimia_lexica"`, `categoria`, `lemas`) amb spaCy
  (`rules/__init__.py::carrega_homografs`, el mateix mecanisme que el GD).
- `demostratius_avl.json` → `demostratius.py` llig les entrades
  `categoria: "det"` del lèxic, igual que `possessius.py`.
A més, les entrades `_PENDENT` del lèxic s'usen com les altres
(l'etiqueta és metadada del proveïdor) i a `cat_val/lexic.py` ja no queda
cap llista a mà (ordinals, rentar/empentar); a `val_cat/lexic.py`
tampoc (`_LEXIC_PERDUT_RESTAURAT`, `_ORDINALS_PERDUTS`,
`_CANONICA_OVERRIDES`).

**Model d'spaCy (22/10/2026)**: `ca_core_news_md` (`python -m spacy
download ca_core_news_md`); si no hi és, s'usa `ca_core_news_sm`. Mateixa
velocitat, ~190 MB més de RAM, millor gènere i morfologia.

## Per què existix açò

Les etapes 1-4 usen un LLM (qwen2.5:14b) amb un system prompt de regles +
glossari dinàmic per a generar el corpus sintètic. Funciona raonablement
bé (BLEU ~93 en el benchmark de 60 frases), però la revisió manual va
trobar un ~20% d'errors reals enfront del ~1,5% que detecten les
comprovacions automàtiques — la majoria, al·lucinacions del model sense
relació amb cap regla dialectal (vore `../documentacio/metodologia_i_resultats.md`,
seccions 6 i 9).

Un motor de diccionari no pot al·lucinar: si una paraula no està en cap
taula, senzillament no la toca. Este paquet no substituïx el LLM, però és
una base determinista, auditable i sense dependències.

## DECISIÓ D'ARQUITECTURA (30/09/2026): pur lookup de diccionari + 2 sufixos productius

Fins al 29/09/2026 este paquet tenia 10 capes: lookup de diccionari
(lèxic, conjugacions) + regles morfològiques i de sufix generalitzades
(demostratius, gentilicis, incoatius, pretèrit perfet, locucions, elisió).
Eixes regles cobrien més casos, però barrejaven dades de diverses fonts
(Apertium, Paula Guerrero, taules escrites a mà) amb la font del proveïdor de dades.

El mateix dia 30/09/2026, a la vesprada, es va reduir el traductor a
**NOMÉS lookup exacte de diccionari, i NOMÉS amb dades de
`pipeline/02_regles_dialectals/lexic/`** (equip AVLizador) — cap
regla de sufix, patró morfològic ni reconstrucció algorítmica, i cap font
que no siga el proveïdor de dades.

**Conseqüència, mesurada, no assumida**: el benchmark de 150 frases va
passar de **89/150 (59,3%)** amb l'arquitectura de 10 capes a **27/150
(18,0%)** amb l'arquitectura pura de diccionari. La pèrdua venia sobretot
de: demostratius (`este/eixe→aquest`, la conversió més freqüent del
corpus, sense font al proveïdor de dades), possessius masculins/tònics (mai van
tindre regla, no canvien), el patró general de gentilicis `-és→-ès`
(només cobria les 695 paraules literals d'accentuació, no qualsevol
gentilici),
els incoatius `-ix→-eix` (només els verbs concrets que ja estaven a
`conjugacions_dialectals.json`), i el pretèrit perfet simple → perifràstic
(`celebrà→va celebrar`, cap diccionari dona formes perifràstiques).

**Ampliació (mateix dia, més tard)**: es va confirmar que un pur
diccionari mai pot cobrir un patró OBERT i PRODUCTIU -- per definició, un
diccionari només conté paraules que algú ja hi ha ficat. Es van tornar a
afegir 2 regles de sufix (no llistes tancades) per als 3 patrons més
productius i millor evidenciats: `accentuacio.py` (`-és→-ès`,
`-éixer→-èixer`) i `incoatius.py` (`-ix→-eix`). No es va tornar arrere en
la resta encara (pretèrit perfet, locucions, elisió automàtica general)
-- vore "Coses que ja no es cobrixen" a `lexic/README.md`. Amb
això el benchmark va pujar a **28/150 (18,7%)** -- una millora xicoteta
perquè la majoria dels casos d'estos 2 patrons ja estaven coberts pel
diccionari d'accentuació.

**Recreat el mateix dia, encara més tard**: `demostratius.py`
(`este/eixe/aqueix→aquest`, `açò→això`) -- l'eliminació del 30/09/2026
havia sigut un error, no un patró que "no calia" com els altres: és el
paradigma gramatical MÉS FREQÜENT del corpus, i cap diccionari de
el proveïdor de dades el llista (és una llista tancada, no lèxic obert). Amb això el
benchmark va pujar de cop a **83/150 (55,3%)** -- el salt més gran de tots
els canvis d'esta sessió, confirmant que els demostratius eren la peça
que més faltava.

**Ampliació final del mateix dia**: `flexio_genere_avl.json` (dins de
`lexic.py`) afig derivació de gènere/nombre per a un grapat curat de
paraules amb variació real (`xiquet/xiqueta/xiquets/xiquetes→nen/nena/nens/nenes`).
Provat també l'enfocament "escanejar tot el lèxic per patró de sufix" --
descartat de seguida: la majoria de paraules acabades en consonant
"segura" són verbs/adverbis sense gènere, donant formes absurdes
("cercar"→"cercara"). Amb la llista curada, el benchmark va pujar a
**92/150 (61,3%)**.

Esta xifra es deixa ací a propòsit, sense suavitzar-la: és la
conseqüència directa i coneguda de la decisió, no un bug.

## DECISIÓ D'ARQUITECTURA (01/10/2026): concordança `dos→dues`, primera capa (article/demostratiu)

Pèrdua ja documentada des del 30/09/2026 (vore docstring de
`numerals.py`): la concordança de gènere `dos/dues` s'havia llevat en
passar a pur lookup de diccionari, perquè "dos"/"dues" s'escriuen igual
als dos dialectes (no és una substitució lèxica del proveïdor de dades) -- el motor
simplement no corregia el desacord quan el valencià col·loquial usa "dos"
invariable davant d'un nom femení ("tinc dos germanes" en compte de "dues
germanes").

**Anàlisi prèvia a implementar res** (evidència, no teoria): es van
revisar els 150 casos del benchmark buscant totes les frases amb
"dos"/"dues" per a veure quin senyal distingix els casos reals. De ~28
frases amb "dos→dues" real, **13 anaven precedides directament per un
article o demostratiu que ja marca femení plural per si mateix** (`les`,
`estes`, `eixes`, `aqueixes`): "**les** dos institucions"→dues, "**estes**
dos circumstàncies"→dues. La resta eren casos "pelats" sense marcador
davant ("dos entitats", "dos terceres parts"), on només el sufix de la
paraula següent (-tat, -ció, -a) delata el gènere -- i un cas ("dos
consonants") no té cap marca formal, només es pot saber de memòria.

**Decisió**: implementar NOMÉS la primera capa (marcador davant), en un
fitxer a banda (`concordanca_dos_dues.py`) per a tindre-la controlada per
separat, i deixar la capa de sufix pendent expressament fins mesurar
l'impacte d'esta primera -- mateix criteri que `flexio_genere_avl.json`:
preferix un senyal segur i acotat abans que una heurística més àmplia amb
més risc de falsos positius. Els casos purament lèxics ("consonants") es
deixen fora a propòsit, per a una futura llista curada a mà si algun dia
donen problemes reals -- mai amb una regla general de gènere sobre tot el
lèxic (mateix motiu pel qual es va descartar l'escaneig automàtic a
`flexio_genere_avl.json`).

**Risc acceptat conscientment**: el benchmark mateix és inconsistent en 2
casos (cites de registre antic/dialectal) on la referència deixa "dos"
sense corregir expressament. La regla el corregix igualment -- es
prioritza la correcció gramatical real sobre eixes 2 coincidències
concretes.

**Resultat, mesurat**: el benchmark va pujar de **99/150 (66,0%)** a
**111/150 (74,0%)** -- el canvi individual més gran des de la recreació
dels demostratius.

## DECISIÓ D'ARQUITECTURA (02/10/2026): relatiu locatiu "a on"→"on", i 3 regles descartades per falta d'evidència

Mateix mètode que la decisió anterior, aplicat ara a partir de
`docs_gramatica/` (les gramàtiques GEIEC/GNV completes i les seues guies
derivades, vore `pipeline/02_regles_dialectals/docs_gramatica/README.md`): cada
diferència que documenten les guies es contrasta contra el benchmark de
150 frases ABANS d'escriure cap regla, perquè una diferència real sobre
el paper no sempre apareix prou sovint -- o amb prou seguretat -- com per
a merèixer una regla.

**4 candidats avaluats, 1 implementat:**

- ✅ **"a on" → "on"** (relatiu/interrogatiu locatiu): 9 aparicions reals
  al benchmark, **les 9 el mateix patró, zero excepcions**. Implementat a
  `relatiu_on.py`. Inclou el cas especial "d'a on" → "d'on" (prefix elidit
  enganxat a la "a"), trobat en 1 dels 9 casos durant la revisió.
- ❌ **"lo/los" com a pronom feble proclític**: 2 aparicions, totes dos
  falsos positius (enclítics darrere de verb, `saber-lo`/`segmentant-los`,
  idèntics als dos dialectes -- no té res a vore amb el "lo" que
  documenten les gramàtiques). Zero evidència real, no implementat.
- ❌ **"per" → "per a"** (finalitat): només 2 casos reals de 28 aparicions
  de "per"/"per a" al benchmark, i la resta de diferència depén de si
  "per" té valor de causa o de finalitat -- distinció sintàctica real, no
  un patró de superfície segur d'automatitzar. Mateix tipus de risc que
  es va descartar amb l'escaneig automàtic de gènere. No implementat.
- ❌ **"ací" → "aquí"**: només 1 aparició al benchmark, i en eixe cas
  concret la referència deixa "ací" **sense canviar** -- contradiu la
  teoria de la gramàtica amb l'única dada real disponible. No implementat
  fins que n'hi haja més evidència real.

**Resultat, mesurat**: el benchmark va pujar de **111/150 (74,0%)** a
**119/150 (79,3%)**.

## DECISIÓ D'ARQUITECTURA (05/10/2026): nou lèxic unificat, i conjugacions massives provades i revertides

El proveïdor de dades va compartir 3 fitxers nous a `lexic/`. Cada un es va
avaluar per separat abans d'integrar-lo (mateix mètode de sempre:
comparar contra les dades existents i el benchmark, no confiar a cegues
en volum gran de dades noves).

**`unificado.json` → substituix `lexico_general_limpio.json` (integrat)**:
quasi un superconjunt (610 de les 611 entrades antigues hi són, +860
noves). Va introduir 2 regressions puntuals en integrar-lo, totes dos
corregides:
- `eixa→aqueixa`: l'entrada nova és tècnicament vàlida pero ignora la
  decisió ja presa de col·lapsar este/eixe/aqueix cap a "aquest" --
  `lexic.py` ara exclou de `lexic_general.json` qualsevol forma que ja
  cobrisca `demostratius.py` amb autoritat pròpia.
- `"després"` reapareixia (bug de dades ja conegut, vore `lexic.py`) per
  una via distinta de l'original -- l'exclusió `_BUG_DADES_CONEGUTS` ara
  s'aplica als dos loaders (lèxic general i accentuació), no només un.

**`conjugaciones_nuevo.json` (5.465 verbs, 49.443 formes, generades
sistemàticament) → PROVAT I REVERTIT**: no és un problema d'ambigüitat
puntual com les 65 formes ja conegudes (indicatiu/subjuntiu que
col·lapsen) -- és **col·lisió homògrafa massiva**. Amb tants verbs,
moltes conjugacions regulars coincidixen amb substantius plurals
molt més freqüents que el verb rar que les origina: `persones→personis`
(del verb "personar"), `projectes→projectis` ("projectar"),
`pobles→poblis` ("poblar"). Mesurat amb el benchmark: **119/150 (79,3%)**
abans, **89/150 (59,3%)** amb esta font integrada -- 30 regressions
reals, paraules comunes convertides en no-paraules. Una llista
d'exclusions curada no ho arregla (caldrien milers); és un problema
estructural de no tindre pos-tagging a eixa escala. Es va provar també
`verbos_todos_anotados.json` (1.229 formes, anàlisi d'ambigüitat en 50
verbs amb formes repetides) -- massa acotat per a resoldre el problema
general, es deixa pendent per a una futura anàlisi puntual.

De pas, un tercer bug trobat per la mateixa via (homògraf, no de les
fonts noves): `conjugacions_dict.py` tenia `germanes` (substantiu,
"hermanas") col·lidint amb la 2a persona subjuntiu del verb "germanar" --
ara exclòs explícitament (`EXCLUSIONS_HOMOGRAF`).

**Resultat net**: lèxic ampliat (+860 entrades), 2 regressions noves
corregides, i una font grossa descartada amb evidència clara en compte
d'integrar-la a cegues perquè "és més dades".

## DECISIÓ D'ARQUITECTURA (06/10/2026): `conjugaciones_nuevo.json` re-integrat a propòsit, acceptant la baixada del benchmark

Decisió explícita de l'usuari: tornar a afegir `conjugaciones_nuevo.json`
(els 5.465 verbs revertits un dia abans) encara que es sàpia que torna a
introduir la col·lisió homògrafa documentada dalt. Raonament: ara no
preocupa tant la xifra del benchmark perquè **el pla és afegir mes avant
un pas de postprocessat amb un LLM** (`pipeline/08_traduccio_corpus/postprocessat_llm/`,
encara NO implementat) que puga resoldre estos casos ambigus mirant el
context real de la frase -- cosa que un lookup pla mai pot fer. Mentre
no existisca eixe pas, preferix tindre mes cobertura (5.465 verbs mes)
encara que isca mes soroll, en compte d'esperar amb el motor limitat a 156
verbs.

**Canvi concret**: `sync_data.py` torna a incloure
`conjugaciones_nuevo.json` a la tupla de fonts de
`conjugacions_dialectals.json`, ara EN DARRER lloc (abans de
`verbos_no_ambiguos.json` i `conjugaciones_limpio.json`, que guanyen en
cas de conflicte per ser mes fiables i cobrir verbs mes comuns).

**Resultat, mesurat de nou**: el benchmark torna a baixar de **119/150
(79,3%)** a **89/150 (59,3%)**, BLEU 95,31 -- exactament la mateixa xifra
que la prova descartada el dia anterior, confirmant que el problema és
reproduïble i no depén de l'orde d'integració. Esta baixada es queda
documentada i acceptada a propòsit, no és una regressió sense detectar.

**Pendent, NO fet en esta decisió** (a propòsit, per abast): no s'ha
implementat cap postprocessat LLM encara -- això s'anirà fent a poc a
poc en properes sessions. Tampoc s'ha integrat `verbos_todos_anotados.json`
-- vore nota important baix, té un problema DISTINT (no de col·lisió,
sinó de dades corruptes) que calia detectar i reportar abans d'afegir-lo.

### `verbos_todos_anotados.json` -- integrat sense filtrar (06/10/2026, correcció d'una alarma prèvia)

Al revisar si calia afegir `verbos_todos_anotados.json` (1.229 formes,
anàlisi detallada de 50 verbs amb formes repetides) es va detectar un cas
que semblava preocupant: 8 dels 50 verbs tenen un infinitiu de MÉS D'UNA
PARAULA ("fer una ullada", "telefonar"→"trucar per telèfon"...), i un
d'ells ("fer una ullada" / "donar un cop d'ull") apareixia amb la forma
catalana concatenada sense espais: la forma neta i comuna **"faria"**
(condicional de "fer") associada al no-mot **"uncopd'ulldonaria"**.
Primera alarma: com que semblava no tindre ambigüitat interna detectable,
es va pensar que res ho protegiria i trencaria "faria" sempre.

**Verificat despres (i corregit ací)**: eixa alarma estava mal calculada.
Dins d'este mateix fitxer, "faria" ja apareix DOS vegades amb catalans
distints ("faria" net, de l'idioma "fer una besada"/"fer un petó"; i
"uncopd'ulldonaria" trencat, de "fer una ullada"/"donar un cop d'ull") --
exactament el patró que `_marca_ambigues_dins_del_mateix_fitxer` ja
detecta i marca `problematica: true` (verificat: ambdós entrades queden
excloses del lookup). Revisant la resta dels 227 formes afectades pels 8
verbs multi-paraula: la majoria (telefonar→trucar, pegar un bac→clavar
una patacada, parar atenció→parar esment, armar un canyaret→armar un
sidral, caure com una punyada→caure com un cop de puny) són formes
NETES i correctes -- el verb nucli de l'idioma es conjuga bé en els dos
costats, i només la part no-verbal de "fer una ullada"/"donar un cop
d'ull" produïx concatenacions, que ja queden excloses pel mecanisme
existent. **Decisió: integrat sense cap filtre addicional** (475 de les
1.229 formes acaben marcades `problematica` pel mecanisme ja existent;
la resta s'afig al lookup tal qual). No ha canviat el resultat del
benchmark (continua 89/150) perquè cap d'estos 50 verbs hi apareix, però
queden disponibles per al corpus real.

## DECISIÓ D'ARQUITECTURA (07/10/2026): filtre POS opcional (spaCy) dins de `ConjugacionsDictRule`

Problema real trobat revisant el benchmark de 150 frases: paraules com
"persones", "pares", "projectes", "pobles", "plomes" es traduïen SEMPRE
amb confiança total a "personis", "paris", "projectis", "poblis", "plomis"
-- formes conjugades de verbs rars (personar, parar, projectar, poblar,
plomar) que col·lidixen per casualitat amb un substantiu MOLT mes
freqüent. `_marca_ambigues_dins_del_mateix_fitxer` (vore `sync_data.py`)
nomes detecta col·lisions INTERNES (la mateixa paraula amb >=2 traduccions
DINS del mateix fitxer font del proveïdor de dades -- aixina es com es marca
`problematica` "base"/"entre"/"centre"). Estos 5 casos nomes tenen UNA
entrada cadascun al seu fitxer font, aixina que mai es marquen
`problematica` -- la col·lisió és EXTERNA, amb una paraula que cap fitxer
del proveïdor de dades llista (els lexicons son diferencials: "persones" no canvia
entre dialectes, per això no hi ha cap fitxer que la continga). Curar-ho
a mà, paraula a paraula (com `EXCLUSIONS_HOMOGRAF`), no escala: 42.625 de
les 51.901 entrades de `conjugacions_dialectals.json` no tenen cap
protecció.

**Solució**: un etiquetador POS OPCIONAL (`rules/pos_tagger.py`, spaCy +
`ca_core_news_sm`) corre com a "capa 0" dins de `RuleEngine.translate()`,
just després de `marca_noms_propis()`. `ConjugacionsDictRule` (capa 2)
consulta `tok.pos`: si spaCy diu que la paraula NO és un VERB (ni un AUX)
en eixe context concret, no s'aplica el lookup de conjugacions, siga quina
siga la paraula -- substituïx la necessitat d'una llista d'exclusió per
paraula per una decisió basada en el CONTEXT real de la frase. Dependència
estrictament opcional: si spaCy no està instal·lat, `pos_tagger.etiqueta()`
no fa res i el pipeline es comporta exactament igual que abans (cap
excepció, cap degradació -- només es perd la protecció extra).

**Dos bugs reals trobats i corregits DURANT la validació** (exactament el
tipus de cosa que la metodologia de dos proves -- doctests + benchmark --
existix per a atrapar):

1. Filtrar nomes acceptant `pos == "VERB"` causava **11 regressions noves**
   al benchmark (frases que abans eixien exactes van deixar de ser-ho).
   Causa: spaCy fa servir l'etiqueta universal "AUX" (no "VERB") per als
   verbs auxiliars/copulatius, i precisament els verbs mes freqüents
   d'esta taula son formes de "ser" ("sigut", "siga") i "haver" ("haja")
   -- "ha sigut", "que siga externa". Corregit acceptant "VERB" i "AUX"
   tots dos: 7 de les 11 regressions desapareixen.
2. Les 4 regressions restants ("vinga"/"traure" a l'inici de frase, "haja"
   en mig de frase, "siga" davant d'un adjectiu) son un atre bug, d'spaCy
   mateix: `ca_core_news_sm` està entrenat en català central (AnCora) i
   mai ha vist estes formes EXCLUSIVAMENT valencianes escrites aixina --
   les etiqueta "PROPN" (el calaix de sastre d'spaCy per a paraules
   desconegudes) o "ADJ". Com cap d'estes 5 formes té cap col·lisió real
   coneguda (a diferència de "persones" etc.), es tracten com una llista
   tancada de seguretat, `SEMPRE_VERB` a `conjugacions_dict.py` --mateix
   criteri que `EXCLUSIONS_HOMOGRAF`, pero en sentit invers ("confia
   sempre en la taula per a estes formes concretes").

**Resultat final, benchmark complet (151 frases, incloent RC151)**:

| | Exactes | BLEU | chrF |
|---|---|---|---|
| Sense filtre (abans) | 89/151 (58,9%) | 95,15 | 98,35 |
| Amb filtre POS + `SEMPRE_VERB` | **99/151 (65,6%)** | **95,97** | **98,61** |

**Zero regressions** (verificat comparant totes dos corregudes frase a
frase): cap frase que abans eixia exacta ha deixat de ser-ho. Les 10
frases que passen a exactes inclouen els 5 casos originals
(persones/pares/projectes/pobles/plomes) mes 5 mes trobats pel mateix
mecanisme.

**Cost mesurat** (no estimat): motor de regles sol, 0,78 ms/frase; amb
spaCy, ~11 ms/frase (carrega del model: ~1,15 s, una sola vegada per
procés) -- insignificant per a qualsevol ús real. El cost real no és de
velocitat, és de dependència: `traductor/` deixa de ser pur Python sense
dependències (disseny original) i passa a admetre spaCy + el model
`ca_core_news_sm` (uns centenars de MB) com a dependència OPCIONAL de
producció.

**Pendent explícitament NO fet en esta decisió**: `EXCLUSIONS_HOMOGRAF`
("germanes") es queda tal qual, com a xarxa de seguretat per a quan spaCy
no està instal·lat -- amb spaCy actiu és protecció redundant (spaCy ja
l'etiqueta NOUN correctament), pero no fa mal mantindre-la. `SEMPRE_VERB`
nomes s'amplia amb evidència real (revisant benchmark o corpus), mai per
endevinar quines atres formes podrien patir el mateix problema.

## ANÀLISI DE FALLADES RESIDUALS (07/10/2026) -- 51 de 151, sobre 100/151 (66,2%)

Resultat oficial d'esta sessió, guardat a
`pipeline/03_seleccio_de_model/resultats/benchmark_Traductor_Nou_FILTRE_POS_07102026.json`
(confirmat idèntic en local i en Abaco: 100/151, BLEU 96,03, chrF 98,63).
Analitzat paraula a paraula amb el script nou
`pipeline/03_seleccio_de_model/analitza_fallades.py` (reutilitzable: `python
analitza_fallades.py resultats/<fitxer>.json [--id RCxxx]`). Categories,
de major a menor pes:

**A -- Col·lisió de mode/temps verbal en persones DISTINTES de la 1a
singular (24 de 51 frases, la categoria mes gran amb diferència)**:
exactament el mateix mecanisme que "persones"→"personis" d'avui (una
forma conjugada rara coincidix amb una forma comuna d'UN ALTRE mode/temps
del MATEIX o un verb distint, i `_marca_ambigues_dins_del_mateix_fitxer`
no ho detecta perque nomes té una entrada en son fitxer font), pero en
3a persona plural (i alguna 2a singular) en compte d'homògraf
substantiu/verb -- per aixo el filtre POS (que nomes distingix VERB
d'ALTRES categories) no ho pot resoldre: ACÍ LES DOS PARAULES JA SÓN
VERB per a spaCy. Casos reals (ref → la nostra forma incorrecta):
`limiten→limitin` (RC001), `creuen→creuin` (RC006), `predominen→predominin`
(RC009), `reben→rebin` (RC016), `poden→podin` (RC017, RC049, RC062, RC148),
`aspiren→aspirin` (RC026), `quedaren→quedessin` (RC040),
`transformaren→transformessin` (RC051), `designen→designin` (RC057),
`procuren→procurin`/`s'esforcen→s'esforcin` (RC069),
`passaren→passessin`/`aplicaren→apliquessin` (RC070),
`conformen→conformin` (RC071), `avalen→avalin` (RC078),
`estimularen→estimulessin` (RC079), `s'emmarquen→s'emmarquin` (RC086),
`deriven→derivin` (RC090), `opten→optin` (RC093), `presenten→presentin`
(RC101), `originen→originin` (RC107), `consideren→considerin` i
`representen→representin` (RC142), `porten→portin` (RC144). **Decisió
explícita de l'usuari (07/10/2026): aparcat per ara** -- ja es va discutir
que el filtre POS (VERB/no-VERB) no servix ací perque les dos candidates
ja son verbs; faria falta ampliar `ambiguitats`/una llista evidenciada
cas a cas, com `SEMPRE_VERB`, pero per a persones/temps que avui no
cobrim (nomes 1a sing. indicatiu/subjuntiu).

**B -- Ambigüitat 1a persona singular indicatiu/subjuntiu (4 frases,
RESIDUAL ESPERAT, NO es un bug de `traductor/`)**: `plantejo→plantege`
(RC095), `basi→base` (RC106), `recuperi→recupere` (RC110),
`centro→centre` (RC151). Exactament el fenomen que
`pipeline/08_traduccio_corpus/postprocessat_llm/` ja ataca amb postprocessat LLM
(vore eixa carpeta) -- `traductor/` per disseny deixa estes formes sense
tocar (`problematica: true`, exclusió deliberada des de fa sessions) fins
que hi haja un mecanisme de desambiguació per context. No cal "arreglar"
res ací, és l'abast ja conegut i acceptat.

**C -- Concordança "dos"/"dues" incompleta (RESOLTA EN GRAN PART, 08/10/2026)**:
`concordanca_dos_dues.py` tenia nomes la capa 1 (marcador explícit davant).
Afegida la capa 2: `Token.gender` (spaCy, `pos_tagger.py`) sobre la
primera paraula NOUN/ADJ després de "dos" -- si diu Fem, corregix; si diu
Masc/buit, no toca res (preferix fals negatiu). **+3 frases exactes**
(RC078, RC096, RC138); RC094 i RC118 ara tenen el "dos"→"dues" correcte
pero seguixen fallant per motius NO relacionats (categoria A i "per
acabar"/"per a acabar" respectivament). Casos que SEGUIXEN sense corregir,
per motius ja identificats: RC062 ("en dos:", anafòric -- cap nom
despres que mirar, fora de l'abast d'esta capa) i RC142 ("dos consonants"
-- spaCy etiqueta "consonants" com a Masc per error, hauria de ser Fem;
no s'afig cap llista curada mentre no hi haja mes evidencia real).

**D -- Preposició "en"/"a" (RESOLTA, 08/10/2026)**: 5 frases, direcció
CONTRADICTÒRIA segons l'expressió (RC027 "vinculat a"→"en", RC100 "en
les seues mans"→"a", RC115 "en la ciutat"→"a", RC135 "en l'interior"→"a",
RC137 "a les Corts Valencianes"→"en" -- este últim en la MATEIXA frase
que "elevar AL Consell", que es queda igual). Confirmat que no hi ha cap
patró fonològic ni gramatical que ho predigga, només la col·locació
concreta -- implementat com 5 entrades EXACTES en una llista tancada,
`traductor/rules/preposicions_locucions.py` (`PreposicionsLocucionsRule`,
nova capa al final del pipeline). **+5 frases exactes, cero
regressions.**

> **Retirada el 14/10/2026** (vore secció "Actualització 13-14/10/2026"
> més avall): mesurant-ho de veres, estes 5 entrades només casaven amb
> el text EXACTE d'eixes 5 frases -- zero cobertura sobre qualsevol frase
> nova, a diferència de la resta de "llistes tancades" d'este motor
> (numerals, demostratius...), que SÍ són paradigmes lingüísticament
> tancats de veres. El motor torna a tindre 9 capes, no 10.

**E -- Concordança de gènere tras substitució léxica (RESOLTA, 08/10/2026)**:
RC044 "la dacsa"→"blat de moro" donava "la blat de moro". Implementat el
disseny ja escrit: `canvi_genere_lexic_avl.json` (llista curada a mà de
paraules on `LexicRule` canvia el gènere sencer) + correcció del
determinant immediatament anterior amb una taula tancada. Vore
`lexic.py`. **+1 frase exacta.**

**F -- Buits lèxics/morfològics puntuals, sense patró comú (la resta,
NO revisar encara -- decisió explícita de l'usuari 07/10/2026)**:
`vetlar`/`vetllar` doble ela (RC062), `deixa fora`/`deixa fos` (RC064),
`gaudeixin`/`disfruten` sense entrada (RC069), `ofertes`/`oferides`
participi distint (RC107), `complisca`/`compleixi` -- possible
inconsistència de la pròpia referència, no traduït allí (RC126), `com`/
`com a` possible error tipogràfic de la referència (RC133), ortografia
arcaica `y`/`i`, `le`/`li`, `he`/`haig` en un text històric citat
literalment (RC119, RC120). **RC065 NO és cap bug**: la referència té un
doble espai literal ("estancamiento **  **i inflación") que la nostra
hipòtesi no reproduïx -- artefacte de les dades, no de `traductor/`.
(`calfar`/`escalfar`, RC032/RC046, ja no és un buit -- vore seccions
d'elisió i la resincronització de dades mes amunt.)

**Troballa nova, a part**: "o siga" (RC067) es protegix a propòsit com a
locució fixa (vore `conjugacions_dict.py`), però la referència SÍ la
tradueix a "o sigui" en este cas concret -- contradicció entre el
criteri conservador aplicat i el que fa de veres el corpus de referència
en, almenys, este exemple. No tocat avui, queda apuntat per si es decidix
revisar eixa protecció.

> **Arreglat el 13/10/2026** (vore secció "Actualització 13-14/10/2026"
> més avall): la protecció assumia que "o siga" era una locució CONGELADA
> idèntica als dos dialectes -- fals, mesurat contra l'únic cas real.
> Protecció retirada, 119→120/151.

## Actualització (13-14/10/2026): "o siga" arreglat, `preposicions_locucions.py` retirada, vía C en producció

Resum del que ha passat des de l'anàlisi de fallades de dalt (07/10/2026)
fins hui -- detall complet de cada punt a
`documentacio/metodologia_i_resultats.md`, seccions 11-17.

**13/10/2026, "o siga"/"o sigui"**: ja documentat dalt. 119→120/151.

**14/10/2026, `preposicions_locucions.py` retirada del tot**: a petició
de l'usuari ("això no és un traductor, nomes fa que funcione el nostre
benchmark"), es va investigar si la regla C1 de
`pipeline/02_regles_dialectals/docs_gramatica/guia_traduccio_dialectal.md`
("en"+article definit en valencià ↔ "a"+article definit en català, font
normativa GEIEC/GNV) podia substituir les 5 entrades exactes per una
regla de veres general. Implementada sense excepcions i mesurada contra
els dos benchmarks disponibles (el de 151 i el dataset públic `gplsi`,
1.958 frases): **regressió greu en les dos direccions** (120→76/151,
123→107/151) -- en registre formal, "en + article" s'usa sobretot en
sentit ABSTRACTE ("en el Congrés", "en el model lingüístic"), no de lloc
físic, i la regla no pot distingir els dos sentits sense entendre el
significat. Revertit, i mesurat net abans de descartar del tot: de 136
frases reals amb "en + article" en valencià (53 del benchmark + 83 de
gplsi), només 2 (1,5%) convertixen de veres a "a" en el català de
referència -- el fenomen normatiu és real pero quasi no es manifesta en
este registre. Es retira el mòdul sencer, sense deixar cap regla de
reemplaç: **120→115/151**, 536/536 doctests. Els números "oficials" de
més amunt en este README (119/150, 100/151, etc.) segueixen tal qual com
a registre històric de cada pas -- no s'han reescrit un a un, només
s'avisa ací i en les notes puntuals de dalt.

**Direcció inversa (`cat_val/`) i vía C (postprocessat LLM) ja existixen
i estan madures**, pero no es documenten en detall en este fitxer perquè
tenen el seu propi README (`rules/cat_val/README.md`) i la seua pròpia
carpeta (`pipeline/08_traduccio_corpus/postprocessat_llm/`)
respectivament. En resum: `cat_val/` és una estructura simètrica completa
(116/151 hui), i la vía C (classificació entre 2 candidats coneguts,
mai generació de text nou) és el mecanisme que dona el rècord
**129/151 (85,4%) motor+LLM amb `qwen3:8b`**, confirmat en Abaco -- xifra
anterior a la neteja d'avui, pendent de reconfirmar.

**Grau Dialectal**: mètrica nova i independent
(`pipeline/09_grau_dialectal/gd.py`) que reutilitza el mateix
índex de diccionari que este motor, pero per a mesurar el grau dialectal
d'un text qualsevol, no per a traduir. No toca ni depén de cap fitxer
d'esta carpeta.

**Reestructuració del repositori (14/10/2026)**: les carpetes numerades
d'esta documentació (`02_regles_dialectals/`, `03_seleccio_de_model/`,
etc.) viuen ara dins de `pipeline/` -- les rutes d'este README ja estan
actualitzades, pero qualsevol ruta vista en captures/logs antics sense
eixe prefix és d'abans d'esta data.

## Arquitectura

Pipeline seqüencial de capes sobre una llista de `Token`, no substitucions
de text sobre la frase sencera:

```
text ──tokenize()──▶ [Token, Token, ...] ──marca_noms_propis()──▶
    ──▶ LexicRule ──▶ ConjugacionsDictRule ──▶ PossessiusRule ──▶ NumeralsRule
    ──▶ ConcordancaDosDuesRule ──▶ RelatiuOnRule ──▶ DemostratiusRule
    ──▶ AccentuacioRule ──▶ IncoatiusRule ──▶ detokenize() ──▶ text convertit
```

### `Token` (`rules/__init__.py`)

```python
@dataclass
class Token:
    surface: str          # forma original, mai canvia
    translated: str        # es va sobreescrivint capa a capa
    pos: str = ""           # etiqueta gramatical; "" si no hi ha spaCy (opcional, no instal·lat)
    is_translated: bool = False
    is_proper_noun: bool = False
    start: int = 0
```

`detokenize()` simplement concatena `translated` de tots els tokens en
orde — com els espais i la puntuació també són tokens (amb
`translated == surface` mentre cap regla els toque), el text es
reconstruïx exacte sense lògica de reinserció d'espais.

### Per què un flag per token i no regex sobre el text sencer

Cada capa marca `is_translated = True` en el moment que toca un token, i
totes les capes posteriors respecten eixe flag (`if tok.is_translated:
continue`). Amb 9 capes independents, açò evita que dos fonts es
trepitgen sense que ningú se n'adone — la primera capa que reconeix una
paraula es queda el mèrit, la resta la salta.

### Decisió de disseny: apòstrofs i guionets són part de la paraula

`tokenize()` tracta `d'escola`, `l'AVL` o `dir-li` com **un sol token**
cada un, no com a paraula+frontera. Conseqüència: un token com `d'este`
mai coincidix amb l'entrada `"este"` d'un diccionari.
`separa_prefix_elidit()` (`rules/__init__.py`) és el fix -- `lexic.py` i
`conjugacions_dict.py` (les úniques 2 capes on el prefix pot canviar de
sentit segons la paraula trobada) l'usen com a segon intent quan la cerca
directa falla: separa el prefix elidit (`d'`, `l'`, `s'`, `m'`, `t'`,
`n'`) i torna a buscar només la part real de la paraula.

**Bug real trobat i arreglat (30/09/2026)**: reconstruir sempre
`prefix + forma_trobada` no basta -- si la paraula trobada canvia de
vocal inicial a consonant inicial (p.ex. "eixir"→"sortir"), l'elisió
original ja no té sentit: "a l'eixir" donava l'incorrecte "a l'sortir" en
compte de "al sortir". `aplica_amb_prefix_elidit()` (`rules/__init__.py`)
ho gestiona: si la forma trobada ja no comença en vocal/h muda, DESFÀ
l'elisió (torna el prefix a la seua forma completa: "l'"→"el", "d'"→"de"...)
i, si el resultat és "el" i el token anterior és la preposició "a"/"de",
els contrau ("a"+"el"→"al", "de"+"el"→"del") en compte de deixar "a el".

**Simètric pel costat del sufix (07/10/2026)**: `dir-li`, `traure'n` també
són UN sol token, i un pronom feble enclític pegat al final tampoc
coincidix mai amb l'entrada del diccionari ("traure'n" no trobava
"traure"). `separa_sufix_elidit()` (`rules/__init__.py`) fa el mateix
paper que `separa_prefix_elidit()` pero pel costat contrari -- llista
tancada de clítics simples (m/t/s/n/l/ls/ns + me/te/se/nos/vos/los/les/
la/lo/li/ho/hi/ne). Nomes cablejat a `conjugacions_dict.py` de moment
(únic cas real trobat, "traure"); no cobrix clítics dobles ("porta-te'l",
sense cap cas real encara) ni s'ha cablejat a `lexic.py` (sense evidència
ahí tampoc).

### Protecció de noms propis (`marca_noms_propis`)

S'executa una sola vegada, abans de la primera regla: marca
`is_proper_noun` en tota paraula capitalitzada que **no** siga la primera
del text (la primera lletra d'una frase sempre va en majúscula, siga o no
nom propi). És la mateixa heurística ja provada en
`pipeline/03_seleccio_de_model/evalua_models.py::glossari_per_frase()`, afegida
allí després d'un incident real amb `blanca`/`Blanca` i `roig`/`Roig`
(vore `../documentacio/metodologia_i_resultats.md`, secció 6). Límit
conegut, heretat sense arreglar: un nom propi que és la **primera**
paraula del text mai es detecta.

## Capa 0 (opcional): `pos_tagger.py`

S'executa just després de `marca_noms_propis()`, abans de les 9 capes
(vore "DECISIÓ D'ARQUITECTURA (07/10/2026)" dalt). Omple `tok.pos` amb
l'etiqueta POS universal d'spaCy (`ca_core_news_sm`) si està instal·lat;
si no, no fa res. Nomes la consulta `ConjugacionsDictRule` (capa 2), per a
no aplicar una conjugació verbal rara sobre una paraula que en eixe
context concret és, de veres, una atra categoria gramatical.

## Les 9 capes

- **`lexic.py`** — lookup de lèxic general + accentuació + gènere/nombre.
  Fusiona `flexio_genere_avl.json` (prioritat màxima, vore baix),
  `lexic_general.json` (còpia de `lexico_general_limpio.json`, filtrat:
  exclou `_PENDENT`, topònims, multi-paraula, resol `canonica`) i
  `lexic_acentuacio_general.json` (còpia de `acentuacion_limpio.json`,
  695 parelles). Exclou a mà "després" (bug de dades confirmat al fitxer
  font: el llista com si seguira el patró d'accentuació, però no canvia
  mai en cap dels dos dialectes).
  **Gènere/nombre (`flexio_genere_avl.json`, afegit 30/09/2026)**: llista
  CURADA a mà (no escaneig automàtic de tot el lèxic -- es va provar i la
  majoria de paraules acabades en consonant "segura" eren verbs/adverbis
  sense gènere, donant formes absurdes com "cercara"). Dos categories:
  `regulars` (deriva fem/plural automàticament: `xiquet→nen` dona també
  `xiqueta→nena`, `xiquets→nens`, `xiquetes→nenes`) i `irregulars`
  (formes exactes per a quan el patró "+a" no val, com `menut→menuda` --
  irregularitat participial que no es pot generalizar amb seguretat, ja
  que "petit" acaba igual però és regular: "petita", no "petida"). De pas
  resol la regressió que hi havia amb "xiquet" (abans guanyava "noi" per
  ambigüitat al proveïdor de dades sense font externa que ho desempatara).
- **`conjugacions_dict.py`** — lookup de formes verbals. Fusiona
  `conjugaciones_limpio.json` (969 formes, 111 verbs) i
  `verbos_no_ambiguos.json` (261 formes més, 45 verbs, afegit 30/09/2026,
  totes marcades `ambigu: false`) a `conjugacions_dialectals.json`.
  Exclou les formes `problematica: true` (ambigües indicatiu/subjuntiu
  sense pos-tagging) -- només "haja"/"hagen" es queden sense traduir per
  això (tota la conjugació de "haver" és `problematica`). Protegix "o
  siga" (locució fixa "és a dir") perquè no es confonga amb el verb "ser"
  en subjuntiu.
- **`possessius.py`** — lookup de possessius febles femenins
  (`meua/teua/seua` + plurals → `meva/teva/seva`). Font:
  `possessius_general.json` (còpia de `posesivos_cat_val.json`), un
  producte cartesià sense filtrar del qual només es queden els 6 parells
  on el número (singular/plural) casa als dos costats.
- **`demostratius.py`** — lookup de demostratius: `este/eixe/aqueix`
  (tots tres col·lapsen cap a `aquest`, mateixa família + plurals) i el
  neutre `açò→això`. **Recreat 30/09/2026** (s'havia llevat del tot en
  passar a "pur diccionari del proveïdor de dades" i era un error: cap diccionari
  pot cobrir un paradigma gramatical tancat que el proveïdor de dades no llista).
  Font: `demostratius_avl.json` (paradigma sourced de
  `regles_dialectals_amb_evidencia.md` §1). `aquell`/`allò` són idèntics
  als dos dialectes i no tenen entrada. La taula INVERSA (`aqueix→eixe`,
  per a un hipotètic traductor oriental→occidental) es queda documentada
  al mateix fitxer sense implementar-se -- este motor només tradueix en
  un sentit.
- **`numerals.py`** — lookup exacte contra `numerals_general.json` (còpia
  de `numerales_limpio.json`, 180 files): tota la família huit/vuit,
  "dinou"/"disset" + derivats, i "díhuit"→"divuit" sense cap cas especial
  (és lookup exacte, no substitució de subcadena). Exclou 4 files de
  "vuitavat" que semblen una extracció trencada al fitxer font (mateix
  català repetit per a 4 valencians diferents).
- **`concordanca_dos_dues.py`** — regla de CONCORDANÇA (afegida
  01/10/2026, vore "DECISIÓ D'ARQUITECTURA"): corregix `dos→dues` quan el
  token immediatament anterior és `les`/`estes`/`eixes`/`aqueixes`/
  `aquelles`/`unes` (marcador de femení plural inequívoc, mai cap
  diccionari). No llig cap fitxer de dades -- la llista de marcadors és
  una constant xicoteta i tancada al mateix mòdul. NO cobrix casos
  "pelats" sense marcador davant (`dos entitats`) ni casos purament
  lèxics (`dos consonants`) -- vore la decisió per al perquè.
- **`relatiu_on.py`** — regla de PATRÓ (afegida 02/10/2026, vore
  "DECISIÓ D'ARQUITECTURA"): corregix `a on→on` com a relatiu/interrogatiu
  locatiu. Gestiona el cas del prefix elidit enganxat (`d'a on→d'on`).
  Font de l'evidència: `docs_gramatica/` (GEIEC/GNV completes), contrastat
  contra el benchmark abans d'implementar -- 3 altres diferències
  d'estes gramàtiques es van descartar per falta d'evidència real, vore
  la decisió.
- **`accentuacio.py`** — 2 regles de SUFIX productives (afegides
  30/09/2026, vesprada, vore "DECISIÓ D'ARQUITECTURA"): `-és→-ès`
  (`francés→francès`, mateix patró que 695 paraules literals de
  `lexic_acentuacio_general.json` però ara generalitzat a QUALSEVOL
  paraula) i `-éixer→-èixer` (`conéixer→conèixer`). Excepcions del primer
  patró (`és`/`més`, i 7 més trobades empíricament: `només`, `després`,
  `procés`, `congrés`, `accés`, `progrés`, `través`): set de Python, no
  fitxer -- cap diccionari diferencial pot confirmar que una paraula NO
  canvia.
- **`incoatius.py`** — regla de SUFIX productiva `-ix→-eix`
  (`establix→estableix`, afegida 30/09/2026), amb dos proteccions: mai
  toca paraules que ja acaben en "-eix" (`aparéixer`, `mateix`...) i
  llista negra de paraules reals acabades en consonant+ix que no són
  verbs (`baix`, `calaix`, `dibuix`, `guix`, `fix`, `prefix`, `sufix`).

## Mantindre `data/` sincronitzat amb les fonts

Les regles mai lligen `dades/lexic/` en temps d'execució: només lligen
les còpies de `data/` (així el paquet instal·lat funciona sol). Un canvi
en `dades/lexic/` no arriba al traductor fins que se sincronitza, des de
l'arrel del repositori:

```bash
python scripts/sync_data.py --check   # només mostra què ha canviat, no escriu res
python scripts/sync_data.py           # sincronitza de veres i mostra el mateix resum
```

El resum diu quines entrades s'han afegit o llevat per fitxer (no
sobreescriu en silenci). Els filtres (canònica, categoria, homògrafs) no
viuen ací: viuen en els carregadors de cada regla (`lexic.py`,
`numerals.py`...) i s'apliquen sols. Després de sincronitzar, `pytest` i
els benchmarks (baix).

## Com afegir dades noves

**Cas 1 — una paraula o forma concreta (la majoria)**: no cal tocar cap
`.py`, és consulta de diccionari.

1. Amb permís explícit, s'edita la font que toque de `dades/lexic/`
   (`lexico_general.json`, `conjugaciones_general.json` o
   `verbos_diferentes_conjugados.json`).
2. `python scripts/sync_data.py`.
3. `pytest` i `avlizador avalua` per a vore que no hi ha regressions.
4. Si una dada està mal, es corregix en la font (amb permís): res de
   llistes d'exclusió en Python.

**Cas 2 — un patró genuïnament productiu** (com `accentuacio.py` o
`incoatius.py`): és una regla nova, només quan un diccionari no pot
cobrir-ho per definició. spaCy proposa i els JSON validen; res de llistes
de paraules a mà. Es mesura primer amb els benchmarks, es crea
`rules/cat_val/nom_regla.py` amb la mateixa interfície que la resta
(`apply(tokens) -> tokens`, saltant `is_translated`) i es registra en
`RuleEngineInvers` (`rules/cat_val/engine.py`) DESPRÉS de les capes de
diccionari.

## Avaluar

```bash
avlizador avalua --benchmarks manual   # el benchmark d'avaluació (manual mescla, 458)
avlizador avalua --motor               # tots, i també el motor sol
avlizador avalua --llista              # els benchmarks disponibles (dades/benchmarks/)
```

Per a comparar amb altres sistemes (regles regex antigues, LLM) seguix
`pipeline/03_seleccio_de_model/evalua_models.py` (`--model traductor_ml`
= sistema principal, `--model traductor` = motor sol, `--direccio
cat-val --benchmark ...`). Cal el paquet instal·lat en l'entorn
(`pip install -e .` des de l'arrel).

## Proves

```bash
pip install -e ".[kenlm,avaluacio,dev]"   # en Windows kenlm no s'instal·la: ".[avaluacio,dev]"
pytest
```

`tests/test_doctests.py` passa els doctests de tots els mòduls
d'`avlizador` (701 el 30/10/2026; cada regla porta els seus en el
docstring) i `tests/test_api_cli.py` prova l'API i les ordres. Els
doctests criden spaCy de veres (`ca_core_news_md`, que s'instal·la amb
el paquet). **Els doctests no basten**: tota regla o dada nova es mesura
també amb els benchmarks.
