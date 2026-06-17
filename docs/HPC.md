# HPC and Cloud Execution

This repo is designed for **batch Python scripts** and **callable pipeline functions**, not notebooks. Use the same entry points on a laptop, SLURM cluster, or cloud GPU VM.

## Entry points

| Command | Use case |
|---------|----------|
| `sbml pipeline run -c config/benchmark.example.yaml` | Full end-to-end job |
| `python scripts/run_pipeline.py -c config/benchmark.example.yaml` | Same, script form |
| `python scripts/run_rna.py -i ... -o ...` | RNA stage only |
| `python scripts/run_protein.py -i ... -o ...` | Protein stage only |
| `python scripts/run_dock.py --receptor ... --ligand ... -o ...` | Docking stage only |

## Programmatic API (import in your own HPC driver)

```python
from structural_bio.pipelines import load_job_config, run_full_pipeline
from structural_bio.pipelines import run_rna_pipeline, run_protein_pipeline, run_dock_pipeline

# Full job from YAML
summary = run_full_pipeline("config/benchmark.example.yaml", base_dir="/path/to/repo")

# Or individual stages
run_rna_pipeline("examples/rna/guanine_riboswitch.fasta", "data/results/rna",
                 reference="examples/rna/reference.db")
run_protein_pipeline("examples/protein/demo_enzyme.fasta", "data/results/protein",
                     method="esmfold", reference_pdb="examples/protein/1crn.pdb")
run_dock_pipeline("examples/protein/1crn.pdb", "examples/docking/ligand.sdf",
                  "data/results/dock", center=(10, 25, 20))
```

## Job configuration

Copy and edit [`config/benchmark.example.yaml`](../config/benchmark.example.yaml):

```yaml
job_name: my-job
run_rna: true
run_protein: true
run_dock: true
protein_method: esmfold   # or colabfold on GPU nodes
protein_cpu_only: false
```

### Environment variable overrides

Useful when the scheduler injects paths:

| Variable | Overrides |
|----------|-------------|
| `SBML_OUTPUT_ROOT` | `output_root` |
| `SBML_RNA_FASTA` | `rna_fasta` |
| `SBML_PROTEIN_METHOD` | `protein_method` |
| `SBML_CPU_ONLY=true` | Force CPU for ESMFold |
| `SBML_SKIP_RNA=true` | Skip RNA stage |
| `SBML_SKIP_PROTEIN=true` | Skip protein stage |
| `SBML_SKIP_DOCK=true` | Skip docking stage |
| `HF_HOME` | Hugging Face model cache |

## SLURM (HPC)

```bash
# 1. Create environment on login node
conda env create -f environments/gpu_optional.yml
conda activate sbml-gpu
pip install -e ".[all]"

# 2. Submit job
bash scripts/hpc/submit_slurm.sh config/benchmark.example.yaml

# 3. Monitor
tail -f logs/sbml-<jobid>.out
```

Edit `scripts/hpc/slurm_benchmark.sbatch` for your site's module/conda setup (`CONDA_ENV`, partition, GPU type).

### Multi-stage SLURM workflow (optional)

Run stages as dependent jobs if your cluster limits GPU queue time:

```bash
JOB_RNA=$(sbatch --parsable scripts/hpc/slurm_rna.sbatch)
JOB_PROT=$(sbatch --parsable --dependency=afterok:$JOB_RNA scripts/hpc/slurm_protein.sbatch)
sbatch --dependency=afterok:$JOB_PROT scripts/hpc/slurm_dock.sbatch
```

(You can split `slurm_benchmark.sbatch` into per-stage batch files using the same `scripts/run_*.py` wrappers.)

## Cloud GPU VM

```bash
git clone <repo> && cd structural-bio-ml
bash scripts/cloud/run_pipeline.sh config/benchmark.example.yaml
```

Set `CONDA_ENV` and `HF_HOME` to persistent storage so model weights are cached across runs.

For ColabFold-only protein folding:

```bash
bash scripts/run_colabfold.sh examples/protein/demo_enzyme.fasta data/results/protein_colabfold
```

## Output artifacts

Each stage writes `run_manifest.json`. The full pipeline also writes:

- `data/results/pipeline_summary.json` — all stage results + timing
- `data/results/pipeline_manifest.json` — top-level manifest
- `data/results/benchmark_report.json` — aggregated metrics
- `data/results/benchmark_dashboard.png` — summary plot (if matplotlib available)

These JSON files are designed for downstream ingestion (dashboards, CI, object storage on cloud).
