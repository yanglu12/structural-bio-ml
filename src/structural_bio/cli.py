"""Unified CLI for structural-bio-ml."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="sbml",
        description="Structural Bio ML — RNA folding, protein folding, and docking",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    rna = sub.add_parser("rna", help="RNA secondary structure prediction")
    rna_sub = rna.add_subparsers(dest="rna_command", required=True)
    rna_fold = rna_sub.add_parser("fold", help="Run multi-method RNA folding comparison")
    rna_fold.add_argument("--input", "-i", required=True, help="Input FASTA file")
    rna_fold.add_argument("--out", "-o", required=True, help="Output directory")
    rna_fold.add_argument("--reference", "-r", help="Reference dot-bracket (.db or .json)")
    rna_fold.add_argument(
        "--methods",
        nargs="+",
        default=["vienna", "eternafold", "mxfold2"],
        help="Methods to run (vienna, eternafold, mxfold2)",
    )

    protein = sub.add_parser("protein", help="Protein structure prediction")
    protein_sub = protein.add_subparsers(dest="protein_command", required=True)
    protein_fold = protein_sub.add_parser("fold", help="Predict protein 3D structure")
    protein_fold.add_argument("--input", "-i", required=True, help="Input FASTA file")
    protein_fold.add_argument("--out", "-o", required=True, help="Output directory")
    protein_fold.add_argument(
        "--method",
        choices=["esmfold", "colabfold"],
        default="esmfold",
        help="Folding method",
    )
    protein_fold.add_argument("--cpu-only", action="store_true", help="Force CPU for ESMFold")
    protein_fold.add_argument(
        "--reference-pdb",
        help="Reference PDB for RMSD metric (optional)",
    )

    dock = sub.add_parser("dock", help="Molecular docking")
    dock_sub = dock.add_subparsers(dest="dock_command", required=True)
    dock_vina = dock_sub.add_parser("vina", help="AutoDock Vina docking")
    dock_vina.add_argument("--receptor", required=True, help="Receptor PDB file")
    dock_vina.add_argument("--ligand", required=True, help="Ligand SDF/MOL2 file")
    dock_vina.add_argument("--out", "-o", required=True, help="Output directory")
    dock_vina.add_argument("--center", nargs=3, type=float, metavar=("X", "Y", "Z"))
    dock_vina.add_argument("--size", nargs=3, type=float, default=[20, 20, 20], metavar=("X", "Y", "Z"))
    dock_vina.add_argument("--exhaustiveness", type=int, default=8)

    report = sub.add_parser("report", help="Aggregate benchmark metrics from prior runs")
    report.add_argument("--rna", help="RNA results directory")
    report.add_argument("--protein", help="Protein results directory")
    report.add_argument("--dock", help="Docking results directory")
    report.add_argument("--out", "-o", required=True, help="Output JSON path")

    pipeline = sub.add_parser("pipeline", help="End-to-end batch pipeline")
    pipeline_sub = pipeline.add_subparsers(dest="pipeline_command", required=True)
    pipeline_run = pipeline_sub.add_parser("run", help="Run full pipeline from config")
    pipeline_run.add_argument(
        "--config",
        "-c",
        default="config/benchmark.example.yaml",
        help="YAML/JSON job config",
    )
    pipeline_run.add_argument(
        "--base-dir",
        default=None,
        help="Repo root for relative paths (default: cwd)",
    )

    return parser


def cmd_rna_fold(args: argparse.Namespace) -> int:
    from structural_bio.rna.compare import compare_and_save

    manifest = compare_and_save(
        input_fasta=args.input,
        out_dir=args.out,
        reference_path=args.reference,
        methods=args.methods,
    )
    print(f"RNA folding complete in {manifest.duration_seconds}s")
    print(f"Results: {args.out}")
    return 0


def cmd_protein_fold(args: argparse.Namespace) -> int:
    if args.method == "esmfold":
        from structural_bio.protein.esmfold import compute_ca_rmsd, fold_esmfold

        manifest = fold_esmfold(
            input_fasta=args.input,
            out_dir=args.out,
            cpu_only=args.cpu_only,
        )
        if args.reference_pdb and Path(args.out, "model.pdb").exists():
            rmsd = compute_ca_rmsd(Path(args.out) / "model.pdb", args.reference_pdb)
            if rmsd is not None:
                manifest.metrics["ca_rmsd"] = rmsd
                manifest.save(Path(args.out) / "run_manifest.json")
                print(f"C-alpha RMSD vs reference: {rmsd} Å")
    else:
        from structural_bio.protein.colabfold import run_colabfold

        manifest = run_colabfold(input_fasta=args.input, out_dir=args.out)

    print(f"Protein folding complete in {manifest.duration_seconds}s")
    print(f"Results: {args.out}")
    if manifest.notes:
        for note in manifest.notes:
            print(f"Note: {note}")
    return 0


def cmd_dock_vina(args: argparse.Namespace) -> int:
    from structural_bio.protein.vina import dock_vina

    center = tuple(args.center) if args.center else None
    size = tuple(args.size)
    manifest = dock_vina(
        receptor_pdb=args.receptor,
        ligand_path=args.ligand,
        out_dir=args.out,
        center=center,
        size=size,
        exhaustiveness=args.exhaustiveness,
    )
    print(f"Docking complete in {manifest.duration_seconds}s")
    if manifest.metrics.get("affinity_kcal_mol") is not None:
        print(f"Best affinity: {manifest.metrics['affinity_kcal_mol']} kcal/mol")
    if manifest.notes:
        for note in manifest.notes:
            print(f"Note: {note}")
    return 0


def cmd_report(args: argparse.Namespace) -> int:
    import json
    from pathlib import Path

    report: dict = {"sections": {}}
    if args.rna:
        manifest_path = Path(args.rna) / "run_manifest.json"
        comparison_path = Path(args.rna) / "comparison.json"
        if comparison_path.exists():
            report["sections"]["rna"] = json.loads(comparison_path.read_text(encoding="utf-8"))
        elif manifest_path.exists():
            report["sections"]["rna"] = json.loads(manifest_path.read_text(encoding="utf-8"))

    for key, path in [("protein", args.protein), ("dock", args.dock)]:
        if path:
            manifest_path = Path(path) / "run_manifest.json"
            if manifest_path.exists():
                report["sections"][key] = json.loads(manifest_path.read_text(encoding="utf-8"))

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"Benchmark report written to {out}")
    return 0


def cmd_pipeline_run(args: argparse.Namespace) -> int:
    from structural_bio.pipelines.orchestrator import run_full_pipeline

    base = Path(args.base_dir) if args.base_dir else Path.cwd()
    config = Path(args.config)
    if not config.is_absolute():
        config = base / config

    try:
        summary = run_full_pipeline(config, base_dir=base)
    except RuntimeError as exc:
        print(str(exc), file=sys.stderr)
        return 1

    print(f"Pipeline '{summary['job_name']}' finished in {summary['duration_seconds']}s")
    for stage in summary["stages"]:
        print(f"  {stage}: ok")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "rna" and args.rna_command == "fold":
        return cmd_rna_fold(args)
    if args.command == "protein" and args.protein_command == "fold":
        return cmd_protein_fold(args)
    if args.command == "dock" and args.dock_command == "vina":
        return cmd_dock_vina(args)
    if args.command == "report":
        return cmd_report(args)
    if args.command == "pipeline" and args.pipeline_command == "run":
        return cmd_pipeline_run(args)

    parser.print_help()
    return 1


if __name__ == "__main__":
    sys.exit(main())
