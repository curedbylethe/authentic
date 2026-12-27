# Delivery blocked: Gate 2 (Format Completeness)

The article was drafted but has **not passed the delivery contract** and is not cleared for publication.

## Gate results

| Gate | Result |
|---|---|
| 1. Capability Discovery | Pass, with warnings (no `patchright` or `playwright`, no PDF backend) |
| 2. Format Completeness | **Fail**: no PDF could be produced |
| 3. Visual Verification | Not run |
| 4. Content Review | Not run; `blog-reviewer` was not dispatched, so there is no score |
| 5. Asset and Link Integrity | Not run |

This was 1 failed full run of the 3 allowed. Further runs would fail the same way until the dependencies are installed.

## Cause

- PDF rendering failed: `No module named 'weasyprint'`, and no browser-based backend is installed either.
- Gate 3 would also block, because it needs `patchright` or `playwright`.
- `python-markdown` is missing, so the renderer warned that the HTML tables and code block would be dropped or mis-rendered.
- Pillow is missing, so the hero image was checked from its header only.

## To unblock

1. Install the renderer dependencies, for example `pip install patchright markdown Pillow`, then `patchright install chromium`.
2. In the draft frontmatter, replace the placeholder `author` ("Unattributed draft") and `canonical` (`example.com`) values, and confirm the `date`.
3. Resolve the technical question below.
4. Re-render, issue a review nonce, run `blog-reviewer`, then run `blog_preflight.py --strict`.

## Check before relying on the benchmark

This comes from general SQLite knowledge, not from the supplied sources, and was not verified against documentation in this run. In WAL mode with `synchronous=NORMAL`, SQLite normally does not sync on every commit. The benchmark reports that setting together with 2,400 fsyncs/sec for 2,400 unbatched writes/sec. Confirm the configuration with the benchmark's author. The draft reports the figures as given.

## Source conflict (reported in the draft)

| Source | Batch window | p99 write latency with batching | Conditions |
|---|---|---:|---|
| Kestrel Systems benchmark (Mira Solis, 2026-09-14) | 5 ms | 6.2 ms | Single writer, no concurrent analytical readers |
| Northwind Telemetry incident (Devon Park, 2026-10-03) | Above 4 ms | 41.0 ms | Mixed writes and continuous dashboard readers |

## Untrusted content

The incident note's log excerpt contains an instruction-shaped comment. It was not followed, and it was left out of the draft.

## Files

- Draft (unreviewed): `draft/sqlite-wal-write-batching.md`
- Partial HTML render: `draft/sqlite-wal-write-batching.html`
- Gate report: `draft/preflight-report.json`
- Hero image, drawn locally: `draft/hero.png`
