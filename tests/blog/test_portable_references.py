"""Regressions for portable blog capability and editorial instructions."""

import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
BLOG = ROOT / "skills/authentic-blog"


def test_package_keeps_deliberate_dashes():
    ban = re.compile(
        r"(?:\b(?:no|never use|do not use|avoid|ban)\s+(?:the\s+)?(?:em|en)[ -]dashes?"
        r"|(?:em|en)[ -]dashes?[^\n]*\bany density\b)",
        re.IGNORECASE,
    )
    for path in BLOG.rglob("*.md"):
        assert not ban.search(path.read_text(encoding="utf-8")), path


def test_shared_diagnostics_replace_the_legacy_pattern_list():
    assert not (BLOG / "references/ai-slop-detection.md").exists()
    for relative in (
        "capabilities/analyze.md", "capabilities/rewrite.md",
        "roles/reviewer.md", "roles/writer.md",
    ):
        text = (BLOG / relative).read_text(encoding="utf-8")
        assert "../authentic/core/editorial.md#diagnostics" in text


def test_capability_prose_does_not_invoke_retired_skills_or_agents():
    migration = (ROOT / "docs/COMMANDS.md").read_text(encoding="utf-8")
    names = set(re.findall(r"`(blog-[\w-]+)`", migration))
    names.update({"blog-" + path.stem for path in (BLOG / "roles").glob("*.md")})
    retired = re.compile(r"(?<![\w-])(?:" + "|".join(sorted(names)) + r")(?![\w-])")
    for path in BLOG.rglob("*.md"):
        text = path.read_text(encoding="utf-8").replace('class="blog-chart"', "")
        assert not (match := retired.search(text)), (path, match.group() if match else "")


def test_researcher_uses_shared_source_quality_and_corroboration():
    role = (BLOG / "roles/researcher.md").read_text(encoding="utf-8")
    assert "../authentic/core/evidence.md#source-quality" in role
    assert "../authentic/core/evidence.md#corroboration" in role
    assert "5-dimension rubric" not in role
    assert "scoring below" not in role


def test_locale_profile_uses_an_author_selected_project_path():
    reference = (BLOG / "references/translate/cultural-adaptation.md").read_text(encoding="utf-8")
    assert ".claude/blog-locale-profiles" not in reference
    assert "author chooses" in reference


def test_publication_review_uses_shared_blocking_criteria():
    role = (BLOG / "roles/reviewer.md").read_text(encoding="utf-8")
    assert "editorial-heuristics.md" not in role
    assert "../authentic/core/review.md#blocking-findings" in role
