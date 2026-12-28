# Migrate to Authentic

Install the full skill set using the [installation guide](INSTALLATION.md). Disable the old installation or remove its skill directories using the old installation's own instructions. Keep a backup of your writing and voice files. The nine public skills share guides and helpers, so keep their folder layout when installing manually.

The table covers the original `/blog` router and its aliases. Use the skill invocation for your runtime from the [README](../README.md), followed by an ordinary request for the named operation.

## Original commands

| Original subcommand and aliases | New skill and request |
| --- | --- |
| `write` | `authentic-blog` for an article draft. Ask explicitly for `publish` to add packaging. |
| `rewrite`, `update` | `authentic-rewrite` for editorial revision, or `authentic-blog` for article-specific search or source freshness work. |
| `analyze` | `authentic-blog` for the article scorecard or `authentic-review` for general editorial assessment. |
| `brief` | `authentic-blog` for a content brief. |
| `calendar`, `plan` | `authentic-blog` for an editorial calendar. |
| `strategy`, `ideation` | `authentic-blog` for a content strategy or topic ideas. |
| `outline` | `authentic-blog` for an article outline. |
| `seo-check`, `seo` | `authentic-blog` for an article SEO check. |
| `schema` | `authentic-blog` for structured data for an article. |
| `repurpose` | `authentic-social` for Reddit or Threads. Use `authentic-blog` for other retained repurposing formats, including newsletters. |
| `geo`, `aeo`, `citation` | `authentic-blog` for an AI citation audit. |
| `audit`, `health` | `authentic-blog` for a site content audit. |
| `cannibalization` | `authentic-blog` for topic or query overlap analysis. |
| `factcheck` | `authentic-blog` for article claim verification. |
| `image` | `authentic-blog` for image setup, generation, or editing through the optional integration. |
| `persona` | `authentic-voice` to inspect or approve scoped voice preferences. |
| `brand` | `authentic-voice` to review terminology and project or author preferences. |
| `discourse`, `voice-of-customer`, `social-listening`, `trend-research` | `authentic-blog` for public discourse research. |
| `taxonomy` | `authentic-blog` to sync, audit, or suggest content categories and tags. |
| `notebooklm`, `notebook`, `query-notebook` | `authentic-blog` for the optional notebook integration. |
| `audio`, `narrate`, `tts` | `authentic-blog` for narration through the optional integration. |
| `google`, `gsc`, `psi`, `pagespeed`, `crux`, `cwv` | `authentic-blog` for the optional Google integration. |
| `cluster`, `topic-cluster`, `pillar`, `hub-and-spoke` | `authentic-blog` for cluster planning or execution. |
| `multilingual`, `international` | `authentic-blog` for a multilingual article workflow. |
| `translate` | `authentic-blog` for article translation. |
| `localize`, `cultural-adaptation` | `authentic-blog` to adapt an article to a locale. |
| `locale-audit`, `translation-audit` | `authentic-blog` to audit multilingual content. |
| `flow`, `find-leverage-optimize-win` | `authentic-blog` for FLOW operations. |
| `style learn` | `authentic-voice` to examine author-supplied writing and propose rules for approval. |
| `decay` | `authentic-blog` to compare performance exports for content decay. |

The old `/blog` router and standalone `blog-*` commands are retired. Chart generation was internal and remains a blog capability. Image, audio, Google, and NotebookLM are Claude Code integrations and are unverified elsewhere. Article drafting defaults to Markdown, with publishing checks available on request.

## Bring over voice and brand notes

1. Keep a copy of the old `BRAND.md`, `VOICE.md`, persona profiles, and learned style files you want to reuse.
2. Name each file explicitly in a request to `authentic-voice`. Ask it to propose individual rules and terms and identify where they belong. Project vocabulary belongs with project preferences. An author rule can apply across projects or be limited by genre, platform, or audience.
3. Review the proposals and explicitly approve the ones you want. Author rules belong in `~/.authentic/profile.md` and project rules in `.authentic/profile.md` under the project. See the [memory contract](../skills/authentic/core/memory.md) for the approved record format and controls.

Legacy files serve as examples for this migration. Approval is required before any proposed rule affects a draft.
