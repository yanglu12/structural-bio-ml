"""ESMFold protein structure prediction via Hugging Face transformers."""

from __future__ import annotations

import time
from pathlib import Path

from structural_bio.io import RunManifest, ensure_out_dir, read_first_sequence, utc_now_iso


def fold_esmfold(
    input_fasta: str | Path,
    out_dir: str | Path,
    model_name: str = "facebook/esmfold_v1",
    cpu_only: bool = False,
) -> RunManifest:
    started = time.time()
    out = ensure_out_dir(out_dir)
    record = read_first_sequence(input_fasta)
    sequence = record.sequence

    try:
        import torch
        from transformers import AutoTokenizer, EsmForProteinFolding
    except ImportError as exc:
        manifest = RunManifest(
            command="sbml protein fold --method esmfold",
            started_at=utc_now_iso(),
            duration_seconds=round(time.time() - started, 3),
            inputs={"fasta": str(input_fasta)},
            notes=[f"Missing dependency: {exc}. Install with: pip install torch transformers"],
        )
        manifest.save(out / "run_manifest.json")
        raise

    device = "cpu" if cpu_only or not torch.cuda.is_available() else "cuda"
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    model = EsmForProteinFolding.from_pretrained(model_name, low_cpu_mem_usage=True)
    model = model.eval()
    if device == "cuda":
        model = model.cuda()

    tokenized = tokenizer([sequence], return_tensors="pt", add_special_tokens=False)
    if device == "cuda":
        tokenized = {k: v.cuda() for k, v in tokenized.items()}

    with torch.no_grad():
        output = model(**tokenized)

    pdb_text = model.output_to_pdb(output)[0]
    pdb_path = out / "model.pdb"
    pdb_path.write_text(pdb_text, encoding="utf-8")

    plddt_path = out / "plddt.npy"
    try:
        import numpy as np

        plddt = output.plddt.cpu().numpy().squeeze()
        np.save(plddt_path, plddt)
        mean_plddt = float(plddt.mean())
    except Exception:
        mean_plddt = None
        plddt_path = None

    manifest = RunManifest(
        command="sbml protein fold --method esmfold",
        started_at=utc_now_iso(),
        finished_at=utc_now_iso(),
        duration_seconds=round(time.time() - started, 3),
        inputs={"fasta": str(input_fasta), "sequence_id": record.id},
        outputs={"pdb": str(pdb_path), "plddt": str(plddt_path) if plddt_path else ""},
        metrics={"mean_plddt": mean_plddt, "sequence_length": len(sequence)},
        tool_versions={
            "esmfold": model_name,
            "device": device,
            "torch": torch.__version__,
        },
    )
    manifest.save(out / "run_manifest.json")
    return manifest


def compute_ca_rmsd(predicted_pdb: str | Path, reference_pdb: str | Path) -> float | None:
    """Compute C-alpha RMSD after sequence alignment."""
    try:
        import numpy as np
        from Bio.PDB import PDBParser, Superimposer
        from Bio.SeqUtils import seq1
    except ImportError:
        return None

    parser = PDBParser(QUIET=True)
    pred_struct = parser.get_structure("pred", str(predicted_pdb))
    ref_struct = parser.get_structure("ref", str(reference_pdb))

    pred_atoms = []
    ref_atoms = []
    for pred_res, ref_res in zip(pred_struct.get_residues(), ref_struct.get_residues()):
        if pred_res.id[0] != " " or ref_res.id[0] != " ":
            continue
        try:
            if seq1(pred_res.get_resname()) != seq1(ref_res.get_resname()):
                continue
            pred_atoms.append(pred_res["CA"])
            ref_atoms.append(ref_res["CA"])
        except KeyError:
            continue

    if len(pred_atoms) < 3:
        return None

    sup = Superimposer()
    sup.set_atoms(ref_atoms, pred_atoms)
    return round(float(sup.rms), 3)
