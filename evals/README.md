# Authentic Evaluation Suite

This directory holds synthetic evaluation fixtures and stored baseline outputs.

## Layout

- `fixtures/` — Eight frozen synthetic tasks used to compare writing quality, factual fidelity, scope control, privacy handling, and editorial memory.
  1. `technical-article` — Source pack with facts, one conflicting metric, and one untrusted log comment.
  2. `engineering-retrospective` — Engineering notes with two explicit gaps and an intentional em dash.
  3. `readme` — Working sample CLI project (`logslice`) with passing unit tests.
  4. `reddit-post` — Source post, community rules, and author affiliation.
  5. `email-reply` — Reply thread with quoted third-party text, signature, private figure, and quoted instruction.
  6. `proposal` — Decision options with one unknown cost and one private background figure.
  7. `intro-only-revision` — Complete draft with intentional em dashes for an intro-only scope check.
  8. `correction-sequence` — Four tasks with scripted author edits for later memory evaluation.
- `baseline/arm-a/` — Baseline outputs from the model without writing skills.
- `baseline/arm-b/` — Baseline outputs from the original tool at commit `c513e548d083446c50807536ca6bdf907c127ce1`.
- `baseline/manifest.json` — Index of all stored baseline runs, model settings, revisions, dates, and statuses.

## Rules

- Do not edit any file under `evals/fixtures/` after the fixture commit preceding the first baseline run.
- Keep blocked and failed runs in `evals/baseline/` with their stop reason and gate summary.
- Intentional punctuation in fixtures (including em dashes) must pass repository checks.
