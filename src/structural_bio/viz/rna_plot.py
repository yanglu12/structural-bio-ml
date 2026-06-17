"""RNA secondary structure visualization with forgi."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt


def plot_structure_comparison(
    sequence: str,
    structures: dict[str, str],
    output_path: str | Path | None = None,
    reference: str | None = None,
) -> Path | None:
    if not structures:
        return None

    try:
        import forgi.graph.bulge_graph as fgb  # type: ignore
        import forgi.visual.mmatplotlib as fvm  # type: ignore
    except ImportError:
        return _plot_fallback(sequence, structures, output_path, reference)

    rows = list(structures.items())
    if reference:
        rows = [("reference", reference)] + rows

    n = len(rows)
    fig, axes = plt.subplots(n, 1, figsize=(12, 2.5 * n))
    if n == 1:
        axes = [axes]

    for ax, (name, struct) in zip(axes, rows):
        try:
            bg = fgb.BulgeGraph.from_dotbracket(struct, sequence)
            fvm.plot_rna(bg, ax=ax, lighten=0.7)
            ax.set_title(name)
        except Exception:
            ax.text(0.5, 0.5, struct, ha="center", va="center", fontsize=8, family="monospace")
            ax.set_title(f"{name} (text fallback)")
            ax.axis("off")

    plt.tight_layout()
    if output_path:
        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(path, dpi=150, bbox_inches="tight")
        plt.close(fig)
        return path
    plt.show()
    return None


def _plot_fallback(
    sequence: str,
    structures: dict[str, str],
    output_path: str | Path | None,
    reference: str | None,
) -> Path | None:
    rows = list(structures.items())
    if reference:
        rows = [("reference", reference)] + rows

    fig, axes = plt.subplots(len(rows), 1, figsize=(12, 1.5 * len(rows)))
    if len(rows) == 1:
        axes = [axes]

    for ax, (name, struct) in zip(axes, rows):
        ax.text(0.01, 0.5, f"{name}: {struct}", fontsize=9, family="monospace", va="center")
        ax.text(0.01, 0.1, f"seq:  {sequence}", fontsize=8, family="monospace", va="center", color="gray")
        ax.axis("off")

    plt.tight_layout()
    if output_path:
        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(path, dpi=150, bbox_inches="tight")
        plt.close(fig)
        return path
    plt.show()
    return None
