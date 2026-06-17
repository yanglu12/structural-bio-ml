"""Multi-method RNA folding comparison."""

from __future__ import annotations

import json
import time
from pathlib import Path

from structural_bio.io import RunManifest, ensure_out_dir, read_first_sequence, read_reference_db, utc_now_iso
from structural_bio.rna.metrics import compare_structures, pairwise_agreement
from structural_bio.rna.runners import (
    FoldResult,
    fold_eternafold,
    fold_mxfold2,
    fold_vienna,
    get_tool_versions,
)
from structural_bio.viz.rna_plot import plot_structure_comparison


def _try_arnie_mfe(sequence: str, package: str) -> FoldResult | None:
    try:
        from arnie.mfe import mfe  # type: ignore

        struct, energy = mfe(sequence, package=package, T=37.0)
        return FoldResult(
            method=f"arnie_{package}",
            sequence=sequence,
            structure=struct,
            energy=float(energy) if energy is not None else None,
        )
    except Exception:
        return None


def run_all_methods(sequence: str, methods: list[str] | None = None) -> list[FoldResult]:
    all_runners = {
        "vienna": fold_vienna,
        "eternafold": fold_eternafold,
        "mxfold2": fold_mxfold2,
    }
    selected = methods or list(all_runners.keys())
    results: list[FoldResult] = []

    for name in selected:
        if name in all_runners:
            results.append(all_runners[name](sequence))
        elif name.startswith("arnie_"):
            pkg = name.replace("arnie_", "")
            arnie_result = _try_arnie_mfe(sequence, pkg)
            if arnie_result:
                results.append(arnie_result)

    return results


def compare_and_save(
    input_fasta: str | Path,
    out_dir: str | Path,
    reference_path: str | Path | None = None,
    methods: list[str] | None = None,
) -> RunManifest:
    started = time.time()
    out = ensure_out_dir(out_dir)
    record = read_first_sequence(input_fasta)
    sequence = record.sequence

    results = run_all_methods(sequence, methods=methods)
    comparison: dict[str, dict] = {}

    for result in results:
        entry = {
            "structure": result.structure,
            "energy": result.energy,
            "available": result.available,
            "error": result.error,
        }
        comparison[result.method] = entry
        struct_path = out / f"{result.method}.db"
        struct_path.write_text(result.structure + "\n", encoding="utf-8")
        entry["path"] = str(struct_path)

    metrics: dict[str, dict] = {}
    reference: dict[str, str] = {}
    if reference_path:
        reference = read_reference_db(reference_path)
        ref_struct = reference.get(record.id) or reference.get("default") or next(iter(reference.values()))
        (out / "reference.db").write_text(ref_struct + "\n", encoding="utf-8")
        for result in results:
            if result.available and result.structure:
                metrics[result.method] = compare_structures(
                    result.structure, ref_struct, len(sequence)
                ).to_dict()

    agreement: dict[str, float] = {}
    available = [r for r in results if r.available and r.structure]
    if len(available) >= 2:
        baseline = available[0].structure
        for result in available[1:]:
            agreement[f"{available[0].method}_vs_{result.method}"] = round(
                pairwise_agreement(baseline, result.structure, len(sequence)), 4
            )

    summary = {
        "sequence_id": record.id,
        "sequence_length": len(sequence),
        "methods": comparison,
        "metrics_vs_reference": metrics,
        "pairwise_agreement": agreement,
    }
    summary_path = out / "comparison.json"
    summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    plot_path = out / "structure_comparison.png"
    try:
        plot_structure_comparison(
            sequence,
            {r.method: r.structure for r in results if r.available},
            output_path=plot_path,
            reference=reference.get("default") if reference else None,
        )
    except Exception as exc:
        plot_path = None
        summary["plot_error"] = str(exc)

    manifest = RunManifest(
        command="sbml rna fold",
        started_at=utc_now_iso(),
        finished_at=utc_now_iso(),
        duration_seconds=round(time.time() - started, 3),
        inputs={"fasta": str(input_fasta), "reference": str(reference_path or "")},
        outputs={
            "comparison_json": str(summary_path),
            "plot": str(plot_path) if plot_path else "",
        },
        metrics=metrics,
        tool_versions=get_tool_versions(),
    )
    manifest.save(out / "run_manifest.json")
    return manifest
