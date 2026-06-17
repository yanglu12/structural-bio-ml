"""RNA folding runners: ViennaRNA, EternaFold, MXfold2."""

from __future__ import annotations

import shutil
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path


@dataclass
class FoldResult:
    method: str
    sequence: str
    structure: str
    energy: float | None = None
    available: bool = True
    error: str | None = None


def fold_vienna(sequence: str) -> FoldResult:
    try:
        import RNA  # type: ignore
    except ImportError as exc:
        return FoldResult(
            method="vienna",
            sequence=sequence,
            structure="." * len(sequence),
            available=False,
            error=f"ViennaRNA not installed: {exc}",
        )

    structure, mfe = RNA.fold(sequence)
    return FoldResult(method="vienna", sequence=sequence, structure=structure, energy=float(mfe))


def _run_cli_folding(
    method: str,
    sequence: str,
    executable: str,
    args: list[str],
) -> FoldResult:
    exe = shutil.which(executable)
    if not exe:
        return FoldResult(
            method=method,
            sequence=sequence,
            structure="." * len(sequence),
            available=False,
            error=f"{executable} not found on PATH",
        )

    with tempfile.NamedTemporaryFile(mode="w", suffix=".fa", delete=False) as tmp:
        tmp.write(f">seq\n{sequence}\n")
        tmp_path = tmp.name

    try:
        proc = subprocess.run(
            [exe, *args, tmp_path],
            capture_output=True,
            text=True,
            check=False,
        )
        if proc.returncode != 0:
            return FoldResult(
                method=method,
                sequence=sequence,
                structure="." * len(sequence),
                available=False,
                error=proc.stderr.strip() or proc.stdout.strip(),
            )

        structure = ""
        energy: float | None = None
        for line in proc.stdout.splitlines():
            line = line.strip()
            if not line or line.startswith(">"):
                continue
            parts = line.split()
            if parts and set(parts[0]) <= set("().[]{}<>"):
                structure = parts[0]
                if len(parts) > 1:
                    try:
                        energy = float(parts[1].strip("()"))
                    except ValueError:
                        pass
                break
            if line.startswith("Structure:"):
                structure = line.split(":", 1)[1].strip().split()[0]
            elif line.startswith("Energy:"):
                try:
                    energy = float(line.split(":", 1)[1].strip().split()[0])
                except ValueError:
                    pass

        if not structure:
            return FoldResult(
                method=method,
                sequence=sequence,
                structure="." * len(sequence),
                available=False,
                error=f"Could not parse {method} output",
            )
        return FoldResult(
            method=method, sequence=sequence, structure=structure, energy=energy
        )
    finally:
        Path(tmp_path).unlink(missing_ok=True)


def fold_eternafold(sequence: str) -> FoldResult:
    return _run_cli_folding("eternafold", sequence, "eternafold", [])


def fold_mxfold2(sequence: str) -> FoldResult:
    return _run_cli_folding("mxfold2", sequence, "mxfold2", [])


def get_tool_versions() -> dict[str, str]:
    versions: dict[str, str] = {}
    try:
        import RNA  # type: ignore

        versions["viennarna"] = getattr(RNA, "__version__", "installed")
    except ImportError:
        versions["viennarna"] = "not installed"

    for exe, key in [("eternafold", "eternafold"), ("mxfold2", "mxfold2")]:
        path = shutil.which(exe)
        if path:
            try:
                proc = subprocess.run(
                    [path, "--version"],
                    capture_output=True,
                    text=True,
                    check=False,
                )
                versions[key] = (proc.stdout or proc.stderr).strip().split("\n")[0]
            except OSError:
                versions[key] = "found"
        else:
            versions[key] = "not installed"
    return versions
