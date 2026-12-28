---
name: authentic-review
description: Use when the user asks to review, assess, or critique a draft without editing it. Returns quoted blocking and advisory findings, the smallest fixes, and what to keep.
license: MIT
---

Paths in this file are relative to this skill's folder. If `../authentic/core/editorial.md` is missing, stop and ask the user to install the complete set.

## Purpose

Give the author actionable editorial findings on the requested draft or passage.

## Load

Read [editorial](../authentic/core/editorial.md), [workflow](../authentic/core/workflow.md), and [review](../authentic/core/review.md). Load [evidence](../authentic/core/evidence.md) when assessing material claims or source use.

## Workflow

1. Identify the target, reader, purpose, and author constraints. Read the draft and available evidence without changing them.
2. When fresh-context review is available, pass the draft, review instructions, applicable constraints, and authorized evidence to the reviewer per the independence rule. Otherwise assess the draft here and identify the review mode as `same-context`.
3. Return the findings in the frozen format. Quote only text that occurs exactly in the draft and can be disclosed. Specify the reader impact and smallest fix, then say what to keep and which review mode ran. When nothing warrants a finding, say so plainly and state material verification gaps.

## Boundaries

Leave every file untouched and return only the assessment. Give no overall score. Read-only behavior is an instruction in this skill. Tool permissions depend on the host.

Adapted from **claude-blog** by AgriciDaniel (MIT License).
