# logslice

Filter structured JSONL logs by timestamp and severity.

## Installation

Requires Python 3.11 or later. From the `project/` directory:

```sh
python -m pip install .
```

## Usage

```sh
logslice [-h] [--since SINCE] [--level {debug,info,warn,error}] [--json] path
```

After installation, you can also invoke it as `python -m logslice.cli`.

| Argument | Description |
| --- | --- |
| `path` | Path to a JSONL log file (required), read as UTF-8. |
| `--since SINCE` | Include entries with `ts` greater than or equal to this ISO-8601 timestamp prefix. |
| `--level {debug,info,warn,error}` | Minimum severity. Default: `info`. |
| `--json` | Print matching records as JSON lines, with keys sorted, instead of formatted text. |
| `-h`, `--help` | Show help and exit. |

### Example

Each line of the log file is a JSON object. `logslice` uses the `ts`, `level`, and `msg` fields. Given a file `app.jsonl`:

```json
{"ts": "2026-12-01T10:00:00Z", "level": "info", "msg": "started"}
{"ts": "2026-12-01T11:00:00Z", "level": "error", "msg": "boom"}
```

```sh
logslice app.jsonl --since 2026-12-01T10:30 --level warn
```

Output:

```text
2026-12-01T11:00:00Z [ERROR] boom
```

### Filtering behavior

- `--since` compares timestamps as strings and does not parse dates or convert time zones. Use the same timestamp format and time zone as your logs.
- A record's `level` is matched case-insensitively. Records with a missing or unrecognized level (such as `warning`) are always excluded. The `--level` value itself must be lowercase.
- With `--since`, records that have no `ts` are excluded.
- Blank lines are skipped. A line that is not valid JSON stops the run with an error before any records are printed.

## Running tests

The tests use pytest, which `pyproject.toml` does not list as a dependency. From the `project/` directory:

```sh
python -m pip install -e . pytest
python -m pytest
```

The tests are in `tests/test_cli.py`.
