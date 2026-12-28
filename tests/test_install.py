"""Exercise the symlink installer with a disposable home."""

import os
from pathlib import Path
import shutil
import subprocess

import pytest


ROOT = Path(__file__).resolve().parents[1]
SKILLS = {
    "authentic",
    "authentic-blog",
    "authentic-docs",
    "authentic-email",
    "authentic-proposal",
    "authentic-review",
    "authentic-rewrite",
    "authentic-social",
    "authentic-voice",
}

pytestmark = pytest.mark.skipif(
    os.name == "nt" or shutil.which("sh") is None, reason="requires a Unix shell"
)


@pytest.fixture
def home(tmp_path):
    directory = tmp_path / "home with spaces"
    directory.mkdir()
    return directory


def run_install(home, *args):
    return subprocess.run(
        ["sh", str(ROOT / "install.sh"), *args],
        cwd=home,
        env={**os.environ, "HOME": str(home)},
        text=True,
        capture_output=True,
        check=False,
    )


def test_dry_run_does_not_create_directories(home):
    result = run_install(home, "--dry-run")
    assert result.returncode == 0, result.stderr
    assert len(result.stdout.splitlines()) == 18
    assert not list(home.iterdir())


def test_install_is_idempotent_and_uninstall_preserves_other_entries(home):
    result = run_install(home)
    assert result.returncode == 0, result.stderr

    links = {}
    for runtime in (".claude", ".agents"):
        directory = home / runtime / "skills"
        assert {entry.name for entry in directory.iterdir()} == SKILLS
        for name in SKILLS:
            link = directory / name
            assert link.is_symlink()
            assert link.readlink() == ROOT / "skills" / name
            links[link] = link.lstat().st_ino

    result = run_install(home)
    assert result.returncode == 0, result.stderr
    assert not result.stdout
    assert {link: link.lstat().st_ino for link in links} == links

    result = run_install(home, "--dry-run", "--uninstall")
    assert result.returncode == 0, result.stderr
    assert len(result.stdout.splitlines()) == 18
    assert all(link.is_symlink() for link in links)

    foreign = home / ".agents" / "skills" / "authentic-docs"
    foreign.unlink()
    foreign.symlink_to(home / "unrelated")
    unrelated = home / ".claude" / "skills" / "unrelated"
    unrelated.mkdir()
    result = run_install(home, "--uninstall")
    assert result.returncode == 0, result.stderr
    assert foreign.readlink() == home / "unrelated"
    assert unrelated.is_dir()
    assert all(not link.is_symlink() for link in links if link != foreign)
    assert (ROOT / "skills" / "authentic" / "SKILL.md").is_file()


@pytest.mark.parametrize("kind", ["directory", "foreign-link", "parent-file"])
def test_conflict_in_second_destination_stops_before_writing(home, kind):
    conflict = home / ".agents" / "skills"
    if kind == "parent-file":
        conflict.parent.mkdir()
        conflict.write_text("foreign")
    else:
        conflict.mkdir(parents=True)
        conflict /= "authentic-voice"
        if kind == "directory":
            conflict.mkdir()
        else:
            conflict.symlink_to(home / "missing")

    result = run_install(home)
    assert result.returncode != 0
    assert str(conflict) in result.stderr
    assert not (home / ".claude").exists()
    if kind == "parent-file":
        assert conflict.read_text() == "foreign"
    else:
        assert list(conflict.parent.iterdir()) == [conflict]


def test_linked_skill_access_hint(home):
    result = run_install(home)
    assert result.returncode == 0
    assert str(ROOT / "skills") in result.stderr
    assert 'claude --add-dir "$guides"' in result.stderr
    for args in [("--dry-run",), ("--uninstall",)]:
        assert "--add-dir" not in run_install(home, *args).stderr
