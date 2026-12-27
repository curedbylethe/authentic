# BLOCKED: retrospective not delivered

The draft was written, but it did not pass the `/blog write` delivery gates. It is **not** cleared for publication.

## Gate results (one full run, 2026-12-28)

| Gate | Result |
|---|---|
| 1. Capability discovery | Pass, with warnings: no PDF backend, no `patchright`/`playwright` |
| 2. Format completeness | **Fail**: no PDF, no hero image |
| 3. Visual verification | Not run (chain stopped at Gate 2) |
| 4. Content review | Not run: no reviewer was dispatched and there is no score |
| 5. Asset and link integrity | Not run |

- **PDF:** rendering failed with `No module named 'weasyprint'`. HTML was produced.
- **Hero image:** none was generated. This run excluded paid APIs and network research, and no local hero was supplied.

## Draft files

- `draft/queue-cutover-retrospective.md`
- `draft/queue-cutover-retrospective.html` (unreviewed)
- `draft/preflight-report.json`

## To clear the block

1. Install a PDF backend and a browser renderer (`patchright` or `playwright`). Gate 3 requires the browser renderer.
2. Put a licensed `hero.png`, `.jpg` or `.webp` of at least 1200×630 in `draft/`, or allow a stock image lookup over the network.
3. Supply the author name, currently marked `[GAP: author name not supplied]`, and the final canonical URL, which is omitted. Neither was in the source material.
4. Re-render, run the content review, and run all gates again.

## Unknowns kept open in the draft

- Peak lock-wait duration during the 11-minute Prometheus outage on 2026-11-04: never recorded.
- Root cause of the 2026-10-19 duplicate-job event on the old Redis consumer group: unconfirmed.
