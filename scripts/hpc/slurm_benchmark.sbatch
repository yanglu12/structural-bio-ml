#!/bin/bash
#SBATCH --job-name=sbml-benchmark
# Single-node SLURM job: RNA + protein + dock + report
#
# Submit via:
#   bash scripts/hpc/submit_slurm.sh
# Or directly:
#   sbatch --export=ALL,REPO_ROOT=$PWD,CONFIG=$PWD/config/benchmark.example.yaml scripts/hpc/slurm_benchmark.sbatch

set -euo pipefail

REPO_ROOT="${REPO_ROOT:-$(pwd)}"
CONFIG="${CONFIG:-$REPO_ROOT/config/benchmark.example.yaml}"
CONDA_ENV="${CONDA_ENV:-sbml-gpu}"

cd "$REPO_ROOT"
mkdir -p logs data/results

echo "=== SBML pipeline on $(hostname) at $(date) ==="
echo "REPO_ROOT=$REPO_ROOT"
echo "CONFIG=$CONFIG"
echo "CUDA_VISIBLE_DEVICES=${CUDA_VISIBLE_DEVICES:-unset}"

# Activate conda/mamba environment (adjust for your HPC module system)
if command -v conda &>/dev/null; then
  eval "$(conda shell.bash hook)"
  conda activate "$CONDA_ENV" || true
fi

export SBML_OUTPUT_ROOT="$REPO_ROOT/data/results"
export HF_HOME="${HF_HOME:-$REPO_ROOT/.cache/huggingface}"
export TRANSFORMERS_CACHE="$HF_HOME"

python "$REPO_ROOT/scripts/run_pipeline.py" \
  --config "$CONFIG" \
  --base-dir "$REPO_ROOT"

echo "=== Done at $(date) ==="
