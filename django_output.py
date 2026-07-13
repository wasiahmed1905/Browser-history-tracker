"""Simple Django-style view helper to display batching output."""

from __future__ import annotations

from pathlib import Path
from typing import Any


def render_output_page(output_path: str | Path) -> str:
    """Return an HTML page showing the exported content."""
    path = Path(output_path)
    rows = []
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                rows.append(line)

    body = "".join(f"<li>{row}</li>" for row in rows)
    if not body:
        body = "<li>No records exported yet.</li>"

    return f"""
<!doctype html>
<html>
  <head><meta charset='utf-8'><title>History Output</title></head>
  <body>
    <h1>Exported History</h1>
    <ul>{body}</ul>
  </body>
</html>
"""
