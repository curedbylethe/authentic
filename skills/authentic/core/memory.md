# Memory Core

Frozen record formats and stub headings for optional, approval-gated author and project memory.

## Locations

- Author memory lives in `$HOME/.authentic/`.
- Project memory lives in `.authentic/` in the project directory; upward lookup stops before `$HOME`.

## Records

`profile.md` (approved rules only; loaded automatically; max 6 KB per location) contains sections `Rules`, `Terminology`, `Interests`, and `Exceptions`:

```markdown
### R-3: End on the last real point
Applies: genre=essay
Rule: Do not add a closing paragraph that restates the thesis.
Source: O-2, approved 2026-12-30
Supersedes: none
```

`observations.md` (candidate patterns; never applied to drafts):

```markdown
### O-2: Removes closing paragraphs that restate the thesis
Kind: structure
Applies: genre=essay
Status: candidate
Evidence:
- queue-retro, delivered-1: removed the final paragraph
Counter-evidence: none
```

`Status` is `candidate`, `approved as R-n`, or `rejected`.

`brief.md` header fields: `Title`, `Genre`, `Platform`, `Audience`, `Status`, `Retention` (`normal` or `none`), and `Origin` (`author`, `agent`, or `mixed`).

## Scope

Rules apply strictly to the narrowest matching `genre=`, `platform=`, and `audience=` scope; widening or promoting a rule requires separate approval.

## Lifecycle

Capture, diff, classification, observation, proposal threshold, approval, and retirement steps.

## Approval

Only explicit author approval writes a rule into `profile.md`.

## Retention

Correspondence defaults to `Retention: none`; private excerpts are never stored automatically.

## Commands

Interfaces for inspecting, learning, approving, rejecting, promoting, forgetting, and resetting memory.
