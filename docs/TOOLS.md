# Tools — Install matrix and licenses

## Summary matrix

| Tool | Install | GPU | License | Windows native |
|------|---------|-----|---------|----------------|
| ViennaRNA | `pip install ViennaRNA` or bioconda | No | Custom (academic free) | pip often works |
| EternaFold | `conda install -c bioconda eternafold` | No | BSD-3-Clause | Use WSL2 |
| MXfold2 | pip wheel / bioconda | Optional | MIT | Limited |
| Arnie | `pip install arnie` | No | MIT | Yes |
| forgi | `pip install forgi` | No | GPL-3.0 | Yes |
| ESMFold | `pip install torch transformers` | Optional | MIT | Yes (CPU slow) |
| ColabFold | `pip install colabfold[alphafold-minus-jax]` | Recommended | MIT | Use WSL2/cloud |
| AutoDock Vina | `conda install -c conda-forge vina` | No | Apache 2.0 | conda via WSL2 |
| Meeko | `pip install meeko rdkit` | No | Apache 2.0 | Yes |
| DiffDock | Docker `rbgcsail/diffdock` | Recommended | MIT | Docker/WSL2 |

## Environment files

| File | Purpose |
|------|---------|
| `environment.yml` | Base Python + RNA pip extras |
| `environments/rna.yml` | Full RNA bioconda stack |
| `environments/protein.yml` | PyTorch + transformers |
| `environments/gpu_optional.yml` | ColabFold, MXfold2 for cloud GPU |

## Platform notes

### Windows

- **Native:** ViennaRNA via pip, ESMFold via transformers, forgi, Arnie.
- **WSL2 recommended:** EternaFold, MXfold2, Vina (conda-forge), ColabFold.
- Run `scripts/setup_wsl.sh` inside Ubuntu WSL.

### Cloud GPU (Colab, Kaggle, Lambda)

1. Clone repo and `pip install -e ".[all]"`.
2. Run `scripts/run_colabfold.sh` for AF2-quality folding.
3. Optional: `docker pull rbgcsail/diffdock` for ML docking.
4. Copy `data/results/` back for notebook analysis.

### Model caches

Set Hugging Face cache to avoid re-downloads:

```bash
export HF_HOME=~/.cache/huggingface
export TRANSFORMERS_CACHE=$HF_HOME
```

ESMFold model: `facebook/esmfold_v1` (~2.8 GB).

## Output artifacts

Each CLI subcommand writes `run_manifest.json`:

```json
{
  "command": "sbml rna fold",
  "duration_seconds": 1.234,
  "inputs": { "fasta": "..." },
  "outputs": { "comparison_json": "..." },
  "metrics": { "vienna": { "f1": 0.85 } },
  "tool_versions": { "viennarna": "2.6.4" }
}
```

## Tools intentionally excluded

| Tool | Reason |
|------|--------|
| AlphaFold3 | Non-commercial license |
| SPOT-RNA v1 | TensorFlow 1.14 dependency |
| Rosetta FARFAR2 local | Complex build; use web server instead |
| NUPACK | Licensing restrictions for redistribution |

## Troubleshooting

### ViennaRNA import fails
```bash
pip install ViennaRNA
# or
conda install -c bioconda viennarna
```

### EternaFold not on PATH
Install via bioconda inside WSL2; verify with `which eternafold`.

### Vina not found
```bash
conda install -c conda-forge vina
```

### Meeko receptor prep fails
Use pre-baked receptor: `examples/protein/1crn.pdb`. For production, prepare PDBQT manually with Meeko CLI or Open Babel.

### ESMFold OOM on GPU
Use `--cpu-only` flag or shorten sequence (<150 aa for demos).
