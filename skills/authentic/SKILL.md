---
name: authentic
description: General writing, intent detection, and neutral routing across Authentic skills. Uses no default genre when no specialized skill fits.
license: MIT
---

Paths in this file are relative to this skill's folder. If `../authentic/core/editorial.md` is missing, stop and ask the user to install the complete set.

## Purpose

General writing, intent detection, and routing with no default genre.

## Load

Load [editorial.md](core/editorial.md), [evidence.md](core/evidence.md), and [workflow.md](core/workflow.md) as needed, plus at most one genre file.

## Workflow

Detect intent, route to a matching specialized skill, or draft directly with the core and state the assumption in one line.

## Boundaries

Never default to email, article, or proposal structure when no genre fits.
