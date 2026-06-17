#!/usr/bin/env python3
"""Run protein folding pipeline stage."""

from __future__ import annotations

import argparse
import sys


def main() -> int:
    parser = argparse.ArgumentParser(description="Protein folding pipeline stage")
    parser.add_argument("--input", "-i", required=True, help="Input FASTA")
    parser.add_argument("--out", "-o", required=True, help="Output directory")
    parser.add_argument("--method", choices=["esmfold", "colabfold"], default="esmfold")
    parser.add_argument("--reference-pdb", help="Reference PDB for RMSD")
    parser.add_argument("--cpu-only", action="store_true")
    args = parser.parse_args()

    from structural_bio.pipelines.protein import run_protein_pipeline

    result = run_protein_pipeline(
        fasta=args.input,
        out_dir=args.out,
        method=args.method,
        reference_pdb=args.reference_pdb,
        cpu_only=args.cpu_only,
    )
    print(f"Protein stage done in {result['duration_seconds']}s")
    print(f"PDB: {result['pdb']}")
    if result.get("notes"):
        for note in result["notes"]:
            print(f"Note: {note}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
