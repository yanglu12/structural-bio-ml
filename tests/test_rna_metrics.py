"""Unit tests for RNA metrics and I/O."""

from pathlib import Path

import pytest

from structural_bio.io import read_fasta, read_first_sequence, read_reference_db
from structural_bio.rna.metrics import compare_structures, dotbracket_to_pairs, pairwise_agreement


def test_dotbracket_to_pairs():
    struct = "((..))"
    pairs = dotbracket_to_pairs(struct, 6)
    assert pairs == {(0, 5), (1, 4)}


def test_compare_structures_perfect():
    struct = "(((...)))"
    metrics = compare_structures(struct, struct, 9)
    assert metrics.f1 == 1.0
    assert metrics.precision == 1.0
    assert metrics.recall == 1.0


def test_pairwise_agreement():
    a = "((..))"
    b = "((..))"
    assert pairwise_agreement(a, b, 6) == 1.0


def test_read_fasta_examples():
    fasta = Path(__file__).resolve().parents[1] / "examples" / "rna" / "guanine_riboswitch.fasta"
    if not fasta.exists():
        pytest.skip("Example FASTA not found")
    record = read_first_sequence(fasta)
    assert record.id == "guanine_riboswitch"
    assert len(record.sequence) == 67


def test_read_reference_db():
    ref = Path(__file__).resolve().parents[1] / "examples" / "rna" / "reference.db"
    if not ref.exists():
        pytest.skip("Reference not found")
    data = read_reference_db(ref)
    assert "guanine_riboswitch" in data
    assert len(data["guanine_riboswitch"]) == 67
