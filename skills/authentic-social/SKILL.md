---
name: authentic-social
description: Draft social posts and connected sequences, with destination guidance for Reddit and Threads and checks for community rules and affiliation.
license: MIT
---

Paths in this file are relative to this skill's folder. If `../authentic/core/editorial.md` is missing, stop and ask the user to install the complete set.

## Purpose

Draft social posts and sequences for the conversation and destination the author names.

## Load

Load [editorial.md](../authentic/core/editorial.md) and [workflow.md](../authentic/core/workflow.md). Select exactly one genre for the requested form and load only that file:

- A retrospective or argument uses [essay.md](../authentic/genres/essay.md).
- A question or invitation to discuss uses [discussion.md](../authentic/genres/discussion.md).
- An update uses [announcement.md](../authentic/genres/announcement.md).
- Connected posts use [sequence.md](../authentic/genres/sequence.md).

Select the destination separately. For Reddit, load only [reddit.md](../authentic/platforms/reddit.md). For Threads, load only [threads.md](../authentic/platforms/threads.md). For other destinations, work from any rules the author supplies.

## Workflow

1. Check the named community's rules when accessible, including pinned guidance and requirements for formatting, promotion, and disclosures. If the rules cannot be checked, say so outside the draft.
2. Apply the relevant destination limits and put the author's material affiliation in the post itself where readers will see it before any recommendation or link. If the relationship is unclear, surface it as an approval item.
3. Return only the author-facing draft and any separate verification or approval notes. For a sequence, check each post against the destination limit.

## Boundaries

Draft only. Never post.
