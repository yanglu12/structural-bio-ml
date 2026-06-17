"""Full pipeline orchestrator for HPC/cloud batch jobs."""

from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any

from structural_bio.io import RunManifest, ensure_out_dir, utc_now_iso
from structural_bio.pipelines.benchmark import run_benchmark
from structural_bio.pipelines.config import JobConfig, load_job_config
from structural_bio.pipelines.dock import run_dock_pipeline
from structural_bio.pipelines.protein import run_protein_pipeline
from structural_bio.pipelines.rna import run_rna_pipeline


def run_full_pipeline(
    config: JobConfig | str | Path | None = None,
    base_dir: str | Path | None = None,
) -> dict[str, Any]:
    """
    Run configured pipeline stages sequentially.

    Suitable for single-node HPC jobs, cloud VM tasks, or local batch runs.
    Each stage writes its own run_manifest.json; a top-level manifest summarizes all stages.
    """
    started = time.time()
    if config is None:
        cfg = load_job_config(base_dir=base_dir)
    elif isinstance(config, (str, Path)):
        cfg = load_job_config(config_path=config, base_dir=base_dir)
    else:
        cfg = config.resolve_paths(base_dir)

    out_root = ensure_out_dir(cfg.output_root)
    stages: dict[str, Any] = {}
    errors: list[str] = []

    if cfg.run_rna:
        try:
            stages["rna"] = run_rna_pipeline(
                fasta=cfg.rna_fasta,
                out_dir=cfg.rna_out,
                reference=cfg.rna_reference,
                methods=cfg.rna_methods,
            )
        except Exception as exc:
            errors.append(f"rna: {exc}")

    if cfg.run_protein:
        try:
            stages["protein"] = run_protein_pipeline(
                fasta=cfg.protein_fasta,
                out_dir=cfg.protein_out,
                method=cfg.protein_method,
                reference_pdb=cfg.protein_reference_pdb,
                cpu_only=cfg.protein_cpu_only,
            )
        except Exception as exc:
            errors.append(f"protein: {exc}")

    if cfg.run_dock:
        receptor = cfg.dock_receptor
        if not receptor:
            folded = Path(cfg.protein_out) / "model.pdb"
            receptor = str(folded if folded.exists() else cfg.protein_reference_pdb)
        center = tuple(cfg.dock_center) if cfg.dock_center else None
        try:
            stages["dock"] = run_dock_pipeline(
                receptor_pdb=receptor,
                ligand=cfg.dock_ligand,
                out_dir=cfg.dock_out,
                center=center,
                size=tuple(cfg.dock_size),
                exhaustiveness=cfg.dock_exhaustiveness,
            )
        except Exception as exc:
            errors.append(f"dock: {exc}")

    if cfg.run_report:
        try:
            stages["report"] = run_benchmark(
                report_out=cfg.report_out,
                plot_out=cfg.plot_out,
                rna_dir=cfg.rna_out if cfg.run_rna else None,
                protein_dir=cfg.protein_out if cfg.run_protein else None,
                dock_dir=cfg.dock_out if cfg.run_dock else None,
            )
        except Exception as exc:
            errors.append(f"report: {exc}")

    summary = {
        "job_name": cfg.job_name,
        "stages": stages,
        "errors": errors,
        "duration_seconds": round(time.time() - started, 3),
        "config": cfg.to_dict(),
    }

    manifest = RunManifest(
        command="sbml pipeline run",
        started_at=utc_now_iso(),
        finished_at=utc_now_iso(),
        duration_seconds=summary["duration_seconds"],
        inputs={"config": cfg.job_name},
        outputs={
            "summary": str(out_root / "pipeline_summary.json"),
            "report": cfg.report_out if cfg.run_report else "",
        },
        notes=errors,
    )
    summary_path = out_root / "pipeline_summary.json"
    summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    manifest.save(out_root / "pipeline_manifest.json")

    if errors:
        raise RuntimeError(
            f"Pipeline completed with errors: {'; '.join(errors)}. "
            f"See {summary_path}"
        )
    return summary
