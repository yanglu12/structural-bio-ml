"""Benchmark report generation (JSON + optional plot)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from structural_bio.io import RunManifest, utc_now_iso


def run_benchmark_report(
    report_out: str | Path,
    rna_dir: str | Path | None = None,
    protein_dir: str | Path | None = None,
    dock_dir: str | Path | None = None,
) -> dict[str, Any]:
    """Aggregate stage manifests into a single benchmark JSON."""
    report: dict[str, Any] = {"sections": {}, "generated_at": utc_now_iso()}

    if rna_dir:
        rna_path = Path(rna_dir)
        for name in ("comparison.json", "run_manifest.json"):
            candidate = rna_path / name
            if candidate.exists():
                report["sections"]["rna"] = json.loads(candidate.read_text(encoding="utf-8"))
                break

    for key, directory in [("protein", protein_dir), ("dock", dock_dir)]:
        if not directory:
            continue
        manifest_path = Path(directory) / "run_manifest.json"
        if manifest_path.exists():
            report["sections"][key] = json.loads(manifest_path.read_text(encoding="utf-8"))

    out = Path(report_out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return {"stage": "report", "report": out, "sections": list(report["sections"].keys())}


def write_benchmark_plot(report_path: str | Path, plot_path: str | Path) -> Path | None:
    """Write a PNG dashboard from an existing benchmark report."""
    try:
        import matplotlib.pyplot as plt
    except ImportError:
        return None

    report = json.loads(Path(report_path).read_text(encoding="utf-8"))
    fig, axes = plt.subplots(1, 3, figsize=(14, 4))

    rna_section = report.get("sections", {}).get("rna", {})
    rna_metrics = rna_section.get("metrics_vs_reference", {})
    if rna_metrics:
        methods = list(rna_metrics.keys())
        f1s = [rna_metrics[m]["f1"] for m in methods]
        axes[0].bar(methods, f1s, color="steelblue")
        axes[0].set_title("RNA base-pair F1")
        axes[0].set_ylim(0, 1)
        axes[0].tick_params(axis="x", rotation=30)
    else:
        axes[0].set_title("RNA (no data)")

    protein_section = report.get("sections", {}).get("protein", {})
    protein_metrics = protein_section.get("metrics", {})
    labels, values = [], []
    if protein_metrics.get("mean_plddt") is not None:
        labels.append("pLDDT")
        values.append(protein_metrics["mean_plddt"] / 100)
    if protein_metrics.get("ca_rmsd") is not None:
        labels.append("RMSD (norm)")
        values.append(min(protein_metrics["ca_rmsd"] / 10, 1.0))
    if labels:
        axes[1].bar(labels, values, color="seagreen")
        axes[1].set_title("Protein folding")
        axes[1].set_ylim(0, 1)
    else:
        axes[1].set_title("Protein (no data)")

    dock_section = report.get("sections", {}).get("dock", {})
    affinity = dock_section.get("metrics", {}).get("affinity_kcal_mol")
    if affinity is not None:
        axes[2].bar(["Vina"], [abs(affinity)], color="coral")
        axes[2].set_title(f"Docking ({affinity:.1f} kcal/mol)")
    else:
        axes[2].set_title("Docking (no data)")

    plt.tight_layout()
    out = Path(plot_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return out


def run_benchmark(
    report_out: str | Path,
    plot_out: str | Path | None = None,
    rna_dir: str | Path | None = None,
    protein_dir: str | Path | None = None,
    dock_dir: str | Path | None = None,
) -> dict[str, Any]:
    result = run_benchmark_report(
        report_out=report_out,
        rna_dir=rna_dir,
        protein_dir=protein_dir,
        dock_dir=dock_dir,
    )
    if plot_out:
        plot = write_benchmark_plot(report_out, plot_out)
        result["plot"] = plot
    return result
