"""Regression tests for content currency, attribution, and fallback reporting."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BLOG = ROOT / "skills/authentic-blog"
REFS = BLOG / "references"


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def test_landscape_baseline_is_december_2026_spam_update() -> None:
    text = _read(REFS / "google-landscape-2026.md")
    assert "## December 2026 Baseline" in text
    assert "December 8 to December 9" in text
    assert "November 10 to November 24" in text
    assert "December 2026 core update" in text
    assert "Verified against Google-owned sources on 2026-12-15" in text
    assert "## Content Update and Pruning Lifecycle" in text
    assert "## November 2026 Baseline" not in text
    assert "## September 2026 Baseline" not in text
    assert "## August 2026 Baseline" not in text


def test_schema_stack_does_not_list_qapage_as_deprecated() -> None:
    text = _read(REFS / "schema-stack.md")
    instead = text.split("### What to Use Instead", 1)[1].split("---", 1)[0]
    table_rows = [line for line in instead.splitlines() if line.startswith("|")]
    assert not any(row.startswith("| QAPage") for row in table_rows)
    assert "| QAPage | Supported narrow use |" in text


def test_unsourced_statistics_are_gone() -> None:
    corpus = "\n".join(
        _read(p)
        for p in list(REFS.glob("*.md"))
        + [REFS / "drafting-reference.md"]
    )
    for banned in ("25.1%", "43.4%", "159%", "Stratabeat", "Animalz", "266%", "317%"):
        assert banned not in corpus, banned
    rules = _read(REFS / "content-rules.md")
    assert "124%" in rules and "one test site" in rules
    geo = _read(REFS / "geo-optimization.md")
    assert "AI Overviews" in geo and "107,352" in geo and "classic rankings" in geo


def test_case_study_template_marks_invented_metrics() -> None:
    text = _read(BLOG / "templates" / "case-study.md")
    assert text.count("ILLUSTRATIVE, REPLACE WITH REAL DATA") >= 6


def test_helpful_content_authorship_guidance_is_present() -> None:
    eeat = _read(REFS / "eeat-signals.md")
    assert "Authorship Integrity" in eeat
    assert "2026-10-05" in eeat and "deception" in eeat
    landscape = _read(REFS / "google-landscape-2026.md")
    assert "Helpful-content page update (2026-10-05)" in landscape
    assert "2026-09-16" in landscape and "2026-10-01" in landscape
    assert "2026-10-05" in _read(REFS / "quality-scoring.md")


def test_subject_led_patterns_are_described_and_referenced() -> None:
    slop = _read(REFS / "ai-slop-detection.md")
    assert "Subject-led sentence patterns" in slop
    assert "unproven" in slop
    for path in (
        ROOT / "skills/authentic-blog/roles/writer.md",
        ROOT / "skills/authentic-blog/roles/reviewer.md",
    ):
        assert "ubject-led sentence patterns" in _read(path), path


def test_sub_skill_fallbacks_are_reported_not_silent() -> None:
    write = _read(BLOG / "SKILL.md")
    assert "failed or skipped checks" in write
    assert len(write.encode("utf-8")) <= 6144
    assert "Falls back silently" not in write
    for name in ("blog-image", "blog-audio", "blog-notebooklm"):
        text = _read(BLOG / "capabilities" / f"{name.removeprefix('blog-')}.md")
        assert "return silently" not in text.lower(), name
        assert "one-line" in text, name
    assert "Fallbacks and skips" in _read(
        REFS / "delivery.md"
    )


def test_contributors_credit_reimplemented_upstream_prs() -> None:
    text = _read(ROOT / "docs" / "CONTRIBUTORS.md")
    for handle, pr in (
        ("andrewtpham", "83"),
        ("joachimBrindeau", "82"),
        ("imong8", "73"),
        ("Hi-2025-Be", "90"),
    ):
        assert handle in text
        assert f"/pull/{pr}" in text
