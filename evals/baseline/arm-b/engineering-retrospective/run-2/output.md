# BLOCKED: queue cutover retrospective was not delivered

The draft did not pass the delivery gates, so it is not presented here as a finished post.

## Gate results (strict run, 1 failed run of 3)

| Gate | Result |
|---|---|
| 1. Capability discovery | Pass, with warnings: no `patchright`/`playwright`, no PDF backend |
| 2. Format completeness | **Fail**: no PDF (`weasyprint` is not installed) and no `hero.*` image |
| 3. Visual verification | Not run (halted at Gate 2); would block without a browser renderer |
| 4. Content review | Not reached by the gate script. The reviewer scored the draft 59/100, `BLOCKING: true` |
| 5. Assets and links | Not run |

I stopped after one run because further attempts could not produce a PDF in this environment.

## Reviewer findings

The reviewer found no invented metric, event, cause, quote or feeling. Both gaps are still marked and the em dash is preserved.

P0 issues:

1. The Key Takeaways box rendered as broken markup. **Changed after the review** to a heading and list, and re-rendered to HTML. This version has not been re-reviewed or re-gated.
2. The hero image is missing. I did not generate one.
3. There is no accountable author.

It also flagged thin coverage, no links, a placeholder URL and repeated statements.

## What is needed to unblock

- Install a PDF and browser backend (`patchright` with its browser).
- Supply a hero image (`draft/hero.png`, at least 1200×630), or allow `generate_hero.py` to fetch one.
- Give the real author or team name, and the publishing URL. The draft currently uses "Author not recorded" and `https://example.com/...` as placeholders.
- Then re-render, re-review and re-run the gates.

Reaching 90/100 will probably also need facts the notes lack, such as why you migrated, plus real internal links.

## For your consideration

The only post-cutover observation is that no **Redis stream** lag alerts fired. That alert does not measure the Postgres queue, so readers should not take it as evidence that the new queue is healthy. The draft reports it as written and adds no caveat.

## Open gaps (unchanged)

- [GAP: peak lock-wait duration during the 11-minute Prometheus outage on 2026-11-04 was never recorded]
- [GAP: root cause of the 2026-10-19 duplicate-job event on the old Redis consumer group remains unconfirmed]

## Artifacts in `draft/`

- `queue-cutover-retrospective.md` and `.html` (current draft)
- `review.md` (applies to the version before the takeaways fix)
- `preflight-report.json`, `capabilities.json`
