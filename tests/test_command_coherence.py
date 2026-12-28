"""Migration and legacy routing fixture coverage."""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BLOG = ROOT / "skills/authentic-blog"

EXPECTED_CANONICAL_COMMANDS = {
    "write": "blog-write",
    "rewrite": "blog-rewrite",
    "analyze": "blog-analyze",
    "brief": "blog-brief",
    "calendar": "blog-calendar",
    "strategy": "blog-strategy",
    "outline": "blog-outline",
    "seo-check": "blog-seo-check",
    "schema": "blog-schema",
    "repurpose": "blog-repurpose",
    "geo": "blog-geo",
    "audit": "blog-audit",
    "image": "blog-image",
    "cannibalization": "blog-cannibalization",
    "factcheck": "blog-factcheck",
    "persona": "blog-persona",
    "taxonomy": "blog-taxonomy",
    "notebooklm": "blog-notebooklm",
    "audio": "blog-audio",
    "google": "blog-google",
    "cluster": "blog-cluster",
    "multilingual": "blog-multilingual",
    "translate": "blog-translate",
    "localize": "blog-localize",
    "locale-audit": "blog-locale-audit",
    "flow": "blog-flow",
    "brand": "blog-brand",
    "discourse": "blog-discourse",
    "style": "blog-style",
    "decay": "blog-decay",
}

REQUIRED_EVALUATED_ALIASES = {
    "update",
    "plan",
    "ideation",
    "voice-of-customer",
    "seo",
    "aeo",
    "health",
    "notebook",
    "narrate",
    "gsc",
    "topic-cluster",
    "international",
    "cultural-adaptation",
    "translation-audit",
    "find-leverage-optimize-win",
}


def test_all_legacy_skills_have_a_migration_destination() -> None:
    text = (ROOT / "docs/COMMANDS.md").read_text(encoding="utf-8")
    names = set(re.findall(r"`(blog(?:-[\w-]+)?)`", text))
    assert names == set(EXPECTED_CANONICAL_COMMANDS.values()) | {"blog", "blog-chart"}
    assert not list((ROOT / "skills").glob("blog*"))


def test_capability_catalog_matches_the_migration_map() -> None:
    paths = {path.name for path in (BLOG / "capabilities").glob("*.md")}
    skill = (BLOG / "SKILL.md").read_text(encoding="utf-8")
    docs = (ROOT / "docs/COMMANDS.md").read_text(encoding="utf-8")
    assert set(re.findall(r"\(capabilities/([\w-]+\.md)\)", skill)) == paths
    assert set(re.findall(r"/capabilities/([\w-]+\.md)\)", docs)) == paths


def test_chart_is_internal_and_capabilities_are_plain_references() -> None:
    docs = (ROOT / "docs/COMMANDS.md").read_text(encoding="utf-8")
    assert "chart.md) (internal chart helper)" in docs
    for path in (BLOG / "capabilities").glob("*.md"):
        assert not path.read_text(encoding="utf-8").startswith("---"), path


def test_routing_evaluations_cover_every_canonical_command_and_alias_family() -> None:
    evaluations = json.loads((ROOT / "tests" / "evaluations.json").read_text(encoding="utf-8"))
    evaluated = {
        match.group(1)
        for case in evaluations
        if (match := re.match(r"^/blog\s+([\w-]+)\b", case.get("query", "")))
    }
    assert set(EXPECTED_CANONICAL_COMMANDS) <= evaluated
    assert REQUIRED_EVALUATED_ALIASES <= evaluated


def test_routing_evaluations_include_near_miss_negatives_and_recovery() -> None:
    evaluations = json.loads((ROOT / "tests" / "evaluations.json").read_text(encoding="utf-8"))
    names = {case["name"] for case in evaluations}
    assert {
        "negative-blog-theme-debug",
        "negative-blog-parser-code",
        "negative-blog-definition",
        "missing-subcommand-recovery",
        "product-review-evidence-recovery",
    } <= names
