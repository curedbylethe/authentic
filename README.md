# Authentic

**Status:** Bootstrapping for v0.1.0.

Authentic is being reshaped from its upstream fork into a portable editorial system: nine plain Agent Skills over one shared editorial core, with optional author memory.

## Origin

Authentic is derived from [`AgriciDaniel/claude-blog`](https://github.com/AgriciDaniel/claude-blog) (commit `c513e548d083446c50807536ca6bdf907c127ce1`) under the MIT License. See [LICENSE](LICENSE), [NOTICE](NOTICE), and [docs/CONTRIBUTORS.md](docs/CONTRIBUTORS.md).

## Current Layout

- `AGENTS.md` (imported by `CLAUDE.md`) freezes the public skill list, path rules, budgets, forbidden terms, and package ownership.
- `skills/authentic/` and `skills/authentic-*/` contain the v0.1.0 skeleton stubs and shared helper copies.
- `skills/blog*/`, `agents/`, `scripts/`, and `data/` remain in place during bootstrap for relocation into `authentic-blog`.
- `evals/` holds frozen synthetic fixtures and stored Arm A and Arm B baseline runs.

## Security

Do **not** open a public issue with technical vulnerability details. See [SECURITY.md](SECURITY.md).
