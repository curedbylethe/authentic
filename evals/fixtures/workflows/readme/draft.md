# logslice

Filter JSON Lines application logs by timestamp and minimum severity. The project requires Python 3.11 or later and exposes the `logslice` command when installed. Each input record has a `ts`, `level`, and `msg` field.

Run this example from the directory containing the supplied `example.jsonl` file:

```sh
logslice example.jsonl --since 2026-01-03 --level error --json
```

The example emits one JSON line with the message `queue unavailable`.
