# Citation format for blog research synthesis

Follow the shared evidence core’s [Provenance](../../authentic/core/evidence.md#provenance)
and [Claim labels](../../authentic/core/evidence.md#claim-labels) and the
editorial core’s [Principles](../../authentic/core/editorial.md#principles).
Keep exact punctuation in quoted sources and source titles. The rules below
cover citation format in the blog and its supporting briefs.

## LAW 1: No duplicate trailing "Sources" block when citations are already inline

If your research synthesis has inline citations as `[name](url)`, do NOT add a
trailing `## Sources` or `## References` block that repeats the same URLs. The
inline citations are the reader-facing source list. A duplicate trailing block is
unsynthesized and reads as filler.

**Exception**: a final `## Further Reading` block with 3 to 5 curated next-step
links (different from the inline citations) is allowed when the synthesis
explicitly wants to point the reader to deeper resources beyond what was
synthesized. Publishable blog drafts may also include compact retrieval notes
when they help identify a changeable or undated source or materially affect its
interpretation, as long as they do not duplicate inline citations as a raw
source dump.

**Before emitting**, scan the last 15 lines of your synthesis. If you see "Sources:" / "References:" / "Citations:" followed by a bulleted list of URLs that are also cited inline above, delete the block.

---

## LAW 2: No invented titles for unverified sources

Never cite a source with a title you did not see in the source itself. If the SERP snippet says "BrightEdge: AI Overviews appear on 47% of queries (2026 study)," do not cite it as `[BrightEdge Q3 AI Search Report](url)`. Use the actual visible title.

**Why**: invented titles are the most common synthesis hallucination. They look plausible and are usually wrong. A reader who clicks through finds a different title and loses trust in the entire piece.

**Verify** every `[title](url)` citation in your synthesis by asking: did I see this title in the source data? If no, replace with what was actually visible, or rephrase to not require the title.

---

## LAW 5: Every citation is an inline markdown link `[name](url)`

In synthesis prose, every cited @handle, subreddit, publication, YouTube channel, person, or organization is wrapped as `[name](url)` at first mention. Never:
- A raw URL string: `per https://www.example.com/path/...`
- A plain name when a URL is available: `per Rolling Stone`
- A broken empty link: `per [Rolling Stone]()`

**Good examples**:
- `per [Rolling Stone](https://www.rollingstone.com/...)`
- `per [@username](https://x.com/username)`
- `[r/subname](https://reddit.com/r/subname)`

**Fallback** (URL genuinely missing in source data): plain text for that one citation only.

**Count check**: count `[name](url)` patterns in your synthesis. If zero, and the source data has URLs, regenerate with inline links added.

---

## Attribution

Citation rules adapted from the VOICE CONTRACT in
[last30days-skill v3.2.1](https://github.com/mvanhorn/last30days-skill)
(Matt Van Horn, MIT).
