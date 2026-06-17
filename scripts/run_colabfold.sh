#!/usr/bin/env bash
# Run ColabFold on a cloud GPU machine (Linux recommended)
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
INPUT="${1:-$REPO_ROOT/examples/protein/demo_enzyme.fasta}"
OUT="${2:-$REPO_ROOT/data/results/protein_colabfold}"

if ! command -v colabfold_batch &>/dev/null; then
  echo "Install ColabFold: pip install colabfold[alphafold-minus-jax]"
  exit 1
fi

mkdir -p "$OUT"
echo "==> Running ColabFold on $INPUT -> $OUT"
colabfold_batch "$INPUT" "$OUT" --msa-mode MMseqs2

echo "==> Done. Best model:"
ls -1 "$OUT"/*.pdb 2>/dev/null | head -1
