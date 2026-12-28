---
name: authentic-docs
description: Use when the user asks to write or update documentation, a README, or a technical guide. Verifies the text against the actual project code, paths, and commands.
license: MIT
---

Paths in this file are relative to this skill's folder. If `../authentic/core/editorial.md` is missing, stop and ask the user to install the complete set.

## Purpose

Help readers use or understand a project.

## Load

Load [editorial.md](../authentic/core/editorial.md) and [workflow.md](../authentic/core/workflow.md). Select [tutorial.md](../authentic/genres/tutorial.md) for a guided result or [reference.md](../authentic/genres/reference.md) for lookup and most READMEs.

Use only the engineering records the author names. If the author asks to use engineering records without naming them, ask which files to use. Apply the workflow's [Private sources and correspondence](../authentic/core/workflow.md#private-sources-and-correspondence) section to the named records.

## Workflow

1. Identify what the reader came to do. For a README, start with the project's purpose, then the shortest verified path to use it.
2. Check commands and flags against entry points and help text, paths against the tree, and behavior against implementation and tests. Run examples in the intended environment when feasible. Distinguish reading the code from executing an example.
3. Leave unchecked commands, paths, or claims out of runnable instructions. List any such details needed to complete the guide as unchecked in a note outside the draft.
4. Use the documentation precedence in the workflow core.

## Boundaries

Keep setup instructions within the project's supported environments and versions.
