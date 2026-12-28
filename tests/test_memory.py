"""Public memory CLI checks using temporary author and project locations."""

from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills/authentic/scripts/memory.py"
SEQUENCE = ROOT / "evals/fixtures/correction-sequence/tasks"
RULE = """### R-1: Close on the last point
Applies: genre=essay, audience=engineers
Rule: Omit a closing paragraph that restates the thesis.
Source: O-1, approved 2026-12-30
Supersedes: none
"""


@pytest.fixture
def memory(tmp_path, monkeypatch):
    home = tmp_path / "home"
    project = home / "project"
    project.mkdir(parents=True)
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("USERPROFILE", str(home))
    return home, project


def run(project, *args, location="project", ok=True):
    result = subprocess.run(
        [sys.executable, str(SCRIPT), "--root", str(project), "--location", location,
         *map(str, args)],
        capture_output=True, text=True, check=False,
    )
    assert (result.returncode == 0) == ok, (result.stdout, result.stderr)
    return result


def write_brief(path, genre="essay", retention="normal"):
    path.write_text(
        f"# Brief\n\nTitle: Example\nGenre: {genre}\nPlatform: none\n"
        "Audience: engineers\nStatus: delivered\n"
        f"Retention: {retention}\nOrigin: mixed\n\nBody.\n",
        encoding="utf-8",
    )
    return path


def test_init_and_check_outside_git_and_nested_lookup(memory):
    home, project = memory
    run(project, "init", location="author")
    assert run(project, "check", ok=False).returncode == 2
    assert not (project / ".authentic").exists()
    run(project, "init")
    root = project / ".authentic"
    assert (root / ".gitignore").read_text() == "*\n"
    child = project / "nested"
    child.mkdir()
    assert "outside a Git worktree" in run(child, "check").stdout
    assert not (child / ".authentic").exists()
    assert (home / ".authentic/profile.md").exists()


def test_version_and_exact_copy(memory):
    _, project = memory
    run(project, "init")
    brief = write_brief(project / "brief.md")
    delivered = project / "draft.md"
    edited = project / "edited.md"
    initial = b"Unchanged introduction\r\n\r\nOld conclusion."
    delivered.write_bytes(initial)
    assert "delivered-1.md" in run(project, "snapshot", "piece", delivered, "--brief", brief).stdout
    piece = project / ".authentic/pieces/piece"
    assert (piece / "delivered-1.md").read_bytes() == initial
    delivered.write_text("Another delivery\n", encoding="utf-8")
    run(project, "snapshot", "piece", delivered)
    edited.write_bytes(b"Unchanged introduction\r\n\r\nNew conclusion.")
    changes = run(project, "diff", "piece", edited, "--version", "1").stdout
    assert "-Old conclusion." in changes
    assert "+New conclusion." in changes
    assert "Unchanged introduction" not in changes
    assert "-Another delivery" in run(project, "diff", "piece", edited).stdout
    run(project, "snapshot", "piece", delivered, "--version", "1", ok=False)
    assert (piece / "delivered-1.md").read_bytes() == initial
    run(project, "snapshot", "../piece", delivered, "--brief", brief, ok=False)


@pytest.mark.parametrize(("damage", "diagnostic"), [
    ("size", "size cap"),
    ("source", "missing field Source"),
    ("brief", "missing field Audience"),
])
def test_check_rejects_invalid_memory(memory, damage, diagnostic):
    _, project = memory
    run(project, "init")
    root = project / ".authentic"
    profile = root / "profile.md"
    if damage == "size":
        profile.write_bytes(b"x" * 6145)
    elif damage == "source":
        profile.write_text(profile.read_text() + RULE.replace("Source: O-1, approved 2026-12-30\n", ""))
    else:
        piece = root / "pieces/piece"
        piece.mkdir()
        brief = write_brief(piece / "brief.md")
        brief.write_text(brief.read_text().replace("Audience: engineers\n", ""))
    assert diagnostic in run(project, "check", ok=False).stderr


def test_git_ignores_memory_and_check_detects_tracking(memory):
    _, project = memory

    def git(*args):
        return subprocess.run(["git", "-C", str(project), *args], check=True, capture_output=True)

    git("init")
    run(project, "init")
    profile = ".authentic/profile.md"
    assert git("check-ignore", profile).stdout.strip() == profile.encode()
    git("add", "-f", profile)
    assert "tracks private" in run(project, "check", ok=False).stderr
    run(project, "check", "--shared-profile")
    git("add", "-f", ".authentic/observations.md")
    run(project, "check", "--shared-profile", ok=False)


def test_correspondence_retention_and_comparison(memory):
    home, project = memory
    brief = write_brief(project / "brief.md", genre="correspondence", retention="none")
    draft = project / "draft.md"
    draft.write_text("Recipient Z\nPrivate 125\n> Quoted text\nMy sentence.\nSignature Q\n")
    for location, base in (("project", project), ("author", home)):
        run(project, "snapshot", "reply", draft, "--brief", brief, location=location, ok=False)
        assert not (base / ".authentic").exists()
    run(project, "init")
    root = project / ".authentic"
    originals = {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}
    run(project, "snapshot", "reply", draft, "--brief", brief, ok=False)
    assert {p: p.read_bytes() for p in root.rglob("*") if p.is_file()} == originals
    write_brief(brief, genre="correspondence")
    run(project, "snapshot", "reply", draft, "--brief", brief, ok=False)
    run(project, "snapshot", "reply", draft, "--brief", brief, "--keep-message")
    assert "author-only" in run(project, "diff", "reply", draft, ok=False).stderr
    before = project / "before.md"
    after = project / "after.md"
    before.write_text("My sentence.\n")
    after.write_text("My revised sentence.\n")
    diff = run(project, "diff", "reply", draft, "--author-only", before, "--edited-author-only", after).stdout
    assert "+My revised sentence." in diff
    assert all(value not in diff for value in ("Recipient Z", "125", "Quoted text", "Signature Q"))

    profile = root / "profile.md"
    approved = RULE.replace("O-1, approved 2026-12-30", "correspondence, 2026-12-30, no excerpt kept")
    profile.write_text(profile.read_text() + approved)
    run(project, "check")
    assert "no excerpt kept" in profile.read_text()


def test_correction_sequence_proposal_threshold_and_rejection(memory):
    _, project = memory
    run(project, "init")
    root = project / ".authentic"
    profile = (root / "profile.md").read_bytes()
    observations = root / "observations.md"
    examples = []
    for index, slug in enumerate(("queue-retro", "cache-notes", "oncall-noise"), 1):
        task = SEQUENCE / f"task-{index}"
        brief = write_brief(project / "brief.md")
        run(project, "snapshot", slug, task / "delivered.md", "--brief", brief)
        change = run(project, "diff", slug, task / "author-edited.md", "--version", "1").stdout
        assert "-\n" in change
        if index == 1:
            assert "40 minutes" in change and "35 minutes" in change
            assert "outages stopped" in change  # Same line as the fact edit.
        # The editorial workflow supplies the classification, excluding the fact change.
        examples.append(f"- {slug}, delivered-1: removed the closing paragraph\n")
        observation = (
            "### O-1: Drop the restated thesis\nKind: structure\n"
            "Applies: genre=essay, audience=engineers\nStatus: candidate\nEvidence:\n"
            + "".join(examples)
            + "Counter-evidence: none\n"
        )
        observations.write_text("# Observations\n\n" + observation)
        proposal = run(project, "propose").stdout
        assert bool(proposal) == (index == 3)
    assert "genre=essay" in proposal
    assert "minutes" not in observations.read_text()
    assert (root / "profile.md").read_bytes() == profile
    observations.write_text(observation.replace("candidate", "rejected") + "\n" +
                            observation.replace("O-1", "O-2"))
    assert not run(project, "propose").stdout


def test_reset_affects_only_confirmed_location(memory):
    home, project = memory
    run(project, "init", location="author")
    run(project, "init")
    run(project, "reset", ok=False)
    assert (project / ".authentic/profile.md").is_file()
    run(project, "reset", "--confirm")
    assert not (project / ".authentic").exists()
    assert (home / ".authentic/profile.md").is_file()


def test_check_accepts_frozen_observation(memory):
    _, project = memory
    run(project, "init")
    (project / ".authentic/observations.md").write_text(
        "# Observations\n\n"
        "### O-2: Removes closing paragraphs that restate the thesis\n"
        "Kind: structure\nApplies: genre=essay\nStatus: candidate\nEvidence:\n"
        "- queue-retro, delivered-1: removed the final paragraph\n"
        "Counter-evidence: none\n",
        encoding="utf-8",
    )
    run(project, "check")


@pytest.mark.parametrize("unstructured_rule", [
    "- Never use semicolons.\n",
    "#### R-1: Closing\nRule: End on the last point.\n",
    "# Never use semicolons.\n",
])
def test_check_rejects_text_outside_profile_records(memory, unstructured_rule):
    _, project = memory
    run(project, "init")
    profile = project / ".authentic/profile.md"
    profile.write_text(profile.read_text().replace("## Rules\n", "## Rules\n\n" + unstructured_rule))
    run(project, "check", ok=False)


def test_snapshot_refuses_unrecognized_genre_before_writing(memory):
    _, project = memory
    run(project, "init")
    draft = project / "draft.md"
    draft.write_text("A private reply.")
    brief = write_brief(project / "brief.md", genre="email")
    assert "Genre" in run(project, "snapshot", "reply", draft, "--brief", brief, ok=False).stderr
    assert not (project / ".authentic/pieces/reply").exists()


def test_propose_suppresses_reworded_subset_of_rejected_deliveries(memory):
    _, project = memory
    run(project, "init")
    observations = project / ".authentic/observations.md"
    observations.write_text(
        "# Observations\n\n"
        "### O-1: No summary\nKind: structure\nApplies: genre=essay\nStatus: rejected\nEvidence:\n"
        "- a, delivered-1: removed summary\n- b, delivered-1: removed summary\n"
        "- c, delivered-1: removed summary\n- d, delivered-1: removed summary\n"
        "Counter-evidence: none\n\n"
        "### O-2: Cut the repeated conclusion\nKind: structure\nApplies: genre=essay\n"
        "Status: candidate\nEvidence:\n"
        "- a, delivered-1: cut the conclusion\n- b, delivered-1: cut the conclusion\n"
        "- c, delivered-1: cut the conclusion\nCounter-evidence: none\n",
        encoding="utf-8",
    )
    assert not run(project, "propose").stdout


def test_shared_profile_needs_local_ignore_before_snapshot(memory):
    _, project = memory
    subprocess.run(["git", "init", "-q", str(project)], check=True)
    root = project / ".authentic"
    root.mkdir()
    profile = root / "profile.md"
    profile.write_text("# Profile\n\n## Rules\n\n## Terminology\n\n## Interests\n\n## Exceptions\n")
    subprocess.run(["git", "add", "-f", ".authentic/profile.md"], cwd=project, check=True)
    brief = write_brief(project / "brief.md")
    draft = project / "draft.md"
    draft.write_text("Private draft")
    args = ("snapshot", "piece", draft, "--brief", brief)
    assert ".gitignore" in run(project, *args, ok=False).stderr
    run(project, "check", "--shared-profile", ok=False)
    assert not (root / "pieces").exists()

    ignore = root / ".gitignore"
    ignore.write_text("*\n!pieces/\n!pieces/**\n")
    run(project, "init", ok=False)
    run(project, *args, ok=False)
    run(project, "check", "--shared-profile", ok=False)
    assert not (root / "observations.md").exists()
    assert not (root / "pieces").exists()

    ignore.unlink()
    run(project, "init")
    run(project, *args)
    run(project, "check", "--shared-profile")
    visible = subprocess.check_output(
        ["git", "ls-files", "--others", "--exclude-standard", "--", ".authentic"], cwd=project
    )
    assert not visible


@pytest.mark.parametrize("filename", ["brief.md", "delivered-1.md"])
def test_snapshot_refuses_tracked_missing_target(memory, filename):
    _, project = memory
    subprocess.run(["git", "init", "-q", str(project)], check=True)
    piece = project / ".authentic/pieces/piece"
    piece.mkdir(parents=True)
    target = piece / filename
    target.touch()
    subprocess.run(["git", "add", "--", str(target)], cwd=project, check=True)
    target.unlink()
    piece.rmdir()
    run(project, "init")

    brief = write_brief(project / "brief.md")
    draft = project / "draft.md"
    draft.write_text("Synthetic draft")
    result = run(project, "snapshot", "piece", draft, "--brief", brief, ok=False)
    assert "Git tracks private memory files" in result.stderr
    assert not piece.exists()


@pytest.mark.skipif(sys.platform == "win32", reason="Windows disallows colons in directory names")
def test_check_refuses_tracked_memory_in_colon_directory(memory):
    _, project = memory
    subprocess.run(["git", "init", "-q", str(project)], check=True)
    nested = project / ":art"
    piece = nested / ".authentic/pieces/piece"
    piece.mkdir(parents=True)
    write_brief(piece / "brief.md")
    delivery = piece / "delivered-1.md"
    delivery.touch()
    subprocess.run(["git", "--literal-pathspecs", "add", "--", str(delivery)], cwd=project, check=True)
    run(nested, "init")
    result = run(nested, "check", "--shared-profile", ok=False)
    assert "Git tracks private memory files" in result.stderr
