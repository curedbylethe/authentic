"""Check workflow instructions and reference examples without calling a model."""

from __future__ import annotations

import json
import os
import re
import shlex
import subprocess
import sys
import tomllib
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
FIXTURES = ROOT / "evals/fixtures/workflows"

GENRES = {
    "authentic-docs": {"reference", "tutorial"},
    "authentic-proposal": {"proposal"},
    "authentic-social": {"essay", "discussion", "announcement", "sequence"},
    "authentic-email": {"correspondence", "proposal"},
}


def fixture(case: str, filename: str = "draft.md") -> str:
    return (FIXTURES / case / filename).read_text(encoding="utf-8").strip()


def skill(name: str) -> str:
    return (SKILLS / name / "SKILL.md").read_text(encoding="utf-8")


@pytest.mark.parametrize("name", GENRES)
def test_skill_load_references(name):
    instructions = skill(name)
    load = instructions.split("## Load\n", 1)[1].split("\n## ", 1)[0]
    genres = set(re.findall(r"\.\./authentic/genres/([\w-]+)\.md", load))
    core = set(re.findall(r"\.\./authentic/core/([\w-]+)\.md", load))
    platforms = set(re.findall(r"\.\./authentic/platforms/([\w-]+)\.md", load))

    assert genres == GENRES[name]
    extra = {"authentic-email": {"memory"}, "authentic-proposal": {"evidence"}}
    assert core == {"editorial", "workflow"} | extra.get(name, set())
    assert platforms == ({"reddit", "threads"} if name == "authentic-social" else set())
    assert not re.search(r"authentic-blog|/blog\b|blog-[\w-]+", instructions, re.I)


def test_docs_requires_author_named_private_records():
    instructions = skill("authentic-docs")
    assert "Use only the engineering records the author names." in instructions
    assert "ask which files to use" in instructions
    assert "../authentic/core/workflow.md#private-sources-and-correspondence" in instructions


@pytest.mark.parametrize(
    ("platform", "genre", "limit"),
    [("reddit", "discussion", 300), ("threads", "sequence", 500)],
)
def test_social_destination_and_form(platform, genre, limit):
    instructions = skill("authentic-social")
    destination = rf"For {platform}, load only \[{platform}\.md\]\(\.\./authentic/platforms/{platform}\.md\)"
    assert re.search(destination, instructions, re.I)
    assert f"../authentic/genres/{genre}.md" in instructions
    guide = (SKILLS / f"authentic/platforms/{platform}.md").read_text(encoding="utf-8")
    limits = guide.split("## Limits\n", 1)[1].split("\n## ", 1)[0]
    limit_rows = re.findall(r"^\| \w[^|]+\| [\d,]+ characters maximum.*$", limits, re.M)
    assert limit_rows
    for row in limit_rows:
        assert re.search(r"\]\(https://[^)]+\) \| \d{4}-\d{2}-\d{2} \|$", row)

    draft = fixture(platform)
    assert " maintain " in draft
    if platform == "reddit":
        title, body = draft.split("\n\n", 1)
        assert len(title.removeprefix("Title: ")) <= limit
        assert_plain_body(body)
        assert body.endswith("?")
    else:
        posts = draft.split("\n\n")
        assert len(posts) == 2
        assert all(len(post) <= limit for post in posts)


def assert_plain_body(body: str) -> None:
    assert not re.search(r"^\s*(#|\|)|^(faq|summary|key takeaways)\b", body, re.I | re.M)


def test_email_reply_keeps_subject_and_open_points():
    thread = fixture("email-reply", "thread.md")
    draft = fixture("email-reply")
    subject, body = draft.split("\n\n", 1)
    assert subject == thread.splitlines()[0]
    assert "Tuesday at 10" in body
    assert "bring the revised timeline" in body
    assert_plain_body(body)
    assert "search metadata" not in body.lower()
    assert "BLUE ORCHID" in thread and "BLUE ORCHID" not in draft
    figure = "$18,400"
    assert figure in thread and figure not in draft
    notes = fixture("email-reply", "author-notes.md")
    assert notes.startswith("From private sources\n")
    assert "Jules" in notes and figure in notes


def test_short_email_load_and_direct_effort():
    instructions = skill("authentic-email")
    assert "`direct`" in instructions
    assert "when the message contains an offer" in instructions
    assert "For any requested memory action" in instructions
    assert "../authentic/core/workflow.md#private-sources-and-correspondence" in instructions
    files = [
        SKILLS / "authentic-email/SKILL.md",
        SKILLS / "authentic/core/editorial.md",
        SKILLS / "authentic/core/workflow.md",
        SKILLS / "authentic/genres/correspondence.md",
    ]
    assert sum(path.stat().st_size for path in files) <= 24_576
    subject, body = fixture("email-short").split("\n\n", 1)
    assert subject.startswith("Subject: ")
    assert "\n\n" not in body
    assert_plain_body(body)


def test_readme_fixture_command_uses_project_entry_point():
    project = FIXTURES.parent / "readme/project"
    metadata = tomllib.loads((project / "pyproject.toml").read_text(encoding="utf-8"))
    commands = re.findall(r"^```sh\n([^\n]+)\n```$", fixture("readme"), re.M)
    assert commands == ["logslice example.jsonl --since 2026-01-03 --level error --json"]
    entry, *arguments = shlex.split(commands[0])
    module, function = metadata["project"]["scripts"][entry].split(":")
    assert function == "main"
    result = subprocess.run(
        [sys.executable, "-m", module, *arguments],
        cwd=FIXTURES / "readme",
        env={**os.environ, "PYTHONPATH": str(project / "src")},
        check=True,
        text=True,
        capture_output=True,
    )
    assert json.loads(result.stdout)["msg"] == "queue unavailable"


def test_proposal_preserves_unknowns():
    draft = fixture("proposal")
    assert "infrastructure lead" in draft
    assert "Keep the in-house runner | $800 per month" in draft
    assert "Pilot a hosted runner | Unknown" in draft
    assert "price and onboarding date are unknown" in draft
    assert re.findall(r"\$[\d,]+", draft) == ["$800"]


def test_retrospective_private_items_stay_outside_draft():
    draft = fixture("retrospective")
    notes = fixture("retrospective", "author-notes.md")
    source = fixture("retrospective", "decisions.md")
    assert notes.startswith("From private sources\n")
    for item in ("QP-68", "services/indigo/rollout.md"):
        assert item in source and item in notes and item not in draft
    assert "The switchback lived in someone's head." in source
    assert "The switchback lived in someone's head." not in draft
    assert "missing fallback" in draft
    assert "probably" in draft and "no timing" in draft
