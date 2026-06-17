"""I/O utilities for FASTA, dot-bracket, and PDB files."""

from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


@dataclass
class FastaRecord:
    header: str
    sequence: str

    @property
    def id(self) -> str:
        return self.header.split()[0] if self.header else "seq"


def read_fasta(path: str | Path) -> list[FastaRecord]:
    path = Path(path)
    text = path.read_text(encoding="utf-8")
    records: list[FastaRecord] = []
    header = ""
    seq_parts: list[str] = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        if line.startswith(">"):
            if header or seq_parts:
                records.append(
                    FastaRecord(header=header, sequence="".join(seq_parts).upper())
                )
            header = line[1:].strip()
            seq_parts = []
        else:
            seq_parts.append(re.sub(r"\s+", "", line))
    if header or seq_parts:
        records.append(FastaRecord(header=header, sequence="".join(seq_parts).upper()))
    if not records:
        raise ValueError(f"No FASTA records found in {path}")
    return records


def read_first_sequence(path: str | Path) -> FastaRecord:
    return read_fasta(path)[0]


def write_fasta(path: str | Path, record: FastaRecord) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f">{record.header}\n{record.sequence}\n", encoding="utf-8")
    return path


def read_reference_db(path: str | Path) -> dict[str, str]:
    """Read reference dot-bracket from .db or .json file."""
    path = Path(path)
    if path.suffix == ".json":
        data = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(data, str):
            return {"default": data}
        return {k: v for k, v in data.items() if isinstance(v, str)}

    text = path.read_text(encoding="utf-8").strip()
    lines = [ln.strip() for ln in text.splitlines() if ln.strip() and not ln.startswith("#")]
    if not lines:
        raise ValueError(f"No content in reference file {path}")

    if lines[0].startswith(">"):
        result: dict[str, str] = {}
        i = 0
        while i < len(lines):
            if lines[i].startswith(">"):
                name = lines[i][1:].split()[0]
                if i + 1 < len(lines):
                    result[name] = lines[i + 1]
                    i += 2
                else:
                    i += 1
            else:
                i += 1
        if result:
            return result

    if len(lines) == 1:
        return {"default": lines[0]}
    if len(lines) >= 2 and set(lines[1]) <= set("().[]{}<>aA"):
        return {"default": lines[1]}
    result: dict[str, str] = {}
    i = 0
    while i < len(lines):
        if lines[i].startswith(">"):
            name = lines[i][1:].split()[0]
            if i + 1 < len(lines):
                result[name] = lines[i + 1]
                i += 2
            else:
                i += 1
        else:
            result["default"] = lines[i]
            i += 1
    return result


@dataclass
class RunManifest:
    command: str
    started_at: str
    finished_at: str = ""
    duration_seconds: float = 0.0
    inputs: dict[str, str] = field(default_factory=dict)
    outputs: dict[str, str] = field(default_factory=dict)
    metrics: dict[str, Any] = field(default_factory=dict)
    tool_versions: dict[str, str] = field(default_factory=dict)
    notes: list[str] = field(default_factory=list)

    def save(self, path: str | Path) -> Path:
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(asdict(self), indent=2), encoding="utf-8")
        return path


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def ensure_out_dir(path: str | Path) -> Path:
    out = Path(path)
    out.mkdir(parents=True, exist_ok=True)
    return out
