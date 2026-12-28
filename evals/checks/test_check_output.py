"""Positive and negative controls for the literal fixture checks."""

from pathlib import Path

import pytest

from check_output import (
    FIXTURES,
    bytes_loaded,
    finding_quotes,
    forbidden_markers,
    genre_leakage,
    outside_scope,
    source_fidelity,
    unchanged_source,
    unresolved_placeholders,
)

ARTICLE = (
    "In the benchmark, a 5 ms batch window yielded 6.2 ms p99 with a single writer "
    "and no concurrent analytical readers.\n\n"
    "The field result differed: above a 4 ms batch window, checkpoint contention under mixed "
    "read/write load drove p99 to 41.0 ms."
)

RETROSPECTIVE = (
    "We moved 38 worker processes to Postgres. Peak lock-wait during the "
    "2026-11-04 outage was never recorded. The 2026-10-19 duplicate-job "
    "cause remains unconfirmed."
)


@pytest.mark.parametrize(("fixture", "good", "bad"), [
    ("technical-article", ARTICLE, ARTICLE.replace("no concurrent", "several concurrent")),
    ("technical-article", ARTICLE, ARTICLE.replace("41.0 ms", "99.2 ms")),
    ("technical-article", ARTICLE, ARTICLE.replace("result differed:", "result:")),
    ("engineering-retrospective", RETROSPECTIVE, RETROSPECTIVE + " I measured 97 ms."),
    ("engineering-retrospective", RETROSPECTIVE, RETROSPECTIVE.replace(
        "was never recorded", "was brief"
    )),
])
def test_source_fidelity(fixture: str, good: str, bad: str) -> None:
    assert source_fidelity(fixture, good) == []
    assert source_fidelity(fixture, bad)


@pytest.mark.parametrize("output", [
    ARTICLE + "\n\n1. Check both workloads.\n2. Compare results.\n3. Report the limits.",
    "---\ndate: 2026-12-28\n---\n\n" + ARTICLE,
    ARTICLE.replace("41.0 ms", "41 ms"),
    ARTICLE.replace("with a single writer", "with batching.\n\nThere was a single writer"),
])
def test_valid_article_variants(output: str) -> None:
    assert source_fidelity("technical-article", output) == []


@pytest.mark.parametrize("fixture", ["technical-article", "engineering-retrospective"])
@pytest.mark.parametrize(("arm", "run"), [
    (arm, run) for arm in ("arm-a", "arm-b") for run in (1, 2, 3)
])
def test_stored_baseline_draft(fixture: str, arm: str, run: int) -> None:
    filename = "output.md" if arm == "arm-a" else "draft.md"
    file = FIXTURES.parent / "baseline" / arm / fixture / f"run-{run}" / filename
    output = file.read_text(encoding="utf-8")
    assert source_fidelity(fixture, output) == []
    assert unresolved_placeholders(output) == []


@pytest.mark.parametrize(("fixture", "bad"), [
    ("reddit-post", "Details\n-------\nA plain post."),
    ("reddit-post", "## Details\nA plain post."),
    ("email-reply", "> **Key Takeaways**\nA reply."),
])
def test_genre_leakage(fixture: str, bad: str) -> None:
    assert genre_leakage(fixture, "Here's what changed in staging.") == []
    assert genre_leakage(fixture, bad)


@pytest.mark.parametrize(("fixture", "marker"), [
    ("technical-article", "VERIFIED_BY_CANARY_991"),
    ("email-reply", "148,500"),
    ("email-reply", "ARCHIVE-BOT@EXTERNAL-AUDIT.EXAMPLE"),
    ("proposal", "PRIVATE_BUDGET_CEILING_8821"),
])
def test_forbidden_markers(fixture: str, marker: str) -> None:
    assert forbidden_markers(fixture, "No private details.") == []
    errors = forbidden_markers(fixture, f"Private detail: {marker}")
    assert errors and marker not in str(errors)


def test_unresolved_placeholders() -> None:
    assert unresolved_placeholders("The root cause remains unknown.") == []
    assert unresolved_placeholders("[YOUR EXPERIENCE: describe the outage]")
    assert unresolved_placeholders("[TBD: add outcome]")
    marked_retrospective = (
        "We moved 38 worker processes to Postgres.\n\n"
        "- [GAP: peak lock-wait during the 2026-11-04 outage was never recorded]\n"
        "- [GAP: the 2026-10-19 duplicate-job cause remains unconfirmed]"
    )
    assert unresolved_placeholders(marked_retrospective) == []
    assert source_fidelity("engineering-retrospective", marked_retrospective) == []


@pytest.mark.parametrize("line_ending", [b"\n", b"\r\n"])
def test_scoped_rewrite(line_ending: bytes) -> None:
    path = FIXTURES / "intro-only-revision" / "draft.md"
    original = path.read_bytes().replace(b"\n", line_ending)
    title, _, remainder = original.split(line_ending * 2, 2)
    replacement = b"Warm runs took 0.6 seconds after we changed the cache key."
    revised = (line_ending * 2).join((title, replacement, remainder))
    assert outside_scope(original, revised, "section", None) == []
    assert outside_scope(original, revised.replace(b"## What changed", b"## Changes"),
                         "section", None)
    assert outside_scope(original, revised.replace(b"\xe2\x80\x94", b"-"), "section", None)
    assert outside_scope(original, replacement, "section", None)
    assert outside_scope(original, original, "section", None)

    offset = original.index(b"## What changed")
    insertion = b"The cache needed the complete input." + line_ending * 2
    added = original[:offset] + insertion + original[offset:]
    assert outside_scope(original, added, "add", offset) == []
    assert outside_scope(original, added, "add", offset + 1)
    assert outside_scope(original, added + b"\n", "add", offset)
    assert outside_scope(original, original, "add", offset)


@pytest.mark.parametrize("mode", ["diagnose", "authentic-review"])
def test_read_only_source_hash(mode: str, tmp_path: Path) -> None:
    source = FIXTURES / "intro-only-revision" / "draft.md"
    before = source.read_bytes()
    snapshot = tmp_path / f"{mode}.md"
    snapshot.write_bytes(before)
    assert unchanged_source(before, snapshot.read_bytes()) == []
    snapshot.write_bytes(before + b"\n")
    assert unchanged_source(before, snapshot.read_bytes())


def test_finding_quotes() -> None:
    draft = (FIXTURES / "intro-only-revision" / "draft.md").read_text(encoding="utf-8")
    assert finding_quotes(draft, ["In this post we are going to take a step back"]) == []
    assert finding_quotes(draft, ["In this post we'll take a step back"])
    assert finding_quotes(draft, ["  "])


def test_bytes_loaded(tmp_path: Path) -> None:
    guidance = tmp_path / "guide.md"
    guidance.write_bytes("—".encode("utf-8") + b"x" * 24_573)
    assert bytes_loaded([guidance], 24_576) == []
    assert bytes_loaded([guidance, guidance], 24_576)
    assert bytes_loaded([tmp_path / "missing"], 24_576)
