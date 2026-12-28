"""Tests for the standalone author sample profiler."""

import importlib.util
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "skills" / "authentic" / "scripts" / "style_learn.py"

_SPEC = importlib.util.spec_from_file_location("authentic_style_learn", SCRIPT)
assert _SPEC and _SPEC.loader
style_learn = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(style_learn)


def _post(title: str, body: str) -> str:
    return f"""---
title: {title}
author: Test Author
---

# {title}

{body}
"""


def _write_posts(tmp_path, count=5):
    posts = []
    bodies = [
        """## What changed?

We tested search intent mapping with three content teams. The content strategy became easier to review because each brief named the reader job. However, the team still kept examples short.

## How did the workflow hold up?

I found that content strategy reviews moved faster when writers used direct claims. The report was written after the final review.""",
        """## Why does structure matter?

Our team measured content strategy changes across several product pages. Therefore, we now open sections with the answer before adding details.

## What should writers copy?

We use practical examples, clear nouns, and enough context for a busy editor.""",
        """## What did the samples show?

I noticed that search intent mapping reduced vague introductions. The best drafts used content strategy language that sounded specific and grounded.

## How should teams adapt?

They should keep the first paragraph focused and add examples only when the reader needs proof.""",
        """## Where does voice appear?

We built a small review checklist for content strategy quality. It asks whether a sentence makes a useful claim or only fills space.

## What should the editor preserve?

Preserve the direct opening, the practical example, and the calm explanation.""",
        """## Can the profile guide future drafts?

Our team found that search intent mapping makes content strategy easier to teach. Moreover, it helps reviewers explain why a paragraph works.

## What should be avoided?

Avoid abstract promises when a concrete example would help the reader decide.""",
    ]
    for index in range(count):
        path = tmp_path / f"post-{index}.md"
        path.write_text(_post(f"Sample {index}", bodies[index % len(bodies)]), encoding="utf-8")
        posts.append(path)
    return posts


def test_learn_style_from_directory_includes_required_fields(tmp_path):
    _write_posts(tmp_path, count=5)

    profile = style_learn.learn_style([tmp_path], min_posts=5)

    assert profile["sample"]["post_count"] == 5
    assert profile["sample"]["warnings"] == []
    assert profile["sentence_length"]["mean_words"] > 0
    assert profile["sentence_length"]["median_words"] > 0
    assert "burstiness_variance" in profile["sentence_length"]
    assert profile["vocabulary"]["ttr"] > 0
    assert "first_person_per_1k_words" in profile["rates"]
    assert profile["paragraph_lengths"]["paragraph_count"] > 0
    assert "tone_descriptors" not in profile


def test_warns_but_does_not_crash_below_minimum(tmp_path):
    paths = _write_posts(tmp_path, count=2)

    profile = style_learn.learn_style(paths, min_posts=5)

    assert profile["sample"]["post_count"] == 2
    assert profile["sample"]["warnings"] == [
        "Only 2 sample(s) supplied. Recommended minimum is 5."
    ]


def test_signature_phrases_are_deterministic(tmp_path):
    _write_posts(tmp_path, count=5)

    first = style_learn.learn_style([tmp_path], min_posts=5)
    second = style_learn.learn_style([tmp_path], min_posts=5)
    phrases = [item["phrase"] for item in first["signature_phrases"]]

    assert first["signature_phrases"] == second["signature_phrases"]
    assert "content strategy" in phrases
    assert "the content" not in phrases


def test_unicode_corpus_produces_vocabulary_metrics(tmp_path):
    body = """## Что изменилось?

Мы проверили стратегия контента на нескольких страницах. Стратегия контента стала понятнее для редакторов.

## Как команда использует профиль?

Команда пишет короткие выводы и сохраняет спокойный тон в каждом разделе.
"""
    path = tmp_path / "unicode.md"
    path.write_text(_post("Кириллический пример", body), encoding="utf-8")

    (tmp_path / "another.md").write_text("Стратегия контента помогает авторам.", encoding="utf-8")
    profile = style_learn.learn_style([tmp_path], min_posts=2)

    assert profile["vocabulary"]["total_words"] > 0
    assert profile["vocabulary"]["unique_words"] > 0
    assert any("стратегия" in item["phrase"] for item in profile["signature_phrases"])


def test_empty_corpus_warns_without_proposing_a_rule(tmp_path):
    for index in range(2):
        path = tmp_path / f"empty-{index}.md"
        path.write_text("---\ntitle: Empty\n---\n\n", encoding="utf-8")

    profile = style_learn.learn_style([tmp_path], min_posts=2)

    assert profile["vocabulary"]["total_words"] == 0
    assert profile["proposals"] == []
    assert profile["sample"]["warnings"] == [
        "No analyzable words found in the sample corpus."
    ]


def test_markdown_render_is_a_review_report(tmp_path):
    _write_posts(tmp_path, count=5)
    profile = style_learn.learn_style([tmp_path], min_posts=5)

    markdown = style_learn.render_markdown(profile)

    assert "## Sample Style Observations" in markdown
    assert "Sentence length" in markdown
    assert "Signature Phrases" in markdown
    assert "Author approval is required" in markdown


def test_cli_writes_json_profile(tmp_path):
    _write_posts(tmp_path, count=5)
    output = tmp_path / "voice.json"

    exit_code = style_learn.main([str(tmp_path), "--output", str(output)])

    assert exit_code == 0
    data = json.loads(output.read_text(encoding="utf-8"))
    assert data["sample"]["post_count"] == 5
    assert "punctuation" in data
    assert "tone_descriptors" not in data


def test_cli_writes_markdown_profile_and_warns(tmp_path, capsys):
    paths = _write_posts(tmp_path, count=2)
    output = tmp_path / "VOICE.md"

    exit_code = style_learn.main([
        str(paths[0]),
        str(paths[1]),
        "--min",
        "5",
        "--format",
        "markdown",
        "--output",
        str(output),
    ])

    captured = capsys.readouterr()

    assert exit_code == 0
    assert "Warning: Only 2 sample(s) supplied. Recommended minimum is 5." in captured.err
    assert "## Sample Style Observations" in output.read_text(encoding="utf-8")


def test_signature_phrase_requires_three_uses_in_at_least_two_samples(tmp_path):
    first = tmp_path / "first.md"
    second = tmp_path / "second.md"
    first.write_text("Queue workers. Queue workers. Queue workers. Cache hits.", encoding="utf-8")
    second.write_text("Cache hits. Ordinary sentences.", encoding="utf-8")

    assert style_learn.learn_style([first, second])["signature_phrases"] == []

    second.write_text("Cache hits. Queue workers.", encoding="utf-8")
    assert style_learn.learn_style([first, second])["signature_phrases"] == [
        {"phrase": "queue workers", "count": 4, "samples": 2, "ngram_size": 2},
    ]


def test_punctuation_and_proposals_in_isolated_cli(tmp_path):
    script = tmp_path / SCRIPT.name
    shutil.copyfile(SCRIPT, script)
    sample = tmp_path / "sample.md"
    sample.write_text(
        "---\nOrigin: author\nTitle: Metadata—discarded\n---\n"
        "A range: 1–3; short-lived (usually)—and intentional.\n"
        "\n> Someone else's punctuation—discarded.\n",
        encoding="utf-8",
    )
    result = subprocess.run(
        [sys.executable, "-I", str(script), "--min", "1", str(sample)],
        cwd=tmp_path, capture_output=True, text=True, check=True,
    )
    report = json.loads(result.stdout)
    assert report["punctuation"] == {
        "em_dash": 1, "en_dash": 1, "hyphen": 1, "semicolon": 1, "colon": 1, "parentheses": 2,
    }
    assert len(report["proposals"]) == 1
    assert "em dashes" in report["proposals"][0]["suggestion"]


@pytest.mark.parametrize("header", ["Origin: agent\n", "---\norigin: 'mixed' # comment\n---\n"])
def test_non_author_samples_are_refused(tmp_path, capsys, header):
    source = tmp_path / "sample.md"
    source.write_text(f"{header}\nPrivate input—must be excluded.", encoding="utf-8")
    output = tmp_path / "report.json"

    assert style_learn.main([str(source), "--output", str(output)]) == 1
    captured = capsys.readouterr()
    assert "only Origin: author samples can be analyzed" in captured.err
    assert "Private input" not in (captured.err + captured.out)
    assert not output.exists()


def test_profiler_will_not_overwrite_an_approved_profile(tmp_path):
    source = tmp_path / "author.md"
    source.write_text("One statement—here.", encoding="utf-8")
    memory = tmp_path / ".authentic"
    memory.mkdir()
    profile = memory / "profile.md"
    profile.write_text("Approved rules", encoding="utf-8")

    assert style_learn.main([str(source), "--output", str(profile)]) == 2
    assert profile.read_text(encoding="utf-8") == "Approved rules"


def test_directory_collection_skips_memory_deliveries_and_correspondence(tmp_path):
    memory = tmp_path / ".authentic"
    samples = memory / "samples"
    samples.mkdir(parents=True)
    sample = samples / "author.md"
    sample.write_text("Origin: author\n\nA genuine sample.", encoding="utf-8")
    piece = memory / "pieces" / "test"
    piece.mkdir(parents=True)
    (piece / "delivered-1.md").write_text("Agent prose—never a sample.", encoding="utf-8")
    (tmp_path / "email.md").write_text(
        "Origin: author\nGenre: correspondence\n\nPrivate author text—exclude.",
        encoding="utf-8",
    )

    report = style_learn.learn_style([tmp_path])

    assert report["sample"]["files"] == [str(sample)]
    assert report["proposals"] == []
