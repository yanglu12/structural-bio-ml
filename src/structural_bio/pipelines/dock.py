"""Molecular docking pipeline stage."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from structural_bio.protein.vina import dock_vina


def run_dock_pipeline(
    receptor_pdb: str | Path,
    ligand: str | Path,
    out_dir: str | Path,
    center: tuple[float, float, float] | None = None,
    size: tuple[float, float, float] = (18.0, 18.0, 18.0),
    exhaustiveness: int = 8,
) -> dict[str, Any]:
    """Run AutoDock Vina docking; returns paths and affinity."""
    manifest = dock_vina(
        receptor_pdb=receptor_pdb,
        ligand_path=ligand,
        out_dir=out_dir,
        center=center,
        size=size,
        exhaustiveness=exhaustiveness,
    )
    out = Path(out_dir)
    return {
        "stage": "dock",
        "manifest": out / "run_manifest.json",
        "docked_pdbqt": out / "docked.pdbqt",
        "log": out / "vina.log",
        "metrics": manifest.metrics,
        "duration_seconds": manifest.duration_seconds,
        "notes": manifest.notes,
    }
