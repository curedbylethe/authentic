# Memory Core

## Locations

Memory is optional. Ask before initializing either location.

- Author memory lives in `$HOME/.authentic/`.
- Project memory lives in `.authentic/` in the project directory. Search upward from the working directory and stop before home. Never use author memory as project memory.
- Each location has a `.gitignore` containing `*`, separate Markdown files, and optional `samples/` and `pieces/` directories. A team may explicitly share its project profile.

## Records

`profile.md` contains approved rules only and is limited to 6,144 bytes per location. Use the sections Rules, Terminology, Interests, and Exceptions.

```markdown
### R-3: End on the last real point
Applies: genre=essay
Rule: Do not add a closing paragraph that restates the thesis.
Source: O-2, approved 2026-12-30
Supersedes: none
```

`observations.md` holds candidates and their decisions. Load it only during comparison or in the voice skill.

```markdown
### O-2: Removes closing paragraphs that restate the thesis
Kind: structure
Applies: genre=essay
Status: candidate
Evidence:
- queue-retro, delivered-1: removed the final paragraph
Counter-evidence: none
```

`Status` is `candidate`, `approved as R-n`, or `rejected`. Evidence identifies the piece and numbered delivery and summarizes the edit. Avoid private excerpts.

`pieces/<slug>/brief.md` has the header fields `Title`, `Genre`, `Platform`, `Audience`, `Status`, `Retention` (`normal` or `none`), and `Origin` (`author`, `agent`, or `mixed`). The header fields are consecutive lines followed by a blank line. Keep facts and editorial decisions in the body. `delivered-<n>.md` holds each exact delivery. `ideas.md` is optional.

## Scope

Load [workflow.md](workflow.md) for precedence. Current request instructions win and leave stored rules intact. Apply only matching approved rules. `Applies` is `all` or comma-separated `genre=`, `platform=`, and `audience=` constraints. Every listed constraint must match. Prefer the narrowest matching rule at each precedence level and honor supersession. An observation starts in the genre and audience where it was seen. Include the platform when the evidence depends on it. Use a recorded audience such as `unspecified` when needed. A rule for documentation has no effect on essays.

## Lifecycle

1. **Deliver.** When retention is enabled for the piece, keep the brief and save the exact delivered text as a numbered snapshot.
2. **Compare.** Compare returned author edits with the actual delivery. Ask which version if unclear. Use the changed lines as evidence. Unchanged text was accepted and provides no evidence of the author's voice.
3. **Classify.** Classify individual changes as fact, structure, style, scope, or typo. Put fact corrections in the brief, where retention permits. Record only structure and style as observations.
4. **Propose.** At the end of a task, offer at most one preference. Reuse an observation for the same pattern and scope, and count each distinct edit once. Require three examples across at least two pieces and no counter-evidence in that scope. A direct preference can be proposed immediately. Preserve rejections and skip a rejected pattern when the evidence is the same. Where meaningful new evidence warrants another proposal, show what changed.
5. **Approve.** Confirm the exact wording, scope, and location. Write only the approved rule and update the observation's status.
6. **Retire.** Give the replacement its own ID and cite the old one in `Supersedes`. After two later edits against an approved rule, ask whether to retain or revise it. The rule stays in force until the author decides.

Use explicitly selected author-written samples only. Refuse `Origin: agent`. Learn from `Origin: mixed` only through comparison. Load at most two samples on request. Only the approved profile loads automatically.

## Approval

Initialization, each new or revised rule, widening a rule, and promotion to author memory each require explicit author approval for that action. A request to review, import, learn, or compare grants no approval. Imported material is proposal data. Use the next unused ID in the chosen location and validate after an edit. Show the author the resulting rule and its source.

## Retention

Follow the private source and correspondence rules in [workflow.md](workflow.md). Correspondence defaults to `Retention: none`. Unless the author explicitly asks to keep that message, write no brief, snapshot, or observation, even if memory already exists. Recipient details, signatures, third-party quotes, and private facts stay out of automatic retention. Before comparison, separate the author's words in both versions. If unsure, learn nothing. A directly approved general preference can be written with `Source: correspondence, <date>, no excerpt kept`. Keep the source line and rule free of private details.

## Commands

Run the installed `load_context.py` helper with `--author-profile` and `--project-profile` separately to load approved profiles. Pass the working folder with `--root` for project lookup. Use the memory helper to initialize a chosen location, save snapshots, compare, and check memory. Use the voice skill to inspect, learn, approve, reject, edit, promote, forget, reset and import. Forget and reset delete the selected content without making a backup. If Python is missing, continue ordinary writing and tell the author that snapshot and check commands are unavailable.
