#!/bin/bash
# metriques.sh -- MetricX-24 i CometKiwi en Abaco per a l'experiment del
# biaix. Vore metricx.py, cometkiwi.py i DECISIONS.md (prova 6).
#
# Entorn (el de XCOMET d'Abaco, ~/venvs/comet: torch cu128, unbabel-comet,
# transformers) + `pip install accelerate` (MetricX XL repartit en 3 GPU) +
# el codi de MetricX clonat en ~/metricx (github.com/google-research/metricx).
# CometKiwi és d'accés restringit: acceptar les condicions en la pàgina del
# model amb el compte del token de ~/.cache/huggingface/token.
#
# Abans: les mostres en ~/scrapeo/AVLizador/dades/biaix_metriques/.
#
# Llançar-ho (des de ~/scrapeo/AVLizador/experiments/biaix_metriques):
#   METRICA=metricx LIMIT=10 sbatch --gres=gpu:3 metriques.sh     # prova
#   METRICA=metricx sbatch --gres=gpu:3 metriques.sh              # tanda A (ref + qe)
#   METRICA=metricx MOSTRA=../../dades/biaix_metriques/mostra_1000_b.jsonl sbatch --gres=gpu:3 metriques.sh
#   METRICA=cometkiwi sbatch metriques.sh                         # wmt22, fp32, 1 GPU
#   METRICA=metricx CREUADES=1 sbatch --gres=gpu:3 metriques.sh   # prova 6b: referència creuada (ref)
#   METRICA=cometkiwi MODEL=Unbabel/wmt23-cometkiwi-da-xl PRECISIO=fp16 sbatch metriques.sh
#
#SBATCH --job-name=biaix_metriques
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=4
#SBATCH --mem=64G
#SBATCH --time=04:00:00
#SBATCH --output=logs/%j_metriques.out
#SBATCH --error=logs/%j_metriques.out
set -euo pipefail

cd "${SLURM_SUBMIT_DIR:-$(dirname "$0")}"
mkdir -p logs
if [[ -n "${SLURM_JOB_ID:-}" && -z "${CUDA_VISIBLE_DEVICES:-}" ]]; then
    echo "ERROR: SLURM no ha assignat cap GPU (CUDA_VISIBLE_DEVICES buit)." >&2
    exit 1
fi
export PYTHONIOENCODING=utf-8
echo "Mètrica: ${METRICA:?METRICA=metricx|cometkiwi}; GPU: ${CUDA_VISIBLE_DEVICES:-totes}; en $(hostname); $(date)"
nvidia-smi --query-gpu=index,name,memory.used --format=csv
PY="${PYTHON:-$HOME/venvs/comet/bin/python}"
"$PY" -c "import torch, transformers, comet; print('torch', torch.__version__, '| transformers', transformers.__version__, '| comet', comet.__version__)"

OPCIONS=(${LIMIT:+--limit "$LIMIT"} ${MOSTRA:+--mostra "$MOSTRA"} ${MODEL:+--model "$MODEL"} ${LOT:+--lot "$LOT"})
case "$METRICA" in
    metricx)
        git -C "$HOME/metricx" log -1 --format='MetricX: %h %cd'
        "$PY" metricx.py "${OPCIONS[@]}" ${MODES:+--modes $MODES} ${CREUADES:+--creuades} ;;
    cometkiwi)
        "$PY" cometkiwi.py "${OPCIONS[@]}" --precisio "${PRECISIO:-fp32}" ;;
    *) echo "METRICA desconeguda: $METRICA" >&2; exit 1 ;;
esac
echo "Fi: $(date)"
