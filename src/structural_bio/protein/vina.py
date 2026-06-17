"""AutoDock Vina docking with Meeko receptor/ligand preparation."""

from __future__ import annotations

import json
import shutil
import subprocess
import time
from pathlib import Path

from structural_bio.io import RunManifest, ensure_out_dir, utc_now_iso


def _prepare_receptor_pdbqt(receptor_pdb: Path, out_pdbqt: Path) -> str | None:
    try:
        from meeko import MoleculePreparation, PDBQTWriterLegacy
        from rdkit import Chem
    except ImportError as exc:
        return f"Meeko/RDKit not installed: {exc}"

    # Meeko polymer prep for protein receptor
    try:
        from meeko import Polymer

        polymer = Polymer.from_pdb_string(receptor_pdb.read_text(encoding="utf-8"))
        prep = polymer.prepare()
        pdbqt_string = prep.write_pdbqt_string()
        out_pdbqt.write_text(pdbqt_string, encoding="utf-8")
        return None
    except Exception:
        pass

    # Fallback: use obabel if available
    obabel = shutil.which("obabel")
    if obabel:
        proc = subprocess.run(
            [obabel, str(receptor_pdb), "-O", str(out_pdbqt), "-xr"],
            capture_output=True,
            text=True,
            check=False,
        )
        if proc.returncode == 0:
            return None
        return proc.stderr

    return "Could not prepare receptor; install meeko or openbabel"


def _prepare_ligand_pdbqt(ligand_path: Path, out_pdbqt: Path) -> str | None:
    try:
        from meeko import MoleculePreparation, PDBQTWriterLegacy
        from rdkit import Chem
    except ImportError as exc:
        return f"Meeko/RDKit not installed: {exc}"

    suffix = ligand_path.suffix.lower()
    if suffix == ".sdf":
        mol = Chem.MolFromMolFile(str(ligand_path), removeHs=False)
    elif suffix == ".mol2":
        mol = Chem.MolFromMol2File(str(ligand_path), removeHs=False)
    else:
        return f"Unsupported ligand format: {suffix}"

    if mol is None:
        return f"Could not read ligand from {ligand_path}"

    preparator = MoleculePreparation()
    setups = preparator.prepare(mol)
    if not setups:
        return "Meeko could not prepare ligand"
    pdbqt_string = PDBQTWriterLegacy.write_string(setups[0])
    out_pdbqt.write_text(pdbqt_string, encoding="utf-8")
    return None


def dock_vina(
    receptor_pdb: str | Path,
    ligand_path: str | Path,
    out_dir: str | Path,
    center: tuple[float, float, float] | None = None,
    size: tuple[float, float, float] = (20.0, 20.0, 20.0),
    exhaustiveness: int = 8,
) -> RunManifest:
    started = time.time()
    out = ensure_out_dir(out_dir)
    receptor_pdb = Path(receptor_pdb)
    ligand_path = Path(ligand_path)

    receptor_pdbqt = out / "receptor.pdbqt"
    ligand_pdbqt = out / "ligand.pdbqt"
    output_pdbqt = out / "docked.pdbqt"
    log_path = out / "vina.log"

    err = _prepare_receptor_pdbqt(receptor_pdb, receptor_pdbqt)
    if err:
        manifest = RunManifest(
            command="sbml dock vina",
            started_at=utc_now_iso(),
            duration_seconds=round(time.time() - started, 3),
            inputs={"receptor": str(receptor_pdb), "ligand": str(ligand_path)},
            notes=[err, "For demo without Meeko, pre-generate PDBQT files manually."],
        )
        manifest.save(out / "run_manifest.json")
        return manifest

    err = _prepare_ligand_pdbqt(ligand_path, ligand_pdbqt)
    if err:
        manifest = RunManifest(
            command="sbml dock vina",
            started_at=utc_now_iso(),
            duration_seconds=round(time.time() - started, 3),
            inputs={"receptor": str(receptor_pdb), "ligand": str(ligand_path)},
            notes=[err],
        )
        manifest.save(out / "run_manifest.json")
        return manifest

    if center is None:
        center = _estimate_binding_center(receptor_pdb)

    vina_exe = shutil.which("vina") or shutil.which("vina.exe")
    if not vina_exe:
        manifest = RunManifest(
            command="sbml dock vina",
            started_at=utc_now_iso(),
            duration_seconds=round(time.time() - started, 3),
            inputs={"receptor": str(receptor_pdb), "ligand": str(ligand_path)},
            notes=["AutoDock Vina not found. Install: conda install -c conda-forge vina"],
        )
        manifest.save(out / "run_manifest.json")
        return manifest

    cx, cy, cz = center
    sx, sy, sz = size
    cmd = [
        vina_exe,
        "--receptor", str(receptor_pdbqt),
        "--ligand", str(ligand_pdbqt),
        "--center_x", str(cx),
        "--center_y", str(cy),
        "--center_z", str(cz),
        "--size_x", str(sx),
        "--size_y", str(sy),
        "--size_z", str(sz),
        "--out", str(output_pdbqt),
        "--exhaustiveness", str(exhaustiveness),
    ]

    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    log_path.write_text(proc.stdout + "\n" + proc.stderr, encoding="utf-8")

    affinity = _parse_vina_affinity(proc.stdout)
    manifest = RunManifest(
        command="sbml dock vina",
        started_at=utc_now_iso(),
        finished_at=utc_now_iso(),
        duration_seconds=round(time.time() - started, 3),
        inputs={"receptor": str(receptor_pdb), "ligand": str(ligand_path)},
        outputs={
            "docked_pdbqt": str(output_pdbqt) if output_pdbqt.exists() else "",
            "log": str(log_path),
        },
        metrics={"affinity_kcal_mol": affinity, "center": list(center), "size": list(size)},
        tool_versions={"vina": vina_exe},
        notes=[] if proc.returncode == 0 else [proc.stderr[:500]],
    )
    manifest.save(out / "run_manifest.json")
    return manifest


def _estimate_binding_center(pdb_path: Path) -> tuple[float, float, float]:
    try:
        from Bio.PDB import PDBParser
        import numpy as np

        parser = PDBParser(QUIET=True)
        struct = parser.get_structure("rec", str(pdb_path))
        coords = []
        for atom in struct.get_atoms():
            if atom.element != "H":
                coords.append(atom.coord)
        arr = np.array(coords)
        center = arr.mean(axis=0)
        return (float(center[0]), float(center[1]), float(center[2]))
    except Exception:
        return (0.0, 0.0, 0.0)


def _parse_vina_affinity(stdout: str) -> float | None:
    for line in stdout.splitlines():
        if "kcal/mol" in line.lower() or "affinity" in line.lower():
            parts = line.split()
            for part in parts:
                try:
                    return float(part.replace("(1)", ""))
                except ValueError:
                    continue
    return None
