"""RNA folding pipeline stage."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from structural_bio.io import RunManifest
from structural_bio.rna.compare import compare_and_save


def run_rna_pipeline(
    fasta: str | Path,
    out_dir: str | Path,
    reference: str | Path | None = None,
    methods: list[str] | None = None,
) -> dict[str, Any]:
    """Run RNA secondary structure comparison; returns manifest + comparison paths."""
    manifest = compare_and_save(
        input_fasta=fasta,
        out_dir=out_dir,
        reference_path=reference,
        methods=methods,
    )
    out = Path(out_dir)
    return {
        "stage": "rna",
        "manifest": out / "run_manifest.json",
        "comparison": out / "comparison.json",
        "plot": out / "structure_comparison.png",
        "metrics": manifest.metrics,
        "duration_seconds": manifest.duration_seconds,
    }
