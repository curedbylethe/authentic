---
name: authentic
description: Use for any request to write or improve prose when no other Authentic skill fits, including short pieces such as captions, bios, and announcements. Routes writing, review, revision, and voice requests to the matching Authentic skill.
license: MIT
---

Paths in this file are relative to this skill's folder. If `../authentic/core/editorial.md` is missing, stop and ask the user to install the complete set.

## Purpose

Help the author express their point in a form that fits the reader and task.

## Load

Start with [editorial](core/editorial.md) and [workflow](core/workflow.md). Follow the workflow load rules for evidence, review, and memory. When working directly, load at most one genre if its guidance fits.

## Workflow

1. Identify the deliverable and whether the author wants drafting, assessment, editing, or a change to standing preferences. Match the intent:

   | Request | Skill |
   | --- | --- |
   | Article, essay, or technical retrospective | `authentic-blog` |
   | Documentation, README, tutorial, or guide | `authentic-docs` |
   | Proposal, RFC, or decision document | `authentic-proposal` |
   | Social post or reply, including Reddit or Threads | `authentic-social` |
   | Email, letter, or other correspondence | `authentic-email` |
   | Editorial feedback without changes | `authentic-review` |
   | Change an existing draft | `authentic-rewrite` |
   | Manage author identity or standing writing preferences | `authentic-voice` |

2. Route a clear match by skill name with the original constraints. A revision or assessment request takes priority over the genre of the text being revised or assessed. A standing preference is a voice task, while a preference for the current draft is a drafting constraint.
3. For other tasks, proceed directly using the core and any one fitting genre. If none fits, state the assumption briefly outside the deliverable and write in the shape the request needs. For example, a short caption may need only one line.
4. Ask a focused question only if a wrong guess would cause meaningful rework or risk violating the request. Otherwise use the most reversible assumption. Apply the workflow's effort and delivery rules.

## Boundaries

Keep the requested genre and format even if the matching skill cannot be invoked. Apply the core and report the unavailable route briefly. Where no genre fits, use the core alone, without imposing article, email, proposal, or other genre structure.
