# Authentic Contracts

This file freezes shared repository contracts for Authentic v0.1.0. `CLAUDE.md` imports this file.

Contract changes occur only through a dedicated change that edits the contract alone and merges before any work that relies on it.

## Contract 1: Public Skills

| Skill | Responsibility |
| --- | --- |
| `authentic` | General writing, intent detection, and routing. No genre is its default |
| `authentic-blog` | Articles, essays, and technical retrospectives |
| `authentic-docs` | Documentation, READMEs, and guides |
| `authentic-proposal` | Proposals, RFCs, and decision documents |
| `authentic-social` | Reddit, Threads, and other social platforms |
| `authentic-email` | Professional and personal correspondence |
| `authentic-review` | Editorial assessment. Never edits |
| `authentic-rewrite` | Revision within a declared scope |
| `authentic-voice` | Author identity and preferences |

A distinct user intent justifies a skill, even when most of its implementation is shared. A publication platform alone does not.

## Contract 2, 4, 5, and 6 Locations

To state each rule once, the remaining contracts live in the core stubs under `skills/authentic/core/`:

- Contract 2 (core headings): the H2 headings of `editorial.md`, `evidence.md`, `workflow.md`, `memory.md`, and `review.md`.
- Contract 4 (precedence and effort levels): `skills/authentic/core/workflow.md`.
- Contract 5 (memory records): `skills/authentic/core/memory.md`.
- Contract 6 (review findings): `skills/authentic/core/review.md`.

## Contract 3: Paths and Reference Direction

Every path in a skill is relative to the folder of the `SKILL.md` that names it. If `../authentic/core/editorial.md` is missing, the skill stops and asks the user to install the complete set.

Reference direction:

- `skills/authentic/core/` refers only to `skills/authentic/core/`.
- `skills/authentic/genres/` may refer to `skills/authentic/core/` and must not refer outside `core/` or to other genres or platforms.
- `skills/authentic/platforms/` refers to nothing.
- `skills/authentic` and `skills/authentic-*` skills may refer only to their own folder and to `../authentic/`.

## Contract 7: Budgets and Forbidden Terms

| Item | Limit |
| --- | --- |
| Nine descriptions together | 2,800 characters |
| `core/editorial.md` | 8 KB (8,192 bytes) |
| Each other core file | 6 KB (6,144 bytes) |
| Each genre or platform file | 3 KB (3,072 bytes) |
| Each `SKILL.md` | 6 KB (6,144 bytes) |
| Each memory profile, per location | 6 KB (6,144 bytes) |
| Simple request: skill, `editorial.md`, `workflow.md`, one genre | 24 KB (24,576 bytes), about 6,000 tokens |
| Article draft without `publish` | 60 KB (61,440 bytes), about 15,000 tokens |

Files in `skills/authentic/core/`, `skills/authentic/genres/`, and `skills/authentic/platforms/` must not contain `SEO`, `keyword`, `schema`, `Key Takeaways`, `/blog`, or a runtime name (`Claude`, `Claude Code`, `Codex`, `OpenCode`).

Frontmatter in `skills/authentic/SKILL.md` and `skills/authentic-*/SKILL.md` uses only Agent Skills specification fields: `name`, `description`, `license`, `compatibility`, `metadata`.

## Contract 8: Package Ownership

Every tracked path belongs to exactly one package after bootstrap merges. Exact file entries override parent directory prefixes.

| Package | Owns |
| --- | --- |
| #2 | `skills/authentic/SKILL.md`, `skills/authentic/core/editorial.md`, `skills/authentic/core/evidence.md`, `skills/authentic/core/workflow.md`, `skills/authentic/core/review.md`, `skills/authentic-review/`, `skills/authentic-rewrite/`, `evals/checks/`, `evals/README.md`, `tests/test_structure.py` |
| #3 | `skills/authentic-blog/`, `skills/blog/`, `skills/blog-*`, `agents/`, `scripts/`, `data/`, `tests/blog/`, `tests/conftest.py`, `tests/evaluations.json`, `tests/fixtures/`, remaining original `tests/test_*.py`, `install.sh`, `tests/test_install.py`, `.github/`, `.gitattributes`, `.gitignore`, `.mcp.example.json`, `pyproject.toml`, `uv.lock`, `requirements.txt`, `requirements.lock`, `docs/ARCHITECTURE.md`, `docs/COMMANDS.md`, `docs/INSTALLATION.md`, `docs/MCP-INTEGRATION.md`, `docs/PRIVACY.md`, `docs/PUBLISHING.md`, `docs/TEMPLATES.md`, `docs/TROUBLESHOOTING.md` |
| #4 | `skills/authentic/core/memory.md`, `skills/authentic/scripts/`, `skills/authentic-voice/`, `tests/test_memory.py`, `tests/test_load_context.py`, `tests/test_style_learn.py`, `docs/memory.md`, `SECURITY.md` |
| #5 | `skills/authentic/genres/`, `skills/authentic/platforms/`, `skills/authentic-docs/`, `skills/authentic-proposal/`, `skills/authentic-social/`, `skills/authentic-email/`, `evals/fixtures/workflows/`, `tests/test_workflows.py`, `README.md`, `docs/migration.md` |
| #6 | `AGENTS.md`, `CLAUDE.md`, `CHANGELOG.md`, `LICENSE`, `NOTICE`, `CITATION.cff`, `docs/CONTRIBUTORS.md`, `evals/REPORT.md`, `evals/results/`, `evals/baseline/`, `evals/fixtures/technical-article/`, `evals/fixtures/engineering-retrospective/`, `evals/fixtures/readme/`, `evals/fixtures/reddit-post/`, `evals/fixtures/email-reply/`, `evals/fixtures/proposal/`, `evals/fixtures/intro-only-revision/`, `evals/fixtures/correction-sequence/` |

### Correspondence Interface

- #2 owns the rule in `skills/authentic/core/workflow.md`, under "Private sources and correspondence".
- #4 owns enforcement in `skills/authentic/core/memory.md` and the memory script under `skills/authentic/scripts/`.
- #5 applies both in `skills/authentic-email/SKILL.md` and does not restate them.
