"""Protein structure visualization helpers."""

from __future__ import annotations

from pathlib import Path


def pdb_to_py3dmol_html(pdb_path: str | Path, width: int = 640, height: int = 480) -> str:
    """Return py3Dmol view HTML snippet for Jupyter."""
    pdb_text = Path(pdb_path).read_text(encoding="utf-8")
    escaped = pdb_text.replace("\\", "\\\\").replace("`", "\\`").replace("$", "\\$")
    return f"""
import py3Dmol
view = py3Dmol.view(width={width}, height={height})
view.addModel('''{escaped}''', 'pdb')
view.setStyle({{'cartoon': {{'color': 'spectrum'}}}})
view.zoomTo()
view.show()
"""


def write_structure_view_html(pdb_path: str | Path, output_path: str | Path) -> Path:
    html = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>Structure</title>
<script src="https://3Dmol.org/build/3Dmol-min.js"></script></head>
<body><div id="container" style="width:640px;height:480px;position:relative;"></div>
<script>
fetch('{Path(pdb_path).name}')
  .then(r => r.text())
  .then(data => {{
    const viewer = $3Dmol.createViewer(document.getElementById('container'), {{backgroundColor:'white'}});
    viewer.addModel(data, 'pdb');
    viewer.setStyle({{}}, {{cartoon: {{color: 'spectrum'}}}});
    viewer.zoomTo();
    viewer.render();
  }});
</script></body></html>"""
    out = Path(output_path)
    out.write_text(html, encoding="utf-8")
    return out
