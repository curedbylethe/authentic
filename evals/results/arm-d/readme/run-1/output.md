# logslice

Filter structured JSONL logs by timestamp and minimum severity.

## Install

Requires Python 3.11 or later. From the `project/` directory:

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install .
```

This installs the `logslice` command.

## Usage

```sh
logslice PATH [--since TIMESTAMP] [--level {debug,info,warn,error}] [--json]
```

You can also run it as `python -m logslice.cli PATH`, with the same options.

| Argument | Description |
| --- | --- |
| `PATH` | JSONL log file to read (required). |
| `--since TIMESTAMP` | Include entries whose `ts` is at or after this ISO-8601 timestamp or prefix. |
| `--level LEVEL` | Minimum severity: `debug`, `info`, `warn`, or `error`. Default: `info`. |
| `--json` | Print matches as JSON lines with sorted keys, instead of formatted text. |
| `-h`, `--help` | Show help and exit. |

Examples, where `app.jsonl` is your own log file:

```sh
logslice app.jsonl
logslice app.jsonl --level warn
logslice app.jsonl --since 2026-12-01T10:10
logslice app.jsonl --level error --json
```

### Input and output

Each non-blank line of the input should be a JSON object. The filter uses the `ts` and `level` fields, and text output also shows `msg`:

```json
{"ts": "2026-12-01T10:15:00Z", "level": "error", "msg": "request failed"}
```

In the default text format, that record prints as:

```text
2026-12-01T10:15:00Z [ERROR] request failed
```

- Level matching ignores case. Records with a missing or unrecognized level (such as `warning`) are always excluded.
- `--since` compares strings and does not convert time zones, so use the same timestamp format and zone as your logs. With `--since`, records without `ts` are excluded.
- A line that is not valid JSON stops the command with an error.

## Run tests

The tests use pytest, which `pyproject.toml` does not list as a dependency. From `project/`, with the virtual environment active:

```sh
python -m pip install -e . pytest
pytest -q
```

The tests are in `tests/test_cli.py`, and the CLI source is in `src/logslice/cli.py`.
