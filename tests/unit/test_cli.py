"""Tests for the command-line interface."""

from __future__ import annotations

import json

from browser_history_tracker.cli import main


def test_cli_help_returns_success(capsys) -> None:
    exit_code = main([])

    captured = capsys.readouterr()
    assert exit_code == 0
    assert "Local-first browser history tracking utility" in captured.out


def test_cli_status_accepts_config_after_subcommand(tmp_path, capsys) -> None:
    config_path = tmp_path / "config.json"
    config_path.write_text(json.dumps({"batch_size": 123}), encoding="utf-8")

    exit_code = main(["status", "--config", str(config_path)])

    captured = capsys.readouterr()
    assert exit_code == 0
    assert "Batch size: 123" in captured.out

