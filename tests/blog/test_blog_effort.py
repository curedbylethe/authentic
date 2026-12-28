"""Regression checks for the blog skill's draft and package boundaries."""

from pathlib import Path
import re
import subprocess
import sys

import pytest


ROOT = Path(__file__).resolve().parents[2]
BLOG = ROOT / "skills/authentic-blog"
ENTRYPOINT = BLOG / "SKILL.md"


def test_effort_selection_respects_request_and_subject() -> None:
    text = ENTRYPOINT.read_text(encoding="utf-8")
    selection = text.split("### Choose effort", 1)[1].split("## Load", 1)[0]
    assert "request overrides automatic selection" in selection
    assert "substantial factual, technical, or research-heavy articles" in selection
    assert "personal retrospectives without public claims" in selection
    assert "Enable `publish` only when explicitly requested" in selection
    draft = text.split("### Write or revise", 1)[1].split("### Package locally", 1)[0]
    assert "fresh-context read-only reviewer" in draft
    assert "wait for approval before drafting" in draft
    assert "These efforts require no scoring, browser, image, PDF library, or API key" in draft


def test_publish_checklist_is_behind_explicit_request() -> None:
    text = ENTRYPOINT.read_text(encoding="utf-8")
    draft_path, publish_path = text.split("### Package locally on explicit request", 1)
    assert "references/blog-delivery-contract.md" not in draft_path
    assert "references/delivery.md" in publish_path
    assert "No effort authorizes uploading or posting content" in publish_path


def test_draft_context_loader_runs_without_site_packages(tmp_path: Path) -> None:
    # -S prevents the current environment's publishing dependencies from
    # satisfying imports. The shared context interface must work in stdlib Python.
    voice = tmp_path / "VOICE.md"
    voice.write_text("Preserve intentional pauses—like this one.", encoding="utf-8")
    result = subprocess.run(
        [
            sys.executable,
            "-S",
            str(BLOG.parent / "authentic/scripts/load_context.py"),
            str(voice),
            "--root",
            str(tmp_path),
        ],
        capture_output=True,
        encoding="utf-8",
        check=True,
    )
    assert voice.read_text(encoding="utf-8") in result.stdout


@pytest.mark.parametrize("name", sorted(path.name for path in (BLOG / "templates").glob("*.md")))
def test_templates_do_not_assign_word_ranges(name: str) -> None:
    text = (BLOG / "templates" / name).read_text(encoding="utf-8")
    assert not re.search(r"\b[\d,]+\s*[-–—]\s*[\d,]+\s+words\b", text, re.IGNORECASE)
    assert not re.search(r"\btarget (?:length|word count):", text, re.IGNORECASE)
