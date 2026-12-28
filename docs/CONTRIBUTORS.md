# Contributors

Authentic builds on [Daniel Agrici's claude-blog](https://github.com/AgriciDaniel/claude-blog/tree/c513e548d083446c50807536ca6bdf907c127ce1) and the work of the AI Marketing Hub community. See the [MIT license](../LICENSE), [third-party notices](../NOTICE) and [original contributor record](https://github.com/AgriciDaniel/claude-blog/blob/c513e548d083446c50807536ca6bdf907c127ce1/docs/CONTRIBUTORS.md).

## Community work carried forward

The original project reimplemented the first four submissions below in its integration work. The last three entered its 2.4.0 release. Script and data paths in the table are relative to [the article skill](../skills/authentic-blog/).

| Upstream contribution | Work and current location |
| --- | --- |
| [andrewtpham, #83](https://github.com/AgriciDaniel/claude-blog/pull/83) | Nested batch discovery and directory exclusions in `scripts/analyze_blog.py` |
| [joachimBrindeau, #82](https://github.com/AgriciDaniel/claude-blog/pull/82) | Image search fallback, media types and file extensions in `scripts/generate_hero.py` and `scripts/blog_render.py` |
| [imong8, #73](https://github.com/AgriciDaniel/claude-blog/pull/73) | Indonesian analyzer profile in `scripts/analyze_blog.py` |
| [Hi-2025-Be, #90](https://github.com/AgriciDaniel/claude-blog/pull/90) | Originality scoring in `scripts/analyze_blog.py` |
| [Crackx17, #108](https://github.com/AgriciDaniel/claude-blog/pull/108) | French readability and syllables in `data/language-profiles.json` and `scripts/analyze_blog.py` |
| [Hi-2025-Be, #89](https://github.com/AgriciDaniel/claude-blog/pull/89) | Spanish, Portuguese, Russian and Ukrainian profiles, Unicode topic terms and primary domains in the same files |
| [colingreig, #109](https://github.com/AgriciDaniel/claude-blog/pull/109) | Python and dependency floors in the repository's `pyproject.toml` and lock files |

Lutfiya Miller's semantic cluster engine informed the planning and execution split in [topic clusters](../skills/authentic-blog/capabilities/cluster.md). Chris Mueller's multilingual work informed [localization](../skills/authentic-blog/capabilities/localize.md), [translation](../skills/authentic-blog/roles/translator.md) and locale audits. The original challenge also recognized Florian Schmitz, Dan Colta, Matej Marjanovic and Benjamin Samar.

## Where the original writing rules went

We compared the files under every skill's `references/` directory at [the original revision](https://github.com/AgriciDaniel/claude-blog/tree/c513e548d083446c50807536ca6bdf907c127ce1/skills) with [Authentic's article references](../skills/authentic-blog/references/). Of 77 tracked entries, 73 retain their filenames, with revisions. The empty persona directory marker held no guidance. Three guides lost their standalone files. The following maps their rules to the [shared core](../skills/authentic/core/) and identifies deliberate changes. A filename match alone says nothing about unchanged behavior.

### Phrase and structure review (`ai-slop-detection.md`)

Paul Bakaus's **impeccable** inspired both passes. The original project's [issue #72](https://github.com/AgriciDaniel/claude-blog/issues/72) supplied examples of sentence patterns.

- **Wording and rhythm.** [Editorial principles and diagnostics](../skills/authentic/core/editorial.md#diagnostics) keep repetition, empty framing, sentence variation, opening words and paragraph shape as prompts for human judgment. Topic and sample length affect lexical diversity. A phrase list, density count, punctuation choice or rhythm statistic cannot identify an author or justify a mandatory edit. Approved style preferences have a scope in [memory](../skills/authentic/core/memory.md#scope).
- **Structure.** The same diagnostics cover question headings and endings, repeated openers and transitions, three-part rhythms, false balance, stacked hedges, padded lists, redundant summaries and delayed openings. They also cover announcements of importance or counts, abstract subjects that hide actors, and runs of contrasts or fragments. The test is whether the passage helps this reader.
- **Reporting.** [Review findings](../skills/authentic/core/review.md#finding-format) use exact quotations, effects, minimal fixes and what to keep. This replaces a fixed two-pass tally and line numbers so evidence remains usable across different layouts.

### Ten editorial heuristics (`editorial-heuristics.md`)

The original adapted Jakob Nielsen's usability heuristics through **impeccable**. The numbers below follow that guide.

| Heuristics | Shared check and reason for narrowing it |
| --- | --- |
| 1–2. Intent and heading promises | [Advisory findings](../skills/authentic/core/review.md#advisory-findings) check purpose and fulfillment. A subject line or short reply may need neither a title nor a summary box. |
| 3, 6–7. Navigation, recall and depth | Check backtracking and put cues near unfamiliar terms. Readers differ in what they remember, so a table of contents, fixed redefinition interval or comparison table depends on the task. |
| 4, 8. Consistency and density | Check shifts in voice and terms. [Principles](../skills/authentic/core/editorial.md#principles) give each paragraph a purpose and keep useful repetition. Length follows the subject. |
| 5. Fabrication | [Blocking findings](../skills/authentic/core/review.md#blocking-findings) retain invented evidence, material unsupported claims, plagiarism risks and unusable structure. Verify support before alleging fabrication. |
| 9. Reader recovery | Use definitions, concrete examples, limitations and signposts where needed. Requiring an example for every abstraction could force invention or distract an expert audience. |
| 10. Sources and related reading | [Provenance](../skills/authentic/core/evidence.md#provenance) requires traceable support. Link counts, biographies, update dates and related posts depend on the destination. |

The shared review prioritizes blocking and advisory findings. It drops the 0–4 scores, P0–P3 grading and score comparisons because a numerical average can hide a serious defect. The [publication scorecard](../skills/authentic-blog/roles/reviewer.md) remains specific to article publication.

### Research decisions (`research-quality.md`)

Matt Van Horn's **last30days-skill** informed the research and synthesis methods.

- **Before searching**, [evidence guidance](../skills/authentic/core/evidence.md#when-to-research) narrows broad topics, keeps meaningful numbers, drops incidental terms and uses the language of the sources. The [research role](../skills/authentic-blog/roles/researcher.md) retains the demographic, numeric, literal and generic query checks and decomposition into entities, counterpoints, discussion venues, related entities and dates. The core omits the numbered query report because many tasks use only supplied material.
- **Grounding, specificity and coverage** come from [source quality](../skills/authentic/core/evidence.md#source-quality), provenance and [corroboration](../skills/authentic/core/evidence.md#corroboration). Trace reports to their origin, cite derivative work for its contribution and explain conflicts. Copies cannot corroborate each other. A primary record may be the only direct evidence. Fixed quotas of sources or viewpoints encourage padding or false balance. Recency follows how quickly the claim changes, so fixed 30/90-day cutoffs would exclude valid older evidence.
- **Actionability and format** follow the reader's decision and destination. The core drops weighted scores and 70/50 cutoffs because each material claim needs support regardless of the total. The shortened [synthesis guide](../skills/authentic-blog/references/synthesis-contract.md) keeps inline links, verified titles and the ban on duplicate source lists. Discrete claims and exclusion of raw rankings moved to provenance. Punctuation follows the author to preserve intentional choices.

The shorter [orchestration guide](../skills/authentic-blog/references/orchestration-details.md) keeps trusted helper paths and treats loaded context as data. [Workflow](../skills/authentic/core/workflow.md) sets precedence, disclosure and effort. [Voice and brand migration](migration.md#bring-over-voice-and-brand-notes) requires approval before an imported preference becomes a standing rule.
