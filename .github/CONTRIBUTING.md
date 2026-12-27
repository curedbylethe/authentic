# Contributing to Authentic

Thank you for your interest in contributing to Authentic!

## Getting Started

1. Clone `https://github.com/curedbylethe/authentic`
2. Install dev dependencies: `pip install -e ".[dev]"`
3. Run tests: `python3 -m pytest tests/ -v`
4. Validate skills and references:
   - `python3 scripts/validate_skills.py --root .`
   - `python3 scripts/consistency_check.py --root .`
   - `python3 scripts/check_secrets.py`

## Rules and Conventions

- Read `AGENTS.md` (imported by `CLAUDE.md`) for skill names, relative-path rules, budgets, forbidden terms, and package ownership.
- Keep `SKILL.md` frontmatter for `authentic` and `authentic-*` skills limited to Agent Skills specification fields.
- Do not add `Bash` to retained agent frontmatter `tools` lists or `allowed-tools` preapprovals to skills.
- Use `from __future__ import annotations` and stdlib-only helpers where possible in Python 3.11.5+ scripts.
- Write Conventional Commits (`feat`, `fix`, `docs`, `chore`, `refactor`, `test`, `security`).
- Bugs and feature requests: open an issue at https://github.com/curedbylethe/authentic/issues (templates in `.github/ISSUE_TEMPLATE/`).
- Security disclosures: follow [SECURITY.md](../SECURITY.md). Do **not** open a public issue with technical vulnerability details.
