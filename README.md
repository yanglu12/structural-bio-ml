# Structural Bio ML

A portfolio showcase repo that orchestrates **RNA secondary structure** and **protein fold-and-dock** tools as **batch Python pipelines** for local, HPC (SLURM), and cloud GPU environments.

Compare classical thermodynamic methods with deep learning, measure accuracy against published structures, and run end-to-end jobs from a single YAML config.

## Problem statement

**Benchmark case study:** Predict how a guanine riboswitch aptamer folds in 2D, fold crambin (1CRN) in 3D, and dock benzamidine into the binding site.

| Step | Input | Target | Metric |
|------|-------|--------|--------|
| RNA 2° structure | 67 nt riboswitch FASTA | Dot-bracket vs reference | F1 / MCC |
| Protein folding | 46 aa crambin FASTA | PDB vs crystal structure | Cα RMSD, pLDDT |
| Docking | Folded PDB + ligand SDF | Binding pose | Vina affinity (kcal/mol) |

## Quick start (local)

```bash
cd structural-bio-ml
pip install -e ".[dev]"
pip install pyyaml

# Full pipeline from config
sbml pipeline run -c config/benchmark.example.yaml

# Or equivalent script
python scripts/run_pipeline.py -c config/benchmark.example.yaml
```

## Individual stages

```bash
# RNA
python scripts/run_rna.py \
  -i examples/rna/guanine_riboswitch.fasta \
  -r examples/rna/reference.db \
  -o data/results/rna/

# Protein (pip install -e ".[protein]")
python scripts/run_protein.py \
  -i examples/protein/demo_enzyme.fasta \
  -o data/results/protein/ \
  --reference-pdb examples/protein/1crn.pdb

# Docking (pip install -e ".[dock]" + conda install -c conda-forge vina)
python scripts/run_dock.py \
  --receptor examples/protein/1crn.pdb \
  --ligand examples/docking/ligand.sdf \
  -o data/results/dock/ \
  --center 10 25 20
```

## HPC (SLURM)

```bash
conda env create -f environments/gpu_optional.yml
conda activate sbml-gpu
pip install -e ".[all]"

bash scripts/hpc/submit_slurm.sh config/benchmark.example.yaml
```

See [docs/HPC.md](docs/HPC.md) for environment variables, programmatic API, and cloud VM instructions.

## Cloud GPU

```bash
bash scripts/cloud/run_pipeline.sh config/benchmark.example.yaml
```

## Programmatic API

```python
from structural_bio.pipelines import run_full_pipeline, run_rna_pipeline

summary = run_full_pipeline("config/benchmark.example.yaml")
```

## Repository layout

```
structural-bio-ml/
├── src/structural_bio/       # Package + sbml CLI
│   └── pipelines/            # Callable HPC/cloud pipeline stages
├── scripts/                  # Runnable stage scripts
│   ├── run_pipeline.py       # End-to-end batch job
│   ├── hpc/                  # SLURM submission
│   └── cloud/                # Cloud VM runner
├── config/                   # Job YAML configs
├── examples/                 # Benchmark inputs
├── environments/             # Conda envs
└── docs/                     # HPC, tools, literature
```

## CLI reference

| Command | Description |
|---------|-------------|
| `sbml pipeline run -c config.yaml` | Full benchmark pipeline |
| `sbml rna fold ...` | RNA-only |
| `sbml protein fold ...` | Protein-only |
| `sbml dock vina ...` | Docking-only |
| `sbml report ...` | Aggregate metrics JSON |

## License

MIT for this repository's code. Third-party tools have their own licenses—see [docs/TOOLS.md](docs/TOOLS.md).
