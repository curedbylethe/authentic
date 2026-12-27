# logslice

Filter structured JSONL logs by timestamp and severity.

## Installation

Requires Python 3.11 or later. From the `project/` directory:

```sh
python -m pip install -e .
```

## Usage

```sh
logslice PATH [--since TIMESTAMP] [--level {debug,info,warn,error}] [--json]
```

You can also run it as a module: `python -m logslice.cli PATH`.

| Argument | Description |
| --- | --- |
| `PATH` | JSONL log file to read (UTF-8). |
| `--since TIMESTAMP` | Include entries with `ts` greater than or equal to this ISO-8601 timestamp prefix. |
| `--level {debug,info,warn,error}` | Minimum severity. Default: `info`. |
| `--json` | Print matching records as JSON lines (keys sorted) instead of formatted text. |

### Example

Given `app.jsonl`:

```json
{"ts": "2026-12-01T12:00:00Z", "level": "info", "msg": "started"}
{"ts": "2026-12-01T12:01:00Z", "level": "error", "msg": "boom"}
```

Show errors only:

```sh
logslice app.jsonl --level error
```

```text
2026-12-01T12:01:00Z [ERROR] boom
```

Show entries since a given time, as JSON:

```sh
logslice app.jsonl --since 2026-12-01T12:01 --json
```

```json
{"level": "error", "msg": "boom", "ts": "2026-12-01T12:01:00Z"}
```

### Filtering behavior

- Each record is a JSON object using the `ts`, `level`, and `msg` fields. Blank lines are skipped.
- `--since` compares timestamps as strings, without parsing dates or converting time zones. Use the same format and time zone as your logs.
- Level matching ignores case. Records with a missing or unrecognized level are excluded.

## Running tests

The tests are in `tests/test_cli.py` and use pytest, which `pyproject.toml` does not list as a dependency. From `project/`, after installing the package:

```sh
python -m pip install pytest
pytest -q
```
