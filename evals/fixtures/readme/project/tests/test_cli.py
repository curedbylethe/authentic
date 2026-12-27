"""Tests for the logslice CLI."""

from __future__ import annotations

import json
from pathlib import Path

from logslice.cli import filter_records, main


def test_filter_records_by_level_and_timestamp() -> None:
    records = [
        {"ts": "2026-12-01T10:00:00Z", "level": "debug", "msg": "skip level"},
        {"ts": "2026-12-01T10:05:00Z", "level": "warn", "msg": "skip time"},
        {"ts": "2026-12-01T10:15:00Z", "level": "error", "msg": "keep"},
    ]
    result = filter_records(records, since="2026-12-01T10:10:00Z", level="warn")
    assert result == [{"ts": "2026-12-01T10:15:00Z", "level": "error", "msg": "keep"}]


def test_main_json_output(tmp_path: Path, capsys) -> None:
    log_file = tmp_path / "app.jsonl"
    log_file.write_text(
        json.dumps({"ts": "2026-12-01T12:00:00Z", "level": "info", "msg": "started"}) + "\n"
        + json.dumps({"ts": "2026-12-01T12:01:00Z", "level": "error", "msg": "boom"}) + "\n",
        encoding="utf-8",
    )
    code = main([str(log_file), "--level", "error", "--json"])
    assert code == 0
    assert json.loads(capsys.readouterr().out) == {
        "level": "error",
        "msg": "boom",
        "ts": "2026-12-01T12:01:00Z",
    }
