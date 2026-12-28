# Troubleshooting

Common issues, their causes, and fixes for Authentic Blog. Issues are grouped
by category and ordered from most to least common.

---

## Installation Issues

### Skill missing after installation

From the checkout, run `./install.sh --dry-run` to check the discovery paths.
Restart the host after installing, then open its skill picker and look for
`authentic-blog`. Keep the source checkout at the path used when installing.

### Python script errors

**Symptom**: `authentic-blog analyze` fails when running `analyze_blog.py`, or the
script exits with an import error.

**Cause**: Python dependencies are not installed.

**Fix**: use a virtual environment, so no system Python is modified and no
`sudo` is needed:
```bash
python3 -m venv ~/.claude-blog-venv
~/.claude-blog-venv/bin/python -m pip install -r requirements.txt
```
Then run the helper scripts with `~/.claude-blog-venv/bin/python` (or activate
the environment first). Outside a virtual environment, `python3 -m pip install
--user -r requirements.txt` works on Python builds that are not externally
managed.

### Externally managed Python environments

**Symptom**: `pip install` reports `externally-managed-environment` (PEP 668).

**Cause**: Debian, Fedora, Homebrew and similar Pythons refuse package installs
outside a virtual environment.

**Fix**: create the virtual environment shown above. Do not use `sudo` or
`--break-system-packages`.

### Python 3.11.5+ is required

**Cause**: macOS ships `/usr/bin/python3` at 3.9 or older, and some Linux
releases ship 3.10 or 3.11.2.

**Fix**: install a current Python (`brew install python@3.12`, the python.org
installer, `uv python install 3.12`, or your distribution's `python3.12`
package), open a new terminal, and confirm `python3 --version` reports 3.11.5 or
newer.

### Missing textstat or beautifulsoup4

**Symptom**: `analyze_blog.py` runs but reports `ModuleNotFoundError: No module
named 'textstat'` or similar.

**Cause**: The optional Python dependencies are not installed.

**Behavior**: The analysis script is designed for **graceful degradation**.
Without optional dependencies, it falls back to basic mode:

| Dependency | When Missing | Fallback |
|-----------|-------------|----------|
| textstat | No Flesch/Gunning Fog scores | Sentence length heuristics |
| beautifulsoup4 | No HTML schema parsing | Regex-based detection |
| lxml | BeautifulSoup uses html.parser | Slower but functional |
| spacy | No NER analysis | Skipped (optional feature) |
| sentence-transformers | No semantic similarity | Skipped (optional feature) |
| scikit-learn | No topic clustering | Skipped (optional feature) |
| language-tool-python | No grammar checking | Skipped (optional feature) |

The script will produce results with reduced detail but will not crash.
Install dependencies for full functionality:

```bash
pip install -r requirements.txt  # Core deps
# Optional (install individually as needed):
pip install spacy sentence-transformers scikit-learn language-tool-python
```

---

## Content Quality Issues

### Low quality scores (below 60)

**Symptom**: `authentic-blog analyze` returns a score below 60 ("Poor" rating).

**Common Causes and Fixes**:

| Issue | Impact | Fix |
|-------|--------|-----|
| Important claims lack clarity or support | Readiness and content points vary | State the point early and add verified evidence where needed; no fixed length |
| Fabricated statistics | Critical integrity issue | Remove or replace with verified support |
| Missing images | Context-dependent | Add an image only when it improves understanding |
| Missing charts | Context-dependent | Add a chart only when data relationships need one |
| No FAQ section | No score penalty | Add Q&A only when genuine reader questions warrant it |
| Difficult paragraph pacing | Advisory only | Split or combine passages when comprehension improves |
| Missing `lastUpdated` | No automatic penalty | Add it only after a substantive update and keep it truthful |
| Excessive self-promotion | Editorial issue | Remove promotion that distracts from the reader task |

**Quick fix workflow**:
```
1. authentic-blog analyze <file>           # Get the score and issues
2. authentic-blog rewrite <file>           # Auto-fix most issues
3. authentic-blog analyze <file>           # Verify improvement
```

### Important section point not detected

**Symptom**: Score report says an important section lacks a clear, supported
point even though the section contains data.

**Cause**: A material claim needs source support close enough for readers to
identify what the source substantiates. Put evidence where it best supports
comprehension; it may appear in the first or a later paragraph.

**Supported placement example**:
```markdown
## How Does AI Search Impact Blog Traffic?

AI Overviews initially caused a 61% decline in organic CTR across 3,119 queries
in a 2025 Seer Interactive study
([Seer Interactive](https://seerinteractive.com), 2025). Later 2026 reporting
showed partial CTR rebound in some query sets, so treat this as historical
context rather than a universal current rate.
```

**Unsupported attribution example**:
```markdown
## How Does AI Search Impact Blog Traffic?

The landscape of search is changing rapidly. Many marketers are concerned
about the future of organic traffic.

According to Seer Interactive, CTR declined 61%.
```

The problem in the second example is not paragraph position. The material
measurement lacks a usable citation and enough study context to verify it.

### Statistics flagged as "fabricated"

**Symptom**: Quality report flags statistics as fabricated or unsourced.

**Cause**: The scoring system looks for inline attribution within 200
characters of a number. Missing or malformed citations trigger this flag.

**Correct attribution format**:
```markdown
initial 61% decline in organic CTR ([Seer Interactive](https://seerinteractive.com), 2025)
```

**Formats that may not be detected**:
```markdown
According to a recent study, CTR declined 61%.     # No source name or link
CTR declined 61% (source: Seer Interactive)         # No URL
CTR declined 61%. Source: Seer Interactive [1]       # Footnote style
```

---

## Template Issues

### Template not loading

**Symptom**: `authentic-blog write` does not follow the expected template structure
for the content type.

**Causes and fixes**:

1. **Templates not installed**: Verify the templates directory exists:
   ```bash
   ls ~/.claude/skills/authentic-blog/templates/
   ```
   If empty or missing, check that the skill folder is linked properly.

2. **Wrong install path**: Templates must be in
   `~/.claude/skills/authentic-blog/templates/`, not in the repository's
   `skills/authentic-blog/templates/` directory.

3. **Template file corrupted**: Re-copy from the repository:
   ```bash
   cp skills/authentic-blog/templates/*.md ~/.claude/skills/authentic-blog/templates/
   ```

### Wrong template selected

**Symptom**: `authentic-blog write` picks a how-to template when you wanted a listicle.

**Fix**: Specify the content type explicitly:
```
authentic-blog write listicle: "10 Best Monitoring Tools for 2026"
authentic-blog write --type comparison "Datadog vs Grafana"
```

Or state the type in natural language:
```
authentic-blog write a comparison post about Datadog vs Grafana
```

---

## Editorial review

For researched work, the host needs fresh-context delegation to complete an
independent review. If unavailable, the workflow reports that review as
pending. The role instructions are bundled under
[roles](../skills/authentic-blog/roles), alongside the skill rather than in a
host-specific agent directory.

## Schema and SEO Issues

### Schema detection failing

**Symptom**: `authentic-blog seo-check` or `authentic-blog analyze` reports "No schema detected"
even though the post has JSON-LD markup.

**Causes**:

1. **Schema injected via JavaScript**: AI crawlers (GPTBot, ClaudeBot,
   PerplexityBot) and the analysis script cannot see schema that is
   injected client-side via JavaScript. Schema must be present in the HTML
   source (server-rendered).

   **How to check**: Disable JavaScript in your browser and view source.
   If the `<script type="application/ld+json">` block is missing, your
   schema is JS-injected.

   **Fix**: Move schema to server-rendered HTML:
   - Next.js: Use `generateMetadata()` or `<script>` in `layout.tsx`
   - Hugo: Add to template `<head>` partial
   - WordPress: Use a plugin that renders in PHP, not JS

2. **Schema in wrong format**: The analyzer looks for
   `<script type="application/ld+json">` blocks. Other formats (Microdata,
   RDFa) may not be detected.

3. **MDX FAQSchema component**: If using a React component like
   `<FAQSchema>`, ensure it renders the JSON-LD in the HTML output, not
   just the visual FAQ.

### JSON-LD validation errors

**Symptom**: `authentic-blog schema` generates markup that fails validation.

**Fix**: Test the generated JSON-LD at:
- https://validator.schema.org/
- https://search.google.com/test/rich-results

Common issues:
- Missing `@context` or `@type` fields
- `dateModified` not matching `lastUpdated` in frontmatter
- Image URL not accessible (returns 404)
- Author `@type` should be `Person`, not `Organization`

---

## Delivery Gate Issues

Delivery gates run only for explicit publish packaging.

The gates are specified once, in
[`skills/authentic-blog/references/blog-delivery-contract.md`](../skills/authentic-blog/references/blog-delivery-contract.md).
These are the messages people hit most.

### Gate 4: "review verifier state missing"

**Cause**: the review nonce was never issued for this draft. **Fix**: after
rendering, run `blog_preflight.py --init-review-nonce --draft <D>`, spawn
`blog-reviewer` with that nonce, and save its report verbatim to `<D>/review.md`
(the reviewer has no Write tool, so the orchestrator saves it).

### Gate 4: "draft changed after the review nonce was issued: <file>"

**Cause**: `S.md`, `S.html`, `S.pdf` or the hero changed after the nonce was
issued, so the stored review no longer describes the files. This is intended
behavior, not a flaky test. **Fix**: re-render, re-issue the nonce and re-review.
Older state files written before digests existed skip this check with a warning.

### Gate 2: placeholders, filenames, hero, PDF, source hash

Gate 2 reports leftover `[IMAGE`, `[CHART` or `[INTERNAL-LINK` markers, artifact
or image filenames that are not lowercase slugs, a hero that does not decode or
is smaller than 1200x630, a PDF that is not a real PDF, and an HTML
`blog-source-sha256` that does not match the `.md`, or an `.html` body edited by hand after render
(`blog-body-sha256`). The fix for the last two is
always to re-run `blog_render.py` (which also refuses `.html` input). It also
reports static HTML problems (lang, title, meta description, one H1, heading
order, og tags, noindex, missing `alt`, `<script>`, inline handlers, iframes),
each naming the element and the fix.

### Gate 5: external link failures

The renderer's own footer link is checked for its scheme only, so a fully local
article can pass offline. External links need network access: when several fail
at once the message says the cause may be a network or DNS problem on your
machine. Run `curl -I <url>` from the same machine to tell the difference, then
re-run the gates on a working connection.

---

## Platform-Specific Issues

### MDX compilation errors after blog write/rewrite

**Symptom**: The generated MDX file fails to compile in Next.js.

**Common causes**:

| Error | Cause | Fix |
|-------|-------|-----|
| `stroke-width` is not valid | HTML attributes in JSX | Convert to camelCase: `strokeWidth` |
| `class` is not valid | HTML `class` in JSX | Use `className` |
| `style="..."` syntax error | String style in JSX | Use object: `style={{...}}` |
| Unexpected `{` | Curly braces in markdown text | Escape: `\{` |
| `<` in text content | Angle brackets in prose | Use `&lt;` or wrap in backticks |

**Prevention**: When the platform is detected as MDX/Next.js, the sub-skills
automatically use JSX-compatible syntax. If errors persist, specify the
platform explicitly:

```
authentic-blog write "topic" --format mdx
```

### Hugo front matter format mismatch

**Symptom**: Hugo does not recognize the YAML frontmatter fields.

**Fix**: Hugo uses TOML frontmatter by default (`+++` delimiters). If your
Hugo site uses YAML (`---` delimiters), add to `hugo.toml`:
```toml
[markup.frontmatter]
  date = ["date"]
  lastmod = ["lastUpdated", "lastmod"]
```

---

## Performance Issues

### Commands running slowly

**Symptom**: `authentic-blog write` or `authentic-blog brief` takes a long time to complete.

**Causes**:
- **Research phase**: WebSearch calls for statistics and images can take
  30-60 seconds depending on the topic
- **Chart generation**: Each `blog-chart` invocation adds 10-20 seconds
- **Large context**: Loading many reference files increases processing time

**Mitigation**:
- Provide a brief first (`authentic-blog brief`) to pre-do research, then use
  `authentic-blog write` with the brief (skips research phase)
- For analysis, use `analyze_blog.py` directly for faster automated metrics

### Delivery gate document audit hangs on a large draft

**Symptom**: `blog_preflight.py` spends minutes in the document audit on a
draft with many unclosed tags (for example thousands of `<img ` fragments).

**Cause**: the standard library `html.parser` in Python 3.11.13 and older,
3.12.11 and older, and 3.13.5 and older takes quadratic time on long runs of
unclosed tags. Newer patch releases fixed it.

**Fix**: upgrade to Python 3.11.14+, 3.12.12+, 3.13.6+, or any 3.14 release
(`python3 -VV` shows the exact version). On Windows, python.org publishes no
installers past 3.11.9 and 3.12.10, so install 3.13.6+ or 3.14 there. The
plugin still accepts `>=3.11.5`, so dependency checks do not force this upgrade.

### analyze_blog.py batch mode slow on large directories

**Symptom**: `--batch` mode takes a long time on directories with many files.

**Fix**: The script processes files sequentially. For large directories,
analyze subsets:
```bash
python3 analyze_blog.py posts/2026/ --batch    # Only 2026 posts
python3 analyze_blog.py posts/drafts/ --batch  # Only drafts
```

---

## Delivery Gate 3 (Patchright / Chromium) Errors

**Symptom**: `blog_preflight.py --strict` blocks on Gate 3 with
`neither patchright nor playwright is installed`.

**Fix**: Install the presentation extra and Chromium browser:
```bash
pip install -e ".[presentation]"          # or: pip install markdown Pillow patchright weasyprint
python3 -m patchright install chromium
```
(`blog-notebooklm` uses `patchright install chrome` separately; Gate 3 requires
`chromium`.)

---

## Blog Studio Discontinued

**Symptom**: `/plugin update blog-studio@agricidaniel-blog` fails (for example
with `Permission denied (publickey)` on older marketplace checkouts).

**Fix**: `blog-studio` was discontinued and removed from the upstream
`claude-blog` repository in v2.4.0. Uninstall the old companion
plugin if it is still enabled:

```bash
/plugin uninstall blog-studio@agricidaniel-blog
```

---

## Getting Help

If your issue is not listed here:

1. **Check the version**: Ensure you are on a reviewed commit (per [SECURITY.md](../SECURITY.md)).
2. **Verify file integrity**: Compare installed files with the repository:
   ```bash
   diff ~/.claude/skills/authentic-blog/SKILL.md skills/authentic-blog/SKILL.md
   ```
3. **Open an issue**: https://github.com/curedbylethe/authentic/issues
