from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from main import run_import_workflow


def test_run_import_workflow_reports_metrics(tmp_path: Path) -> None:
    output_path = tmp_path / "output.txt"
    records = [
        {"url": "https://a.com", "title": "A"},
        {"url": "https://b.com", "title": "B"},
        {"url": "https://a.com", "title": "A"},
    ]

    summary = run_import_workflow(records, batch_size=2, output_path=output_path)

    assert summary["records_seen"] == 3
    assert summary["records_inserted"] == 2
    assert summary["duplicates_skipped"] == 1
    assert output_path.exists()
    assert "https://a.com" in output_path.read_text(encoding="utf-8")
