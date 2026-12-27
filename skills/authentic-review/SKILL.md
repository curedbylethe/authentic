---
name: authentic-review
description: Read-only editorial review returning quoted blocking and advisory findings plus what to keep, with no overall score and no file edits.
license: MIT
---

Paths in this file are relative to this skill's folder. If `../authentic/core/editorial.md` is missing, stop and ask the user to install the complete set.

## Purpose

Read-only editorial assessment returning structured findings without modifying drafts.

## Load

Load [editorial.md](../authentic/core/editorial.md), [evidence.md](../authentic/core/evidence.md), and [review.md](../authentic/core/review.md).

## Workflow

Evaluate the draft against reader intent and invariants, report quoted findings and what to keep, and state `independent` or `same-context`.

## Boundaries

Never edit files and never emit a numeric overall score.
