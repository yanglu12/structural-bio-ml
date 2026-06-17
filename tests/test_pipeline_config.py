"""Tests for pipeline configuration."""

import json
from pathlib import Path

import pytest

from structural_bio.pipelines.config import JobConfig, load_job_config


def test_job_config_defaults():
    cfg = JobConfig()
    assert cfg.run_rna is True
    assert cfg.protein_method == "esmfold"


def test_load_job_config_json(tmp_path):
    config = {
        "job_name": "test-job",
        "run_dock": False,
        "rna_out": "out/rna",
    }
    path = tmp_path / "job.json"
    path.write_text(json.dumps(config), encoding="utf-8")
    cfg = load_job_config(path, base_dir=tmp_path)
    assert cfg.job_name == "test-job"
    assert cfg.run_dock is False
    assert Path(cfg.rna_out).name == "rna"


def test_load_example_yaml():
    repo = Path(__file__).resolve().parents[1]
    yaml_path = repo / "config" / "benchmark.example.yaml"
    if not yaml_path.exists():
        pytest.skip("Example config not found")
    try:
        cfg = load_job_config(yaml_path, base_dir=repo)
    except ImportError:
        pytest.skip("PyYAML not installed")
    assert cfg.job_name == "structural-bio-benchmark"
    assert Path(cfg.rna_fasta).exists()
