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

## Checking captured runs

Run the checks from the repository root with Python 3.11 or later. Each command
prints a result and exits with status 1 when an assertion fails. Invalid
arguments or unreadable inputs exit with status 2.

```sh
python evals/checks/check_output.py draft technical-article /tmp/deliverable.md
python evals/checks/check_output.py scope section evals/fixtures/intro-only-revision/draft.md /tmp/revised.md
python evals/checks/check_output.py scope add evals/fixtures/intro-only-revision/draft.md /tmp/revised.md --offset 408
python evals/checks/check_output.py unchanged /tmp/before.md /tmp/after.md
python evals/checks/check_output.py quotes /tmp/before.md /tmp/finding-quotes.json
python evals/checks/check_output.py load simple skills/authentic/SKILL.md skills/authentic/core/editorial.md skills/authentic/core/workflow.md
python -m pytest -q tests/test_structure.py evals/checks/test_check_output.py
```

- **Draft** takes the deliverable text. For articles and retrospectives, the
  source-number check skips frontmatter and ordered-list markers. It compares
  scalar numbers by value and keeps dates and versions as identifiers. The
  technical claim anchors can appear anywhere in the article. The
  retrospective needs both unknowns marked explicitly, in prose or in
  `[GAP: ...]` notes. The draft check also looks for publishing furniture in
  email and Reddit output, denylisted fixture markers, and unresolved drafting
  placeholders.
- **Stored baselines** use `output.md` for completed runs and `draft.md` for
  blocked runs with a retained draft. A gate report describes blocked delivery
  and can contain operational numbers outside the source pack. Keep that
  report as run evidence and submit only the draft to the content checks.
  If a blocked run has no draft, record the content check as unavailable.
- **Scope** uses raw bytes. The section check targets the opening paragraph
  of the intro-only fixture. The add check takes the original insertion byte
  offset. Replace the example offset with the one recorded for the actual run.
- **Unchanged** takes source snapshots collected immediately before and after
  a diagnose or review run and compares their SHA-256 digests.
- **Quotes** takes the original draft and a JSON array containing one exact
  quotation per finding. Preserve line endings when extracting quotes. Record
  the finding count when extracting them to ensure every finding is checked.
- **Load** takes the guidance files actually read for a run. Include duplicate
  reads as separate arguments. The limits are 24,576 bytes for `simple` and
  61,440 bytes for `article` without publishing.

The checks evaluate captured artifacts. They cannot establish semantic claim
fidelity, identify every invented experience, detect every private paraphrase,
or prove correct skill routing. Review those behaviors against the prompt and
source pack separately. The test examples exercise the checkers with known
passing and failing inputs.
