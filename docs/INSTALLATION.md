# Installation Guide

This guide covers all installation methods for `claude-blog`, a Claude Code skill
ecosystem for blog content creation, optimization, and management.

## Prerequisites

| Requirement | Version | Purpose |
|-------------|---------|---------|
| [Claude Code CLI](https://docs.anthropic.com/en/docs/claude-code) | 2.1.69 or later; tested on 2.1.296 | Runtime for all `/blog` commands |
| Python | 3.11.5+ | Quality scoring + 5-gate delivery contract runners (analyze_blog, blog_preflight, blog_render, generate_hero, ...) |
| pip | Latest | Python dependency management |

Claude Code must be installed and configured before installing `claude-blog`.

Version note: the Claude Code changelog first lists the plugin system in
2.0.12 and the `${CLAUDE_SKILL_DIR}` skill variable, which this bundle's skills
use to find their scripts and references, in 2.1.69
([changelog](https://github.com/anthropics/claude-code/blob/main/CHANGELOG.md),
checked 2026-10-12). 2.1.69 is therefore the oldest version this guide can
justify; only 2.1.296 has been tested.

Python 3.11.5+ is required for quality scoring and helper workflows including
`analyze_blog.py`, `blog_preflight.py`, `blog_render.py`, `generate_hero.py`,
and related script checks. Commands that do not invoke those
helpers may still run without Python, but production installs should include it.

---

## Legacy Installer Removal

The upstream `claude-blog` standalone installers and plugin manifests were removed during the Authentic bootstrap. Pin a checkout to a reviewed commit SHA until the portable installer replaces them, and review [SECURITY.md](../SECURITY.md) for reporting and hardening guidance.

### Install Python Dependencies

The installers (Unix and Windows) then try to install the optional packages from
`requirements.txt` with `python3 -m pip install --user` (the same interpreter it
version-checked), or plain `pip` inside an active virtual environment. They never
use `sudo` and never pass `--break-system-packages`. Failure is only a
warning: the skills are already installed. On an externally managed Python
(PEP 668, common on Debian, Fedora and Homebrew) pip refuses, and the installer
prints the virtual-environment commands to use instead:

```bash
python3 -m venv ~/.claude-blog-venv
~/.claude-blog-venv/bin/python -m pip install -r requirements.txt
```

Set `CLAUDE_BLOG_SKIP_PIP=1` (Unix and Windows) to skip the step entirely. Pass
`--with-presentation` extra for optional rendering dependencies.
to opt in to installing the `presentation` extra and Patchright Chromium for
Gate 3 HTML/PDF rendering and visual verification. Python 3.11.5+ is
required; the stock macOS `/usr/bin/python3` is too old, so install a current
Python first (for example `brew install python@3.12`) and open a new terminal.

#### Reproducible install via uv (v1.9.1+)

For deterministic supply-chain hygiene, the repo ships `uv.lock` with hashes
for resolved artifacts. Reproduce the exact
dev environment with:

```bash
pip install uv          # one-time
uv sync --frozen --extra dev  # installs the declared dev environment
```

This is the recommended path for CI, audit, and any context where
"works on my machine" is not enough. The legacy `pip install -e ".[dev]"`
flow still works; it just resolves transitives freshly each time.

Regenerate `uv.lock` after editing `pyproject.toml` dependency bounds:

```bash
uv lock
```

**Core dependencies** (`requirements.txt` and the `core` extra in `pyproject.toml`):

| Package | Version | Purpose |
|---------|---------|---------|
| textstat | >=0.7.3,<1.0.0 | Readability scoring (Flesch, Gunning Fog, SMOG) |
| beautifulsoup4 | >=4.12.0,<5.0.0 | HTML and schema parsing |

**Presentation and Gate 3 delivery dependencies** (required by `blog_render.py`
and `blog_preflight.py --strict` Gate 3 visual verification; not installed by
default to avoid downloading a ~200 MB browser during basic setup):

```bash
# From a git checkout:
pip install -e ".[presentation]"
python3 -m patchright install chromium

# Or for marketplace plugin installs without a local git checkout:
pip install markdown Pillow patchright weasyprint
python3 -m patchright install chromium
```

Note: `blog-notebooklm` uses `patchright install chrome` (real Chrome) via its
own setup script, whereas Gate 3 visual verification uses `patchright install
chromium`. Installing one does not satisfy the other.

**Optional dependencies** (the `advanced` extra; unlock advanced features in `analyze_blog.py`):

```bash
pip install lxml                   # Faster HTML parser backend for BeautifulSoup
pip install jsonschema             # JSON-LD schema validation
pip install spacy                  # NER, advanced NLP
python -m spacy download en_core_web_sm
pip install sentence-transformers  # Semantic similarity / duplicate detection
pip install scikit-learn           # Topic cannibalization clustering
pip install language-tool-python   # Grammar and style checking (requires Java)
```

The analysis script works without optional dependencies by falling back to
basic mode automatically.

---

## Manual Install (File by File)

If you prefer not to run the installer, copy files to these paths manually.
`~` refers to your home directory (`$HOME` on Unix, `%USERPROFILE%` on Windows).

### Directory Structure

```
~/.claude/
├── skills/
│   ├── blog/
│   │   ├── SKILL.md                          # Main orchestrator
│   │   ├── references/                   # 22 files; copy the whole directory
│   │   │   └── *.md
│   │   ├── templates/                        # 12 content type templates
│   │   │   └── *.md
│   │   └── scripts/
│   │       └── analyze_blog.py
│   ├── blog-write/SKILL.md
│   ├── blog-rewrite/SKILL.md
│   ├── blog-analyze/SKILL.md
│   ├── blog-brief/SKILL.md
│   ├── blog-calendar/SKILL.md
│   ├── blog-strategy/SKILL.md
│   ├── blog-outline/SKILL.md
│   ├── blog-seo-check/SKILL.md
│   ├── blog-schema/SKILL.md
│   ├── blog-repurpose/SKILL.md
│   ├── blog-geo/SKILL.md
│   ├── blog-audit/SKILL.md
│   ├── blog-chart/SKILL.md            # internal-only
│   ├── blog-image/SKILL.md            # v1.4.0
│   ├── blog-cannibalization/SKILL.md
│   ├── blog-factcheck/SKILL.md
│   ├── blog-persona/SKILL.md
│   ├── blog-taxonomy/SKILL.md
│   ├── blog-notebooklm/SKILL.md       # v1.5.0
│   ├── blog-audio/SKILL.md            # v1.6.0
│   ├── blog-google/SKILL.md           # v1.6.5
│   ├── blog-cluster/SKILL.md          # v1.7.0
│   ├── blog-flow/SKILL.md             # v1.7.0
│   ├── blog-multilingual/SKILL.md     # v1.7.0
│   ├── blog-translate/SKILL.md        # v1.7.0
│   ├── blog-localize/SKILL.md         # v1.7.0
│   ├── blog-locale-audit/SKILL.md     # v1.7.0
│   ├── blog-brand/SKILL.md            # v1.8.0
│   ├── blog-discourse/SKILL.md        # v1.8.0
│   ├── blog-style/SKILL.md            # v1.10.0
│   └── blog-decay/SKILL.md            # v1.10.0
└── agents/
    ├── blog-researcher.md
    ├── blog-writer.md
    ├── blog-seo.md
    ├── blog-reviewer.md
    └── blog-translator.md             # v1.7.0
```

### Copy Commands (Unix)

```bash
# Create directories. Auto-discover sub-skills via shell glob so we never
# fall behind on the directory list (v1.8.6: replaces the hand-rolled
# 14-skill mkdir from v1.4.0).
mkdir -p ~/.claude/skills/blog/{references,templates,scripts}
mkdir -p ~/.claude/scripts
for d in skills/blog-*/; do
    mkdir -p "${HOME}/.claude/skills/$(basename "$d")"
done
mkdir -p ~/.claude/agents

# Main skill
cp skills/blog/SKILL.md ~/.claude/skills/blog/SKILL.md

# References
cp -R skills/blog/references/. ~/.claude/skills/blog/references/

# Templates
cp -R skills/blog/templates/. ~/.claude/skills/blog/templates/

# Sub-skills plus their payload directories
for d in skills/blog-*/; do
    name=$(basename "$d")
    cp "$d/SKILL.md" "${HOME}/.claude/skills/$name/SKILL.md"
    for payload in references scripts assets templates; do
        if [ -d "$d/$payload" ]; then
            mkdir -p "${HOME}/.claude/skills/$name/$payload"
            cp -R "$d/$payload"/. "${HOME}/.claude/skills/$name/$payload/"
        fi
    done
    if [ -d "${HOME}/.claude/skills/$name/scripts" ]; then
        find "${HOME}/.claude/skills/$name/scripts" -type f -name '*.py' -exec chmod +x {} +
    fi
done

# Agents
cp agents/*.md ~/.claude/agents/

# Root scripts
for f in scripts/*.py; do
    name=$(basename "$f")
    cp "$f" "${HOME}/.claude/scripts/$name"
    chmod +x "${HOME}/.claude/scripts/$name"
    if [ "$name" = "analyze_blog.py" ]; then
        cp "$f" ~/.claude/skills/blog/scripts/analyze_blog.py
        chmod +x ~/.claude/skills/blog/scripts/analyze_blog.py
    fi
done
```

---

## Optional: AI Image Generation

`claude-blog` can generate custom blog images via the direct Gemini API
(`scripts/generate_hero.py`, default model `gemini-nano-banana-2.1`) using a
billed Google AI Studio API key and explicit `--allow-paid` consent.

### Setup (Direct Gemini API)

```bash
# Create an API key at: https://aistudio.google.com/apikey (Gemini image generation is billed per image)
export GOOGLE_AI_API_KEY="your-key-from-aistudio"
```

### Legacy MCP Caveat

The older pinned `@ycse/nanobanana-mcp@1.1.1` MCP package only accepts Gemini
preview image model IDs (`gemini-3.1-flash-image-preview` and
`gemini-3-pro-image-preview`) that Google shut down on 2026-06-25, so the MCP
route is expected to fail. Use the direct API path (`scripts/generate_hero.py
--allow-paid`) instead.

Without paid AI image generation, `/blog write` and `/blog rewrite` work
normally using free stock photos (Openverse / Pixabay / Unsplash / Pexels) or
generated SVG/editorial fallback heroes. AI image generation is optional.

---

## Verification

After installation, verify everything is in place:

### 1. Check installed files

```bash
# Main skill
ls ~/.claude/skills/blog/SKILL.md

# Blog-* directories should list 31 (30 user-facing commands plus the internal blog-chart); total is 32 skill directories (1 orchestrator + 31 sub-skills)
ls ~/.claude/skills/blog-*/SKILL.md | wc -l

# Agents (should list 5: blog-researcher, blog-writer, blog-seo, blog-reviewer, blog-translator)
ls ~/.claude/agents/blog-*.md | wc -l

# References (should list 22 .md files)
ls ~/.claude/skills/blog/references/*.md | wc -l

# Python script
ls ~/.claude/skills/blog/scripts/analyze_blog.py
```

### 2. Restart Claude Code

Close and reopen Claude Code (or restart the CLI) to load the new skills:

```bash
# If running in terminal, exit and relaunch
claude
```

### 3. Test a command

```bash
# Inside Claude Code, run:
/blog strategy "home automation"
```

You should see the orchestrator route to the `blog-strategy` sub-skill and
begin gathering context about the niche.

### 4. Test the Python analysis script

```bash
python3 ~/.claude/skills/blog/scripts/analyze_blog.py --help
```

Expected output:

```
usage: analyze_blog.py [-h] [--version] [--output OUTPUT]
                       [--format {json,markdown,table}] [--batch]
                       [--sort {score,name,words}] [--category CATEGORY]
                       [--fix]
                       input

Blog Quality Analyzer - 5-category, 100-point scoring system
...
```

The output above is abridged to the usage line; run the command for the
full help text, which is the source of truth.

---

## Updating

Pull the latest changes in your reviewed checkout.

---

## Uninstall

Remove any manually linked skill folders and dedicated Python virtual environments created for this repository. Shared Google credentials under `~/.config/claude-seo/` are owned by the user and should be left intact unless no other tool uses them.

Restart your agent runtime after removing linked folders.

---

## Troubleshooting Installation

| Symptom | Cause | Fix |
|---------|-------|-----|
| `/blog` command not found | Runtime not restarted | Close and reopen the runtime |
| `python3: command not found` | Python not installed or not in PATH | Install Python 3.11.5+ via your package manager |
| `pip install` fails | Missing pip or wrong Python version | Run `python3 -m ensurepip --upgrade` |
| Files not found in skill dir | Wrong install location | Verify skill links point to this checkout |

For additional issues, see [TROUBLESHOOTING.md](TROUBLESHOOTING.md).
