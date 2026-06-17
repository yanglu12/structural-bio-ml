"""Base-pair metrics for RNA secondary structure comparison."""

from __future__ import annotations

from dataclasses import dataclass


def dotbracket_to_pairs(structure: str, sequence_length: int | None = None) -> set[tuple[int, int]]:
    """Convert dot-bracket notation to canonical base-pair index pairs (i, j) with i < j."""
    stack: list[int] = []
    pairs: set[tuple[int, int]] = set()
    length = sequence_length or len(structure)
    if len(structure) != length:
        raise ValueError(
            f"Structure length {len(structure)} does not match sequence length {length}"
        )
    bracket_map = {"(": ")", "[": "]", "{": "}", "<": ">"}
    open_brackets = set(bracket_map.keys())
    close_to_open = {v: k for k, v in bracket_map.items()}

    for idx, char in enumerate(structure):
        if char == ".":
            continue
        if char in open_brackets:
            stack.append(idx)
        elif char in close_to_open:
            if not stack:
                raise ValueError(f"Unbalanced structure at position {idx}")
            i = stack.pop()
            j = idx
            pairs.add((min(i, j), max(i, j)))
        else:
            raise ValueError(f"Invalid character '{char}' in dot-bracket")

    if stack:
        raise ValueError("Unbalanced structure: unclosed brackets remain")
    return pairs


@dataclass
class PairMetrics:
    true_positives: int
    false_positives: int
    false_negatives: int
    precision: float
    recall: float
    f1: float
    mcc: float

    def to_dict(self) -> dict[str, float | int]:
        return {
            "true_positives": self.true_positives,
            "false_positives": self.false_positives,
            "false_negatives": self.false_negatives,
            "precision": self.precision,
            "recall": self.recall,
            "f1": self.f1,
            "mcc": self.mcc,
        }


def compare_structures(
    predicted: str, reference: str, sequence_length: int | None = None
) -> PairMetrics:
    length = sequence_length or len(reference)
    pred_pairs = dotbracket_to_pairs(predicted, length)
    ref_pairs = dotbracket_to_pairs(reference, length)

    tp = len(pred_pairs & ref_pairs)
    fp = len(pred_pairs - ref_pairs)
    fn = len(ref_pairs - pred_pairs)

    precision = tp / (tp + fp) if (tp + fp) else 0.0
    recall = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = 2 * precision * recall / (precision + recall) if (precision + recall) else 0.0

    n_pairs = length * (length - 1) // 2
    tn_count = n_pairs - tp - fp - fn
    denom = ((tp + fp) * (tp + fn) * (tn_count + fp) * (tn_count + fn)) ** 0.5
    mcc = (tp * tn_count - fp * fn) / denom if denom else 0.0

    return PairMetrics(
        true_positives=tp,
        false_positives=fp,
        false_negatives=fn,
        precision=round(precision, 4),
        recall=round(recall, 4),
        f1=round(f1, 4),
        mcc=round(mcc, 4),
    )


def pairwise_agreement(struct_a: str, struct_b: str, sequence_length: int | None = None) -> float:
    """Fraction of reference base pairs recovered in prediction (same as recall vs B)."""
    length = sequence_length or len(struct_a)
    pairs_a = dotbracket_to_pairs(struct_a, length)
    pairs_b = dotbracket_to_pairs(struct_b, length)
    if not pairs_b:
        return 1.0 if not pairs_a else 0.0
    return len(pairs_a & pairs_b) / len(pairs_b)
