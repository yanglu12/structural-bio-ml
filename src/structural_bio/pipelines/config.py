"""Job configuration for batch/HPC/cloud pipeline runs."""

from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any


@dataclass
class JobConfig:
    """Single job definition — load from YAML/JSON or environment overrides."""

    job_name: str = "structural-bio-benchmark"
    output_root: str = "data/results"

    # RNA stage
    rna_fasta: str = "examples/rna/guanine_riboswitch.fasta"
    rna_reference: str = "examples/rna/reference.db"
    rna_methods: list[str] = field(default_factory=lambda: ["vienna", "eternafold", "mxfold2"])
    rna_out: str = "data/results/rna"
    run_rna: bool = True

    # Protein stage
    protein_fasta: str = "examples/protein/demo_enzyme.fasta"
    protein_reference_pdb: str = "examples/protein/1crn.pdb"
    protein_method: str = "esmfold"
    protein_cpu_only: bool = False
    protein_out: str = "data/results/protein"
    run_protein: bool = True

    # Docking stage
    dock_receptor: str = ""  # empty => use folded PDB or protein_reference_pdb
    dock_ligand: str = "examples/docking/ligand.sdf"
    dock_center: list[float] | None = None
    dock_size: list[float] = field(default_factory=lambda: [18.0, 18.0, 18.0])
    dock_exhaustiveness: int = 8
    dock_out: str = "data/results/dock"
    run_dock: bool = True

    # Report
    report_out: str = "data/results/benchmark_report.json"
    plot_out: str = "data/results/benchmark_dashboard.png"
    run_report: bool = True

    def resolve_paths(self, base_dir: str | Path | None = None) -> JobConfig:
        base = Path(base_dir or os.getcwd()).resolve()
        path_fields = [
            "output_root",
            "rna_fasta",
            "rna_reference",
            "rna_out",
            "protein_fasta",
            "protein_reference_pdb",
            "protein_out",
            "dock_receptor",
            "dock_ligand",
            "dock_out",
            "report_out",
            "plot_out",
        ]
        data = asdict(self)
        for key in path_fields:
            value = data[key]
            if value and not Path(value).is_absolute():
                data[key] = str((base / value).resolve())
        return JobConfig(**data)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _load_yaml_or_json(path: Path) -> dict[str, Any]:
    text = path.read_text(encoding="utf-8")
    if path.suffix in {".yaml", ".yml"}:
        try:
            import yaml  # type: ignore
        except ImportError as exc:
            raise ImportError(
                "PyYAML required for YAML configs: pip install pyyaml"
            ) from exc
        return yaml.safe_load(text) or {}
    return json.loads(text)


def load_job_config(
    config_path: str | Path | None = None,
    base_dir: str | Path | None = None,
) -> JobConfig:
    """Load config from file and apply SBML_* environment overrides."""
    if config_path:
        raw = _load_yaml_or_json(Path(config_path))
        cfg = JobConfig(**{k: v for k, v in raw.items() if k in JobConfig.__dataclass_fields__})
    else:
        cfg = JobConfig()

    # Environment overrides (common on HPC schedulers)
    env_map = {
        "SBML_JOB_NAME": "job_name",
        "SBML_OUTPUT_ROOT": "output_root",
        "SBML_RNA_FASTA": "rna_fasta",
        "SBML_RNA_REFERENCE": "rna_reference",
        "SBML_RNA_OUT": "rna_out",
        "SBML_PROTEIN_FASTA": "protein_fasta",
        "SBML_PROTEIN_METHOD": "protein_method",
        "SBML_PROTEIN_OUT": "protein_out",
        "SBML_DOCK_RECEPTOR": "dock_receptor",
        "SBML_DOCK_LIGAND": "dock_ligand",
        "SBML_DOCK_OUT": "dock_out",
        "SBML_REPORT_OUT": "report_out",
    }
    data = cfg.to_dict()
    for env_key, field_name in env_map.items():
        if os.environ.get(env_key):
            data[field_name] = os.environ[env_key]

    for flag, field_name in [
        ("SBML_CPU_ONLY", "protein_cpu_only"),
        ("SBML_SKIP_RNA", "run_rna"),
        ("SBML_SKIP_PROTEIN", "run_protein"),
        ("SBML_SKIP_DOCK", "run_dock"),
    ]:
        val = os.environ.get(flag)
        if val is not None:
            if field_name.startswith("run_"):
                data[field_name] = val.lower() not in {"1", "true", "yes"}
            else:
                data[field_name] = val.lower() in {"1", "true", "yes"}

    resolved = JobConfig(**data)
    return resolved.resolve_paths(base_dir)
