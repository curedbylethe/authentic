# Local Publish Checklist

Use this checklist only when the author explicitly requests `publish`. The
[delivery contract](blog-delivery-contract.md) is authoritative.

Set `BLOG_SCRIPT_DIR` to the absolute path of `scripts/` in this installed
skill. Use the reviewed Markdown as input. Keep all packaging artifacts local.

## Gate Steps

Draft folder `D`, slug `S`. Create `D` first (`mkdir -p "$D"`), then run
capability discovery once before packaging:
`python3 "$BLOG_SCRIPT_DIR/blog_preflight.py" --draft "$D" --gate 1`. If `D` was
used before and this is a new write, a new rewrite, or a new edit pass on a delivered post (its last full run passed), run
`python3 "$BLOG_SCRIPT_DIR/blog_preflight.py" --draft "$D" --reset-iterations`
before Gate 1 so the new draft gets its own 3 failed runs. Never reset inside a
failing repair loop.

1. Stage the reviewed Markdown at `D/S.md`. Add the required publish frontmatter and resolve draft markers in step 2.
2. Prepare visuals:
   - Hero: keep a valid local hero (a real image of at least 1200x630, the size Gate 2 enforces, named lowercase `hero.<ext>`); otherwise run `python3 "$BLOG_SCRIPT_DIR/generate_hero.py" --topic '<title>' --tags '<tags>' --out "$D"` or use `capabilities/image.md`. Run it without `--allow-paid` by default: a Gemini key is then ignored and the script uses its free rungs. Add `--allow-paid` only after the `capabilities/image.md` cost and consent gate approved the paid call. `SKILL.md` produces one hero, in this step. Record provider, model ID, prompt, license and attribution.
   - Pass title and tags as separate argument values. Do not interpolate them into a shell command.
   - Charts: follow `capabilities/chart.md` for each `[CHART]` marker and embed the SVG in a `<figure>`.
   - Internal links: replace each `[INTERNAL-LINK]` with a real link to a page that exists, or remove the marker and keep the plain text.
   - Images: replace each `[IMAGE]` with a local file in `D`, or remove it.
   - Attribution: if `hero-credit.txt` names a license that needs visible credit (CC BY, BY-SA, or a stock license that asks for it), add the credit line to the article's Sources section or the hero caption. The renderer does not publish it.
   - Optional: `roles/seo.md` on the resolved `S.md`, then `blog_hygiene.py --md "$D/S.md" --apply` on the markdown only, never on rendered files.
   - Confirm no marker remains: search `S.md` for `[INTERNAL-LINK`, `[IMAGE` and `[CHART`.
3. Render: `python3 "$BLOG_SCRIPT_DIR/blog_render.py" --md "$D/S.md" --out-dir "$D"`.
4. Init nonce: `NONCE=$(python3 "$BLOG_SCRIPT_DIR/blog_preflight.py" --init-review-nonce --draft "$D")`.
5. Review: give the [reviewer role](../roles/reviewer.md) the draft path, reference roots and the nonce in a fresh read-only context.
   - It returns the report as text. Save that text verbatim to `D/review.md` (no edits).
   - Required: score 90/100 or higher (see the threshold table in `references/quality-scoring.md`; unpublished drafts follow its draft-stage rule), zero P0 issues, a matching `Nonce:` line, a `BLOCKING: true|false (reason)` line, and a trailing `<!-- review-verdict:v1 {...} -->` JSON block matching the outer prose.
6. Gates: `python3 "$BLOG_SCRIPT_DIR/blog_preflight.py" --draft "$D" --strict`. Strict delivery requires renderer support for the visual checks; if the renderer is unavailable, mark the output non-shippable instead of treating it as passed.
7. Loop: use `D/preflight-report.json` as the diagnostic input; each failed full gate run counts toward the cap of 3 (passing runs, `--gate N` without `--repair-attempt` and `--manual-check` runs do not). After ANY change to `S.md`, `S.html`, `S.pdf` or the hero, re-render, re-init the nonce and re-review; the gate fails if they were not. After the third failed full run the next one exits 2: after the third failure stop and return the reviewed Markdown with the packaging diagnostic.

## URL And Asset Safety

- Allow `http` and `https` only.
- Reject `javascript:`, `data:`, and `file:` URLs.
- Resolve DNS and reject loopback, private, link-local, multicast, and reserved IP ranges.
- Disable redirects or validate the final URL with the same rules.
- Use tight timeouts and response-size caps.
- Prefer official provider APIs and Openverse so license and creator metadata are preserved.
- Download assets locally and store attribution with the draft. Never hotlink an image in the delivered article.

## Completion Summary

```
## Blog Post Complete: [Title]

### Template Used
- [Template name] or "generic outline"

### Statistics
- [N] sourced statistics from tier 1-3 sources
- [N] unique sources cited

### Visual Elements
- Cover image: [local path, source, model ID or license]
- [N] inline images
- [N] SVG charts
- [N] YouTube video embeds

### Dual-Optimization Elements
- Summary box: included when requested
- Information gain markers: [N]
- Evidence-backed sections: [N]
- Internal links: [N] resolved

### Structure
- [N] H2 sections with answer-first formatting
- [N] FAQ items when warranted
- Word count: ~[N] words

### Fallbacks and skips
- [One line per sub-skill fallback or skipped step: what changed and why, or "none"]

### Optional Editorial Style Diagnostics
- Sentence-length variation: [descriptive observation]
- Configured style-list terms: [N found]
- Voice fit: [brief observation]
- These diagnostics do not infer authorship or affect Google/readiness scoring.

### Next Steps
- Request `authentic-blog analyze <file>` to verify quality score
- Generate VideoObject schema with `authentic-blog schema <file>` when videos are present
```

## Optional Platform Embedding Examples

Load these examples only when the draft uses images or charts.

#### 5i. Image Embedding

Images are local files in the draft folder with lowercase slug-style names.

Standard markdown:
```markdown
![Descriptive alt text, topic keywords naturally](diagram-core-web-vitals-thresholds.webp)
```

MDX (a plain markdown image works; use your framework's image component only when
the project already does):
```mdx
![Descriptive alt text, topic keywords naturally](diagram-core-web-vitals-thresholds.webp)
```

- Place images after H2 headings, before body text
- Space evenly throughout the post (not clustered)
- Alt text should be a full descriptive sentence

#### 5j. Chart Embedding

Standard markdown/HTML:
```html
<figure>
  <svg viewBox="0 0 560 380" ...>...</svg>
  <figcaption>Source: [Source Name], [Year]</figcaption>
</figure>
```

MDX format:
```mdx
<figure className="chart-container" style={{margin: '2.5rem 0', textAlign: 'center', padding: '1.5rem', borderRadius: '12px'}}>
  <svg viewBox="0 0 560 380" ...>...</svg>
</figure>
```

Give each chart a unique id (see `references/chart/chart-input-schema.md`) so
the `aria-labelledby` ids on a page never collide.
