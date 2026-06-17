"""ColabFold wrapper for cloud GPU runs."""

from __future__ import annotations

import shutil
import subprocess
import time
from pathlib import Path

from structural_bio.io import RunManifest, ensure_out_dir, utc_now_iso


def run_colabfold(
    input_fasta: str | Path,
    out_dir: str | Path,
    use_msa_server: bool = True,
    num_models: int = 1,
) -> RunManifest:
    """Run colabfold_batch if installed (typically on Linux/cloud GPU)."""
    started = time.time()
    out = ensure_out_dir(out_dir)
    exe = shutil.which("colabfold_batch")

    if not exe:
        manifest = RunManifest(
            command="sbml protein fold --method colabfold",
            started_at=utc_now_iso(),
            duration_seconds=round(time.time() - started, 3),
            inputs={"fasta": str(input_fasta)},
            notes=[
                "colabfold_batch not found. Install: pip install colabfold[alphafold-minus-jax]",
                "Or run scripts/run_colabfold.sh on a cloud GPU machine.",
            ],
        )
        manifest.save(out / "run_manifest.json")
        return manifest

    cmd = [exe, str(input_fasta), str(out)]
    if use_msa_server:
        cmd.append("--msa-mode")
        cmd.append("MMseqs2 (UniRef only)")

    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    pdb_files = sorted(out.glob("*.pdb"))
    best_pdb = str(pdb_files[0]) if pdb_files else ""

    manifest = RunManifest(
        command="sbml protein fold --method colabfold",
        started_at=utc_now_iso(),
        finished_at=utc_now_iso(),
        duration_seconds=round(time.time() - started, 3),
        inputs={"fasta": str(input_fasta)},
        outputs={"pdb": best_pdb, "stdout": str(out / "colabfold_stdout.log")},
        tool_versions={"colabfold": exe},
        notes=[] if proc.returncode == 0 else [proc.stderr[:500]],
    )
    (out / "colabfold_stdout.log").write_text(proc.stdout + proc.stderr, encoding="utf-8")
    manifest.save(out / "run_manifest.json")
    return manifest
