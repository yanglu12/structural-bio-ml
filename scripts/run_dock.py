#!/usr/bin/env python3
"""Run molecular docking pipeline stage."""

from __future__ import annotations

import argparse
import sys


def main() -> int:
    parser = argparse.ArgumentParser(description="Docking pipeline stage")
    parser.add_argument("--receptor", required=True, help="Receptor PDB")
    parser.add_argument("--ligand", required=True, help="Ligand SDF/MOL2")
    parser.add_argument("--out", "-o", required=True, help="Output directory")
    parser.add_argument("--center", nargs=3, type=float, metavar=("X", "Y", "Z"))
    parser.add_argument("--size", nargs=3, type=float, default=[18, 18, 18])
    parser.add_argument("--exhaustiveness", type=int, default=8)
    args = parser.parse_args()

    from structural_bio.pipelines.dock import run_dock_pipeline

    center = tuple(args.center) if args.center else None
    result = run_dock_pipeline(
        receptor_pdb=args.receptor,
        ligand=args.ligand,
        out_dir=args.out,
        center=center,
        size=tuple(args.size),
        exhaustiveness=args.exhaustiveness,
    )
    print(f"Docking stage done in {result['duration_seconds']}s")
    affinity = result["metrics"].get("affinity_kcal_mol")
    if affinity is not None:
        print(f"Affinity: {affinity} kcal/mol")
    if result.get("notes"):
        for note in result["notes"]:
            print(f"Note: {note}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
