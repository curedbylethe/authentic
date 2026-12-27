"""Command-line filter for JSON Lines application logs."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Sequence

LEVEL_ORDER = {"debug": 10, "info": 20, "warn": 30, "error": 40}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="logslice",
        description="Filter JSONL log files by ISO-8601 timestamp and minimum severity.",
    )
    parser.add_argument("path", type=Path, help="Path to a JSONL log file.")
    parser.add_argument(
        "--since",
        default=None,
        help="Include entries with ts >= this ISO-8601 timestamp prefix.",
    )
    parser.add_argument(
        "--level",
        choices=tuple(LEVEL_ORDER),
        default="info",
        help="Minimum severity level (default: info).",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        dest="as_json",
        help="Emit matching records as JSON lines instead of formatted text.",
    )
    return parser


def filter_records(
    records: Sequence[dict[str, object]],
    *,
    since: str | None = None,
    level: str = "info",
) -> list[dict[str, object]]:
    threshold = LEVEL_ORDER[level]
    matched: list[dict[str, object]] = []
    for record in records:
        rec_level = str(record.get("level", "")).lower()
        if LEVEL_ORDER.get(rec_level, 0) < threshold:
            continue
        ts = str(record.get("ts", ""))
        if since is not None and ts < since:
            continue
        matched.append(dict(record))
    return matched


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    records = [
        json.loads(line)
        for line in args.path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    matched = filter_records(records, since=args.since, level=args.level)
    for record in matched:
        if args.as_json:
            print(json.dumps(record, sort_keys=True))
        else:
            print(f"{record.get('ts', '')} [{str(record.get('level', '')).upper()}] {record.get('msg', '')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
