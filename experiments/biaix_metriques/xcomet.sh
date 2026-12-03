#!/bin/bash
# xcomet.sh -- XCOMET-XL amb referència en caimán. Vore xcomet.py i
# DECISIONS.md (prova 2).
#
# Entorn (una vegada, en el node d'entrada de caimán):
#   python3 -m venv ~/venvs/comet
#   ~/venvs/comet/bin/pip install --upgrade pip
#   ~/venvs/comet/bin/pip install torch --index-url https://download.pytorch.org/whl/cu128
#   ~/venvs/comet/bin/pip install unbabel-comet
#   ~/venvs/comet/bin/hf auth login   # token de lectura; XCOMET-XL és d'accés restringit
#                                     # (acceptar les condicions en la pàgina del model)
# Les GPU de caimán són Blackwell (RTX PRO 6000): fa falta torch amb CUDA 12.8.
#
# Abans: la mostra en ~/AVLizador/dades/biaix_metriques/mostra_1000.jsonl.
#
# Llançar-ho (des de ~/AVLizador/experiments/biaix_metriques):
#   LIMIT=10 sbatch xcomet.sh   # prova
#   sbatch xcomet.sh            # tot (1.000 x 2)
#   MOSTRA=../../dades/biaix_metriques/mostra_1000_b.jsonl sbatch xcomet.sh  # segona tanda
#   CREUADES=1 sbatch xcomet.sh  # prova 6b: hipòtesi amb la referència de l'altra varietat
#
#SBATCH --job-name=biaix_xcomet
#SBATCH --partition=gpu
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=48G
#SBATCH --output=logs/%j_xcomet.out
#SBATCH --error=logs/%j_xcomet.out
set -euo pipefail

cd "${SLURM_SUBMIT_DIR:-$(dirname "$0")}"
mkdir -p logs
if [[ -n "${SLURM_JOB_ID:-}" && -z "${CUDA_VISIBLE_DEVICES:-}" ]]; then
    echo "ERROR: SLURM no ha assignat cap GPU (CUDA_VISIBLE_DEVICES buit)." >&2
    exit 1
fi
export CUDA_DEVICE_ORDER=PCI_BUS_ID PYTHONIOENCODING=utf-8
echo "GPU: ${CUDA_VISIBLE_DEVICES:-totes}; en $(hostname); $(date)"
nvidia-smi --query-gpu=index,name,memory.used --format=csv
"${PYTHON:-$HOME/venvs/comet/bin/python}" xcomet.py ${LIMIT:+--limit "$LIMIT"} ${MOSTRA:+--mostra "$MOSTRA"} --precisio "${PRECISIO:-fp32}" ${CREUADES:+--creuades}
echo "Fi: $(date)"
