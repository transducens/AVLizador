#!/bin/bash
# genera.sh -- corpus sintètic d'homògrafs amb un model obert, a Abaco
# (01/12/2026). Vore genera.py.
#
# Una tasca per grup d'homògrafs (9). Cada tasca arranca el seu Ollama en 3
# GPU (Qwen 3.6 35B-A3B en Q4 fa 21,7 GB i les GPU d'Abaco en tenen 11; amb 2
# no cap i els experts van a la CPU: 2,8 tokens/s en lloc de ~100) i fa
# genera -> filtra -> verifica. Es pot tornar a llançar: continua on ho deixà.
#
# Llançar-ho des de la carpeta que té genera.py i fitxes_sentits/:
#   BRUTES=30 sbatch --array=0-8%2 genera.sh    # prova: 30 frases brutes per grup
#   BRUTES=400 sbatch --array=0-8%2 genera.sh   # complet
#   SENSE_PENSA=1 ...                           # sense la segona verificació amb raonament
#   NOMES_VERIFICA=1 ...                        # només la verificació
# Eixides en ./dades/{brut,filtrades,verificades}/<grup>.jsonl; el pas
# `valencia` es fa en local (AVLizador de main).

#SBATCH --job-name=sint-obert
#SBATCH --output=logs/%A_%a_sintetic.out
#SBATCH --error=logs/%A_%a_sintetic.err
#SBATCH --gres=gpu:3
#SBATCH --cpus-per-task=8
#SBATCH --mem=24G
#SBATCH --time=12:00:00

set -euo pipefail

GRUPS=(calces cop deu fartanera manca nou panotxa reeixida rentadora)
GRUP="${GRUPS[${SLURM_ARRAY_TASK_ID:-0}]}"
MODEL="${MODEL:-qwen3.6:35b-a3b}"
DIR="${SLURM_SUBMIT_DIR:-$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)}"
DADES="${DADES:-$DIR/dades}"
BENCH="${BENCHMARKS:-$HOME/scrapeo/AVLizador/dades/benchmarks}"
LOGS="$DIR/logs"
mkdir -p "$LOGS" "$DADES"
echo "Grup: $GRUP (tasca ${SLURM_ARRAY_TASK_ID:-0}), model $MODEL, en $(hostname)"

if [[ -z "${CUDA_VISIBLE_DEVICES:-}" ]]; then
    echo "ERROR: SLURM no ha assignat cap GPU (CUDA_VISIBLE_DEVICES buit)." >&2
    exit 1
fi
echo "GPU: $CUDA_VISIBLE_DEVICES"

export PYTHONIOENCODING=utf-8
export PATH="$HOME/ollama/bin:$PATH"
PORT=$((11700 + ${SLURM_ARRAY_TASK_ID:-0}))
export OLLAMA_HOST="127.0.0.1:$PORT"
export OLLAMA_MODELS="${OLLAMA_MODELS:-$HOME/ollama_models}"
# Vulkan fora (no respecta CUDA_VISIBLE_DEVICES); SPREAD per a repartir el
# model entre les GPU.
export OLLAMA_VULKAN=0 GGML_VK_VISIBLE_DEVICES=-1 OLLAMA_SCHED_SPREAD=true
ollama serve > "$LOGS/ollama_${GRUP}_${SLURM_JOB_ID:-local}.log" 2>&1 &
PID_OLLAMA=$!
trap 'kill "$PID_OLLAMA" 2>/dev/null || true' EXIT

for _ in $(seq 60); do
    curl -s "http://$OLLAMA_HOST/api/tags" > /dev/null && break
    sleep 2
done
curl -s "http://$OLLAMA_HOST/api/tags" > /dev/null || { echo "ERROR: Ollama no arranca" >&2; exit 1; }
ollama --version

COMU=(--fitxes "$DIR/fitxes_sentits" --dades "$DADES" --grups "$GRUP")
cd "$DIR"
if [[ -z "${NOMES_VERIFICA:-}" ]]; then  # NOMES_VERIFICA=1: només la verificació (sobre filtrades/)
    python3 genera.py genera "${COMU[@]}" --brutes "${BRUTES:-200}" --model "$MODEL" \
        --ollama-url "http://$OLLAMA_HOST"
    python3 genera.py filtra "${COMU[@]}" --benchmarks "$BENCH/homografs" "$BENCH/manual" "$BENCH/curat_151"
fi
python3 genera.py verifica "${COMU[@]}" --model "$MODEL" --ollama-url "http://$OLLAMA_HOST" ${SENSE_PENSA:+--sense-pensa}
grep -iE "offload|layers" "$LOGS/ollama_${GRUP}_${SLURM_JOB_ID:-local}.log" | tail -3 || true
