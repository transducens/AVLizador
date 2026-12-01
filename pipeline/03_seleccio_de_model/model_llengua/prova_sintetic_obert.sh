#!/bin/bash
# prova_sintetic_obert.sh -- Llança en Abaco la prova del KenLM amb el corpus
# sintètic d'homògrafs v2 (01/12/2026, petició de l'usuari). Prova a banda:
# el model del sistema (2.0.1) no es toca.
#
# Corpus sintètics (origen en dades/sintetic_homografs*/README):
#   sintètic v1 (25/11)              dades/sintetic_homografs/ (equilibrat, 820 frases)
#   sintètic v2 (01/12, Qwen 3.6)    dades/sintetic_homografs_obert/corpus/
#
# KenLM (ordre 5, mateixa poda que el del sistema), tots amb les frases
# sintètiques x3 i comparats amb la taula de freqüències del sistema (el
# millor del 26/11, document viu 4.29-4.31):
#   valencia_net_dogv2_sintb3     + v1 (si ja està entrenat, no es torna a entrenar)
#   valencia_net_dogv2_sintv2_3   + v2
#   valencia_net_dogv2_sintv12_3  + v1 + v2
# Comparació (compara_models.sh): sistema, v1, v2 i v1+v2, amb el
# classificador del sistema i el criteri del sistema; homògrafs v1 i v2,
# manual i 151; detall de cada decisió.
#
# Fitxers que han d'estar en Abaco (els sintètics es generen en local amb
# prepara_sintetic.py i van en la branca):
#   dades/macocu/kenlm/valencia_net_dogv2.txt, _o5.binary, _freq.json   (el sistema)
#   dades/macocu/kenlm/sentit/sentit_dogv2_avl.json
#   dades/sintetic_homografs/sintetic_b_x3.txt
#   dades/sintetic_homografs_obert/sintetic_v2_x3.txt
#   dades/sintetic_homografs_obert/sintetic_v12_x3.txt
#
# NO és un job: s'executa en el node de login i encua.
# Ús (des de ~/scrapeo/AVLizador, en la branca kenlm-sintetic-obert):
#   bash pipeline/03_seleccio_de_model/model_llengua/prova_sintetic_obert.sh
#   NOMES_COMPARA=1 bash .../prova_sintetic_obert.sh     # ja estan entrenats
#   LEMES=1 bash .../prova_sintetic_obert.sh   # (01/12/2026) l'opció amb lemes: lematitza el sintètic v2 x3,
#       l'afig a valencia_net_dogv2_lemes.txt, entrena valencia_net_dogv2_lemes_sintv2_3 i compara amb la
#       2.0.1 (kenlm_lemes_ref_dogv2_c1); taula de freqüències de lemes del sistema
# Resultats: pipeline/03_seleccio_de_model/resultats/compara_models_<data>_sintetic_obert{,_detall}.{md,json}

set -euo pipefail

ARREL="$(git -C "$(dirname "${BASH_SOURCE[0]}")" rev-parse --show-toplevel)"
cd "$ARREL"
echo "Repo: $ARREL ($(git log -1 --format='%h %s'), branca $(git branch --show-current))"
DIR_LM="dades/macocu/kenlm"
MODEL_LL="pipeline/03_seleccio_de_model/model_llengua"
DIR_KENLM="pipeline/08_traduccio_corpus/macocu/kenlm"
BASE="$DIR_LM/valencia_net_dogv2.txt"
SENTIT="$ARREL/$DIR_LM/sentit/sentit_dogv2_avl.json"
declare -A SINT=([valencia_net_dogv2_sintb3]=dades/sintetic_homografs/sintetic_b_x3.txt
                 [valencia_net_dogv2_sintv2_3]=dades/sintetic_homografs_obert/sintetic_v2_x3.txt
                 [valencia_net_dogv2_sintv12_3]=dades/sintetic_homografs_obert/sintetic_v12_x3.txt)

if [[ -n "${LEMES:-}" ]]; then
    BASE_L="$DIR_LM/valencia_net_dogv2_lemes.txt"
    SINT_L="dades/sintetic_homografs_obert/sintetic_v2_x3_lemes.txt"
    NOM_L="valencia_net_dogv2_lemes_sintv2_3"
    for f in "$BASE_L" "$DIR_LM/valencia_net_dogv2_lemes_freq.json" "$DIR_LM/valencia_net_dogv2_lemes_o5.binary" "$SENTIT"; do
        [[ -s "$f" ]] || { echo "Falta $f (l'opció amb lemes de la 2.0.1)" >&2; exit 1; }
    done
    DEP_L=()
    if [[ -z "${NOMES_COMPARA:-}" ]]; then
        J1=$(cd "$DIR_KENLM" && ENTRADA=dades/sintetic_homografs_obert/sintetic_v2_x3.txt EIXIDA="$SINT_L"              sbatch --parsable --cpus-per-task=8 --mem=16G --time=01:00:00 lematitza_text.sh)
        echo "1. lematitza el sintètic v2: job $J1"
        J2=$(sbatch --parsable --dependency=afterok:$J1 --job-name=cat-lemes --time=00:20:00              --wrap "cat $BASE_L $SINT_L > $DIR_LM/$NOM_L.txt")
        J3=$(cd "$DIR_KENLM" && TEXT="$DIR_LM/$NOM_L.txt" NOM="$NOM_L"              sbatch --parsable --dependency=afterok:$J2 --job-name="kenlm-$NOM_L" entrena_kenlm.sh)
        echo "2. KenLM $NOM_L: job $J3 (després de $J2, que ajunta els textos)"
        DEP_L=(--dependency=afterok:$J3)
    fi
    MODELS_L="kenlm_dogv2_c1 kenlm_dogv2_sintv2_3_fs_c1 kenlm_lemes_ref_dogv2_c1 kenlm_lemes_ref_dogv2_sintv2_3_fs_c1"
    J4=$(cd "$MODEL_LL" && MODELS="$MODELS_L"          EXTRA="--benchmarks homografs homografs_v2 manual 151 --model-sentit $SENTIT --etiqueta sintetic_obert_lemes --marges 1 --per-defecte catala --lams 1.5 --lams-colisio 0.75 --lams-irresoluble 1.25 --desempats 2 --detall"          sbatch --parsable --time=06:00:00 --job-name="compara-sint-lemes" ${DEP_L[@]+"${DEP_L[@]}"} compara_models.sh)
    echo "3. compara: $MODELS_L   job $J4"
    exit 0
fi

for f in "$DIR_LM/valencia_net_dogv2_o5.binary" "$DIR_LM/valencia_net_dogv2_freq.json" "$SENTIT"; do
    [[ -s "$f" ]] || { echo "Falta $f (el sistema, per a comparar)" >&2; exit 1; }
done

JOBS=()
if [[ -z "${NOMES_COMPARA:-}" ]]; then
    [[ -s "$BASE" ]] || { echo "Falta $BASE" >&2; exit 1; }
    for v in "${!SINT[@]}"; do
        if [[ -s "$DIR_LM/${v}_o5.binary" && -z "${REENTRENA:-}" ]]; then
            echo "   $v: ja entrenat (REENTRENA=1 per a tornar-ho a fer)"
            continue
        fi
        [[ -s "${SINT[$v]}" ]] || { echo "Falta ${SINT[$v]} (prepara_sintetic.py)" >&2; exit 1; }
        cat "$BASE" "${SINT[$v]}" > "$DIR_LM/$v.txt"
        echo "   $v.txt: $(wc -l < "$DIR_LM/$v.txt") frases (+$(wc -l < "${SINT[$v]}") sintètiques)"
        J=$(cd "$DIR_KENLM" && TEXT="$DIR_LM/$v.txt" NOM="$v" \
            sbatch --parsable --job-name="kenlm-$v" entrena_kenlm.sh)
        echo "1. KenLM $v:   job $J"
        JOBS+=("$J")
    done
fi
DEP=()
[[ ${#JOBS[@]} -gt 0 ]] && DEP=(--dependency=afterok:"$(IFS=:; echo "${JOBS[*]}")")

MODELS="${MODELS:-kenlm_dogv2_c1 kenlm_dogv2_sintb3_fs_c1 kenlm_dogv2_sintv2_3_fs_c1 kenlm_dogv2_sintv12_3_fs_c1}"
ETIQUETA="${ETIQUETA:-sintetic_obert}"
J3=$(cd "$MODEL_LL" && \
     MODELS="$MODELS" \
     EXTRA="--benchmarks homografs homografs_v2 manual 151 --model-sentit $SENTIT --etiqueta $ETIQUETA --marges 1 --per-defecte catala --lams 1.5 --lams-colisio 0.75 --lams-irresoluble 1.25 --desempats 2 --detall" \
     sbatch --parsable --time=06:00:00 --job-name="compara-sint-obert" ${DEP[@]+"${DEP[@]}"} compara_models.sh)
echo "2. compara: $MODELS   job $J3${DEP:+ (després dels entrenaments)}"
