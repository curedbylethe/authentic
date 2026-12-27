---
name: authentic-rewrite
description: Revise existing drafts within a declared scope (section, light, add, full, or diagnose) while preserving text and voice outside scope.
license: MIT
---

Paths in this file are relative to this skill's folder. If `../authentic/core/editorial.md` is missing, stop and ask the user to install the complete set.

## Purpose

Targeted revision governed by one declared editing scope.

## Load

Load [editorial.md](../authentic/core/editorial.md) and [workflow.md](../authentic/core/workflow.md).

## Workflow

Declare one scope (`section`, `light`, `add`, `full`, or `diagnose`) before editing; route `diagnose` to read-only review.

## Boundaries

Keep text outside `section` and `add` scopes byte-identical and preserve intentional author punctuation in `light` rewrites.
