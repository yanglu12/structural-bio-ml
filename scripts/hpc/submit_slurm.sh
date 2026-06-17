#!/usr/bin/env bash
# Submit benchmark pipeline to SLURM (single-node job)
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
CONFIG="${1:-$REPO_ROOT/config/benchmark.example.yaml}"
PARTITION="${SLURM_PARTITION:-gpu}"
GPUS="${SLURM_GPUS:-1}"
CPUS="${SLURM_CPUS:-8}"
MEM="${SLURM_MEM:-32G}"
TIME="${SLURM_TIME:-04:00:00}"

mkdir -p "$REPO_ROOT/logs"

JOB_ID=$(sbatch --parsable \
  --job-name=sbml-benchmark \
  --partition="$PARTITION" \
  --nodes=1 \
  --ntasks=1 \
  --cpus-per-task="$CPUS" \
  --mem="$MEM" \
  --time="$TIME" \
  --gres="gpu:${GPUS}" \
  --output="$REPO_ROOT/logs/sbml-%j.out" \
  --error="$REPO_ROOT/logs/sbml-%j.err" \
  --export=ALL,REPO_ROOT="$REPO_ROOT",CONFIG="$CONFIG" \
  "$REPO_ROOT/scripts/hpc/slurm_benchmark.sbatch")

echo "Submitted job $JOB_ID"
echo "  tail -f $REPO_ROOT/logs/sbml-${JOB_ID}.out"
