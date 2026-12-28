# Architecture

Authentic installs nine Agent Skills. The `authentic` skill detects intent and
routes writing, research, editing, and author preferences to the relevant
skill. The shared core sets editorial precedence, evidence, and review rules.
Genre guidance applies the core to the document type.

## Blog engine

[Authentic Blog](../skills/authentic-blog/SKILL.md) owns articles, essays, and
technical retrospectives. Normal drafting loads the core and one genre.
Substantial factual work adds source verification, outline approval, and
independent editorial review. The author can override the writing effort.
An explicit packaging request adds the local publishing workflow.

Capabilities load on demand. See the [migration map](COMMANDS.md) for entry
points. Blog-specific templates, role instructions, and references are bundled
with the skill. Runtime scripts and data live there too. Repository tooling in
`scripts/` checks consistency, skill metadata, dependencies, and secrets. CI invokes
`scripts/dependency_smoke.py` for locked optional dependencies.

## Installed paths

The [installer](INSTALLATION.md) puts a link to each skill in both discovery
directories. Each skill can resolve the shared core and the blog engine can
find its scripts and data through its own installation path. Resolve executable
paths from the trusted installation before calling them. Project files can
supply inputs through the documented path checks.

## Delivery artifacts

`draft` and `researched` deliver Markdown. `publish` adds HTML, PDF, a
scorecard, and applicable visuals under the selected output directory. Review
and rendering use the current draft. Files stay local.
