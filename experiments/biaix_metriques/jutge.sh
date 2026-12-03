#!/bin/bash
# jutge.sh -- Jutge LLM (GEMBA-ESA amb referència, sense raonament) en caimán.
# Vore jutge.py i DECISIONS.md (prova 1).
#
# Abans: la mostra en ~/AVLizador/dades/biaix_metriques/mostra_1000.jsonl
# (no està en git; es copia amb scp).
#
# Llançar-ho (des de ~/AVLizador/experiments/biaix_metriques):
#   LIMIT=10 sbatch jutge.sh    # prova: 10 frases x 2 condicions
#   sbatch jutge.sh             # tot (1.000 x 2); es pot reprendre
#   MOSTRA=../../dades/biaix_metriques/mostra_1000_b.jsonl sbatch jutge.sh   # segona tanda
#   CONDICIONS=VA ETIQUETA=Catalan sbatch jutge.sh   # control: VA amb l'etiqueta «Catalan»
#   CONDICIONS=CA ETIQUETA=Valencian sbatch jutge.sh # prova 7a: CA amb l'etiqueta «Valencian»
#   PROMPT=norma sbatch jutge.sh                      # prova 7b (PROMPT=exemples: prova 7c)
#
#SBATCH --job-name=biaix_jutge
#SBATCH --partition=gpu
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --output=logs/%j_jutge.out
#SBATCH --error=logs/%j_jutge.out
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

"$PYTHON" jutge.py --model "$MODEL" --ollama-url "http://$OLLAMA_HOST" ${LIMIT:+--limit "$LIMIT"} ${MOSTRA:+--mostra "$MOSTRA"} \
    ${CONDICIONS:+--condicions $CONDICIONS} ${ETIQUETA:+--etiqueta "$ETIQUETA"} ${PROMPT:+--prompt "$PROMPT"}

grep -iE "offload|layers|VRAM" "logs/ollama_${SLURM_JOB_ID:-local}.log" | tail -3 || true
echo "Fi: $(date)"
