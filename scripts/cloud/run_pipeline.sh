#!/usr/bin/env bash
# Run full pipeline on a cloud GPU VM (AWS/GCP/Azure/Lambda/RunPod)
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
CONFIG="${1:-$REPO_ROOT/config/benchmark.example.yaml}"

cd "$REPO_ROOT"

if command -v conda &>/dev/null; then
  eval "$(conda shell.bash hook)"
  conda activate "${CONDA_ENV:-sbml-gpu}" 2>/dev/null || \
    conda env create -f environments/gpu_optional.yml -y && conda activate sbml-gpu
fi

export HF_HOME="${HF_HOME:-$REPO_ROOT/.cache/huggingface}"
export TRANSFORMERS_CACHE="$HF_HOME"
export SBML_CPU_ONLY="${SBML_CPU_ONLY:-false}"

echo "Starting cloud pipeline with config: $CONFIG"
python scripts/run_pipeline.py --config "$CONFIG" --base-dir "$REPO_ROOT"
