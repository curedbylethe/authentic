# Blog commands

Invoke the [Authentic Blog skill](../skills/authentic-blog/SKILL.md) and describe the task.
For example, ask for a technical article, a personal retrospective, or a search audit of
an existing article. Invoke the skill by name using your host’s skill picker.

Writing returns reviewed Markdown unless you explicitly request local publish packaging.
The capabilities below load only for a matching request. The blog engine also bundles
[content rules](../skills/authentic-blog/references/content-rules.md) and
[crawler guidance](../skills/authentic-blog/references/ai-crawler-guide.md).

## Migration map

| Original skill | Current destination |
| --- | --- |
| `blog`, `blog-write` | [Authentic Blog workflow](../skills/authentic-blog/SKILL.md) |
| `blog-brand`, `blog-persona`, `blog-style` | [Authentic Voice](../skills/authentic-voice/SKILL.md) |
| `blog-analyze` | [analyze](../skills/authentic-blog/capabilities/analyze.md) |
| `blog-audio` | [audio](../skills/authentic-blog/capabilities/audio.md) (Claude Code only, untested elsewhere) |
| `blog-audit` | [audit](../skills/authentic-blog/capabilities/audit.md) |
| `blog-brief` | [brief](../skills/authentic-blog/capabilities/brief.md) |
| `blog-calendar` | [calendar](../skills/authentic-blog/capabilities/calendar.md) |
| `blog-cannibalization` | [cannibalization](../skills/authentic-blog/capabilities/cannibalization.md) |
| `blog-chart` | [chart](../skills/authentic-blog/capabilities/chart.md) (internal chart helper) |
| `blog-cluster` | [cluster](../skills/authentic-blog/capabilities/cluster.md) |
| `blog-decay` | [decay](../skills/authentic-blog/capabilities/decay.md) |
| `blog-discourse` | [discourse](../skills/authentic-blog/capabilities/discourse.md) |
| `blog-factcheck` | [factcheck](../skills/authentic-blog/capabilities/factcheck.md) |
| `blog-flow` | [flow](../skills/authentic-blog/capabilities/flow.md) |
| `blog-geo` | [geo](../skills/authentic-blog/capabilities/geo.md) |
| `blog-google` | [google](../skills/authentic-blog/capabilities/google.md) (Claude Code only, untested elsewhere) |
| `blog-image` | [image](../skills/authentic-blog/capabilities/image.md) (Claude Code only, untested elsewhere) |
| `blog-locale-audit` | [locale-audit](../skills/authentic-blog/capabilities/locale-audit.md) |
| `blog-localize` | [localize](../skills/authentic-blog/capabilities/localize.md) |
| `blog-multilingual` | [multilingual](../skills/authentic-blog/capabilities/multilingual.md) |
| `blog-notebooklm` | [notebooklm](../skills/authentic-blog/capabilities/notebooklm.md) (Claude Code only, untested elsewhere) |
| `blog-outline` | [outline](../skills/authentic-blog/capabilities/outline.md) |
| `blog-repurpose` | [repurpose](../skills/authentic-blog/capabilities/repurpose.md), with Reddit and Threads handled by [Authentic Social](../skills/authentic-social/SKILL.md) |
| `blog-rewrite` | [rewrite](../skills/authentic-blog/capabilities/rewrite.md), with general revisions handled by [Authentic Rewrite](../skills/authentic-rewrite/SKILL.md) |
| `blog-schema` | [schema](../skills/authentic-blog/capabilities/schema.md) |
| `blog-seo-check` | [seo-check](../skills/authentic-blog/capabilities/seo-check.md) |
| `blog-strategy` | [strategy](../skills/authentic-blog/capabilities/strategy.md) |
| `blog-taxonomy` | [taxonomy](../skills/authentic-blog/capabilities/taxonomy.md) |
| `blog-translate` | [translate](../skills/authentic-blog/capabilities/translate.md) |
