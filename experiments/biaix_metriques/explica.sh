#!/bin/bash
# explica.sh -- Explicabilitat del jutge (prova 5): prova de les raons i valors
# de Shapley. Mateix jutge, model i Ollama que jutge.sh. Vore explica.py.
#
# Abans (fora de git, es copia amb scp):
#   ~/AVLizador/dades/biaix_metriques/explicabilitat/variants.jsonl
#
# Llançar-ho (des de ~/AVLizador/experiments/biaix_metriques):
#   sbatch --time=04:00:00 explica.sh      # es pot reprendre
#
#SBATCH --job-name=biaix_explica
#SBATCH --partition=gpu
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --output=logs/%j_explica.out
#SBATCH --error=logs/%j_explica.out
set -euo pipefail

cd "${SLURM_SUBMIT_DIR:-$(dirname "$0")}"
mkdir -p logs
MODEL="${MODEL:-qwen3.6:35b-a3b}"
PYTHON="${PYTHON:-python3}"
export PYTHONIOENCODING=utf-8

if [[ -n "${SLURM_JOB_ID:-}" && -z "${CUDA_VISIBLE_DEVICES:-}" ]]; then
    echo "ERROR: SLURM no ha assignat cap GPU (CUDA_VISIBLE_DEVICES buit)." >&2
    exit 1
fi
echo "Model: $MODEL; GPU: ${CUDA_VISIBLE_DEVICES:-totes}; en $(hostname); $(date)"

# Ollama propi del job, en un port propi. CUDA_DEVICE_ORDER=PCI_BUS_ID: sense
# això Ollama numera les GPU distint que SLURM i carrega en una altra.
PORT=$((11700 + ${SLURM_JOB_ID:-0} % 100))
export OLLAMA_HOST="127.0.0.1:$PORT"
export OLLAMA_MODELS="${OLLAMA_MODELS:-$HOME/ollama_models}"
export CUDA_DEVICE_ORDER=PCI_BUS_ID
command -v ollama > /dev/null || export PATH="$HOME/ollama/bin:$PATH"
command -v ollama > /dev/null || { echo "ERROR: no trobe ollama (ni en ~/ollama/bin)" >&2; exit 1; }
ollama serve > "logs/ollama_${SLURM_JOB_ID:-local}.log" 2>&1 &
PID_OLLAMA=$!
trap 'kill "$PID_OLLAMA" 2>/dev/null || true' EXIT
for _ in $(seq 60); do
    curl -s "http://$OLLAMA_HOST/api/tags" > /dev/null && break
    sleep 2
done
curl -s "http://$OLLAMA_HOST/api/tags" > /dev/null || { echo "ERROR: Ollama no arranca" >&2; exit 1; }
ollama --version
ollama show "$MODEL" --modelfile | grep -m1 "^FROM" || true

"$PYTHON" explica.py executa --model "$MODEL" --ollama-url "http://$OLLAMA_HOST"

grep -iE "offload|layers|VRAM" "logs/ollama_${SLURM_JOB_ID:-local}.log" | tail -3 || true
echo "Fi: $(date)"
