"""Protein folding pipeline stage."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from structural_bio.protein.colabfold import run_colabfold
from structural_bio.protein.esmfold import compute_ca_rmsd, fold_esmfold


def run_protein_pipeline(
    fasta: str | Path,
    out_dir: str | Path,
    method: str = "esmfold",
    reference_pdb: str | Path | None = None,
    cpu_only: bool = False,
) -> dict[str, Any]:
    """Run protein structure prediction; returns paths and metrics."""
    out = Path(out_dir)
    if method == "colabfold":
        manifest = run_colabfold(input_fasta=fasta, out_dir=out_dir)
        pdb_path = next(out.glob("*.pdb"), out / "model.pdb")
    else:
        manifest = fold_esmfold(
            input_fasta=fasta,
            out_dir=out_dir,
            cpu_only=cpu_only,
        )
        pdb_path = out / "model.pdb"

    if reference_pdb and pdb_path.exists():
        rmsd = compute_ca_rmsd(pdb_path, reference_pdb)
        if rmsd is not None:
            manifest.metrics["ca_rmsd"] = rmsd
            manifest.save(out / "run_manifest.json")

    return {
        "stage": "protein",
        "method": method,
        "manifest": out / "run_manifest.json",
        "pdb": pdb_path if pdb_path.exists() else None,
        "metrics": manifest.metrics,
        "duration_seconds": manifest.duration_seconds,
        "notes": manifest.notes,
    }
