#!/usr/bin/env python3
"""Run full benchmark pipeline from YAML/JSON config."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(
        description="End-to-end structural bio ML pipeline (HPC/cloud/local batch)"
    )
    parser.add_argument(
        "--config",
        "-c",
        default="config/benchmark.example.yaml",
        help="Job config YAML/JSON",
    )
    parser.add_argument(
        "--base-dir",
        default=None,
        help="Repo root for resolving relative paths (default: cwd)",
    )
    args = parser.parse_args()

    repo_root = Path(args.base_dir or Path(__file__).resolve().parents[1])
    config_path = Path(args.config)
    if not config_path.is_absolute():
        config_path = repo_root / config_path

    from structural_bio.pipelines.orchestrator import run_full_pipeline

    try:
        summary = run_full_pipeline(config_path, base_dir=repo_root)
    except RuntimeError as exc:
        print(str(exc), file=sys.stderr)
        return 1

    print(f"Pipeline '{summary['job_name']}' finished in {summary['duration_seconds']}s")
    for stage, info in summary["stages"].items():
        print(f"  {stage}: ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
