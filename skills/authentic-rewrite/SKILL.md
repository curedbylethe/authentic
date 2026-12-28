---
name: authentic-rewrite
description: Use when the user asks to edit, tighten, shorten, or restructure an existing draft or one section of it. Works within one declared scope and leaves the rest unchanged.
license: MIT
---

Paths in this file are relative to this skill's folder. If `../authentic/core/editorial.md` is missing, stop and ask the user to install the complete set.

## Purpose

Improve an existing draft while preserving the author's intent and everything outside the requested scope.

## Load

Read [editorial](../authentic/core/editorial.md) and [workflow](../authentic/core/workflow.md). Follow their load rules for any additional material.

## Workflow

1. Resolve the requested target and declare one scope from the workflow: `section`, `light`, `add`, `full`, or `diagnose`. For `diagnose`, route by name to `authentic-review` before editing. If it is unavailable, apply the [review core](../authentic/core/review.md) in place.
2. Identify what works before revising. Preserve the author's useful insights, verified first-hand claims, perspective, and any effective references or visuals. Change wording and rhythm only to serve the request. Keep intentional em dashes, other punctuation, and contractions during a light pass.
3. For a file, read the original bytes before determining the replacement span or insertion offset. For `section`, splice the revised span between the original prefix and suffix. For `add`, splice the insertion between the original prefix and suffix at the same offset. Include separators inside the new bytes. Preserve the source encoding, line endings, and final newline outside the edit. Avoid a whole-file formatter or text-mode round trip.
4. Compare the output prefix and suffix against the original before writing or returning the result. For pasted text, return the requested replacement or insertion when that satisfies the request. Otherwise preserve all text outside the change as supplied and disclose any byte-level check you could not perform. Check that the edit accomplishes the requested change without adding unsupported claims.

## Boundaries

`section` and `add` require byte identity outside the target. Under `light`, keep the author's wording wherever possible. `full` still preserves meaning and evidence. `diagnose` changes no file.

Adapted from **claude-blog** by AgriciDaniel (MIT License).
