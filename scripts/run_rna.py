#!/usr/bin/env python3
"""Run RNA secondary structure pipeline stage."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description="RNA folding pipeline stage")
    parser.add_argument("--input", "-i", required=True, help="Input FASTA")
    parser.add_argument("--out", "-o", required=True, help="Output directory")
    parser.add_argument("--reference", "-r", help="Reference dot-bracket")
    parser.add_argument(
        "--methods",
        nargs="+",
        default=["vienna", "eternafold", "mxfold2"],
    )
    args = parser.parse_args()

    from structural_bio.pipelines.rna import run_rna_pipeline

    result = run_rna_pipeline(
        fasta=args.input,
        out_dir=args.out,
        reference=args.reference,
        methods=args.methods,
    )
    print(f"RNA stage done in {result['duration_seconds']}s")
    print(f"Comparison: {result['comparison']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
