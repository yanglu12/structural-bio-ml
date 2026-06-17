#!/usr/bin/env bash
# Setup WSL2/Linux environment for RNA tools (ViennaRNA, EternaFold, MXfold2)
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO_ROOT"

echo "==> Installing Miniforge/Mamba if needed..."
if ! command -v mamba &>/dev/null; then
  if ! command -v conda &>/dev/null; then
    echo "Install Miniforge first: https://github.com/conda-forge/miniforge"
    exit 1
  fi
  CONDA=mamba
else
  CONDA=mamba
fi

echo "==> Creating RNA environment..."
$CONDA env create -f environments/rna.yml -y || $CONDA env update -f environments/rna.yml -y

echo "==> Creating protein environment..."
$CONDA env create -f environments/protein.yml -y || $CONDA env update -f environments/protein.yml -y

echo "==> Verifying ViennaRNA..."
$CONDA run -n sbml-rna python -c "import RNA; print('ViennaRNA OK')"

echo ""
echo "Setup complete. Activate with:"
echo "  conda activate sbml-rna    # RNA folding"
echo "  conda activate sbml-protein  # ESMFold"
echo ""
echo "Quick test:"
echo "  sbml rna fold -i examples/rna/guanine_riboswitch.fasta -r examples/rna/reference.db -o data/results/rna/"
