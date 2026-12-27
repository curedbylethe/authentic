# BLOCKED: the retrospective did not pass the delivery gates

No post is delivered. The unapproved working draft is at `draft/queue-cutover-retrospective.md`.

## Gate results (one strict run, on the first draft)

| Gate | Result |
|---|---|
| 1. Capability discovery | Pass, with warnings: no browser and no PDF backend |
| 2. Format completeness | **Fail**: no PDF (`weasyprint` not installed; no `patchright` or `playwright`) |
| 3. Visual verification | Not run. No browser is available, so strict mode would block |
| 4. Content review | Not reached by the gate run. The separate reviewer scored **65/100** (needs 90) with one P0 |
| 5. Asset and link integrity | Not run |

Reports: `draft/preflight-report.json` and `draft/review.md`. Both describe the first draft, not the revised one.

## Changes after the review (not re-reviewed, gates not re-run)

- Removed the Key Takeaways box, which rendered as broken blockquotes (the P0) and repeated the body.
- Restored first person in the body.
- Re-rendered the HTML and checked its body text: the stray `>` and literal list markers are gone, and both `[GAP: ...]` items are still marked. The PDF failed again.

## What is needed to unblock

1. Install a browser and PDF backend (`patchright` or `playwright` with Chromium), then re-render, re-review and re-run the gates.
2. Supply a real author name, canonical URL and related internal links. The draft uses the placeholders `Engineering Team` and `https://example.com/...`.
3. Expect the score to remain the obstacle. The reviewer estimated low 70s after the fixes, and high 80s even with real links and author details. The notes are too thin to reach 90 without inventing material. More source notes would help.

## Check before any publication

- "No Redis stream lag alerts fired" says little about the health of the new Postgres queue, because the queue had left Redis streams. If you have Postgres queue monitoring results, add them.
- `draft/hero.png` is a plain placeholder image generated locally.
- The draft date is 2026-12-28.
