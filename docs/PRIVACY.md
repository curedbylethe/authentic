# Privacy Policy

Authentic runs as local skill files and helper scripts. Your host sends prompts
and selected context to its configured model provider. Provider retention and
training policies depend on your account and settings.

NotebookLM authentication can store browser cookies and session state locally.
Other optional helpers may store credentials or output in the runtime locations
described by their capability.

## Third-Party Services

When you explicitly invoke certain commands, optional helpers may interact with external services **on your behalf and under your control**:

| Feature | Service | When |
|---------|---------|------|
| AI image generation | Google Gemini API (direct API via `skills/authentic-blog/scripts/generate_hero.py --allow-paid`, or optional MCP) | When requested by `authentic-blog image` or explicit publish packaging with your API key and explicit `--allow-paid` consent |
| Audio narration | Google Gemini TTS API | Only when you run `authentic-blog audio` and have configured your own API key |
| Web research and fetching | Search engines, public web pages | Used by most commands for research, SERP analysis, link verification, and source checking (`authentic-blog write`, `authentic-blog rewrite`, `authentic-blog analyze`, `authentic-blog brief`, `authentic-blog outline`, `authentic-blog strategy`, `authentic-blog seo-check`, `authentic-blog factcheck`, `authentic-blog geo`, `authentic-blog calendar`, `authentic-blog cannibalization`) |
| SERP and keyword data | DataForSEO API (provider pricing applies) | Only when you run `authentic-blog cannibalization --api` with your own DataForSEO credentials. Local mode (default) requires no API |
| CMS taxonomy sync | WordPress, Shopify, Ghost, Strapi, Sanity APIs | Only when you run `authentic-blog taxonomy` with your own CMS credentials |
| NotebookLM research | Google NotebookLM | Only when you run `authentic-blog notebooklm` with your own configuration |
| Google API data | Google PageSpeed Insights, CrUX, Search Console, GA4, YouTube Data API, Cloud NLP, Keyword Planner | Only when you run `authentic-blog google` commands and have configured your own API credentials at `~/.config/claude-seo/google-api.json` |

Credentials may be stored in environment variables, private configuration files, OAuth token files, or NotebookLM browser state. Authenticated helpers send credentials to their configured provider. Keep credentials out of prompts, generated content, logs, and tracked files; review host and MCP configuration before handling private data.

## Data Residency

Delivery artifacts are saved to the local filesystem. Content used for model generation, browser research, or API requests is also processed by the selected providers; local artifact storage does not establish local-only processing.

## Project context

These optional project files can inform a task when available through the shared context loader. Their contents can enter model context when the host reads them. Follow the [private-source rules](../skills/authentic/core/workflow.md#private-sources-and-correspondence) before disclosing details.

| File | Created by | Purpose | Privacy note |
|---|---|---|---|
| `BRAND.md` | Author-provided | Audience, positioning, editorial rules, taboo phrases, competitor differentiation | May contain confidential positioning. Add to `.gitignore` if your repo is public and the brand context is non-public. |
| `VOICE.md` | Author-provided | Tone fingerprint, lexical rules, headline patterns | May identify personal preferences or publication plans. |
| `DISCOURSE.md` | `authentic-blog discourse <topic>` | Cross-platform discourse research brief for a topic | The brief is stored locally and can enter model context. The script that produces this file (`skills/authentic-blog/scripts/discourse_research.py`) reads pre-gathered SERP results from a temp file you specify and emits the brief. No network calls in the script itself. |

If any of these files contain confidential information (competitor positioning, internal product strategy, customer-discourse research on private topics), add them to `.gitignore` before committing.

## Contact

For privacy questions, open an issue at: https://github.com/curedbylethe/authentic/issues

## Last Updated

2026-10-07
