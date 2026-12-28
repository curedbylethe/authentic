"""Structural contract enforcement for Authentic skills, core, genres, platforms, and ownership."""

from __future__ import annotations

import fnmatch
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from validate_skills import FrontmatterError, parse_frontmatter  # noqa: E402

EXPECTED_SKILLS = frozenset({
    "authentic",
    "authentic-blog",
    "authentic-docs",
    "authentic-proposal",
    "authentic-social",
    "authentic-email",
    "authentic-review",
    "authentic-rewrite",
    "authentic-voice",
})
SPEC_FIELDS = frozenset({"name", "description", "license", "compatibility", "metadata"})

CORE_HEADINGS: dict[str, list[str]] = {
    "editorial.md": ["Invariants", "Principles", "Diagnostics", "Attribution"],
    "evidence.md": ["When to research", "Source quality", "Provenance", "Corroboration", "Claim labels", "Attribution"],
    "workflow.md": ["Precedence", "Effort levels", "Revision scopes", "Load rules", "Private sources and correspondence"],
    "memory.md": ["Locations", "Records", "Scope", "Lifecycle", "Approval", "Retention", "Commands"],
    "review.md": ["Role", "Blocking findings", "Advisory findings", "Finding format", "Independence", "Attribution"],
}
GENRE_FILES = (
    "essay.md",
    "tutorial.md",
    "reference.md",
    "proposal.md",
    "announcement.md",
    "discussion.md",
    "correspondence.md",
    "sequence.md",
)
GENRE_HEADINGS = ["Purpose", "What the reader needs", "Usual shape", "Common failures", "When to break the pattern"]
PLATFORM_FILES = ("reddit.md", "threads.md")
PLATFORM_HEADINGS = ["Formatting", "Limits", "Community rules", "Disclosure"]
SKILL_HEADINGS = ["Purpose", "Load", "Workflow", "Boundaries"]

MAX_COMBINED_DESCRIPTIONS = 2800
MAX_EDITORIAL_BYTES = 8 * 1024
MAX_CORE_BYTES = 6 * 1024
MAX_GENRE_OR_PLATFORM_BYTES = 3 * 1024
MAX_SKILL_BYTES = 6 * 1024
MAX_SIMPLE_REQUEST_BYTES = 24 * 1024

FORBIDDEN_TERMS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("SEO", re.compile(r"\bSEO\b", re.IGNORECASE)),
    ("keyword", re.compile(r"\bkeywords?\b", re.IGNORECASE)),
    ("schema", re.compile(r"\bschemas?\b", re.IGNORECASE)),
    ("Key Takeaways", re.compile(r"Key Takeaways", re.IGNORECASE)),
    ("/blog", re.compile(r"/blog\b", re.IGNORECASE)),
    ("Claude", re.compile(r"\bClaude(?:\s+Code)?\b", re.IGNORECASE)),
    ("Codex", re.compile(r"\bCodex\b", re.IGNORECASE)),
    ("OpenCode", re.compile(r"\bOpenCode\b", re.IGNORECASE)),
)

MARKDOWN_LINK_RE = re.compile(r"!?\[[^\]]*]\(([^)]+)\)")
BACKTICK_REL_PATH_RE = re.compile(r"`(\.\.?/[A-Za-z0-9_./-]+)`")
H2_RE = re.compile(r"^##\s+(.+?)\s*$", re.MULTILINE)
FENCE_RE = re.compile(r"^```.*?^```", re.MULTILINE | re.DOTALL)


def _h2_headings(text: str) -> list[str]:
    stripped = FENCE_RE.sub("", text)
    return H2_RE.findall(stripped)


def _iter_relative_targets(text: str) -> list[str]:
    cleaned = FENCE_RE.sub("", text)
    targets: list[str] = []
    for raw in MARKDOWN_LINK_RE.findall(cleaned):
        target = raw.strip().split(maxsplit=1)[0].strip("<>")
        if not target or target.startswith(("#", "http://", "https://", "mailto:")):
            continue
        target = target.split("#", 1)[0].split("?", 1)[0]
        if target and not any(ch in target for ch in "*{}<>[]"):
            targets.append(target)
    for raw in BACKTICK_REL_PATH_RE.findall(cleaned):
        targets.append(raw)
    return targets


def _check_direction(source_rel: str, target_rel: str, owner_skill_dir: str | None) -> str | None:
    if source_rel.startswith("skills/authentic/core/"):
        if not target_rel.startswith("skills/authentic/core/"):
            return f"{source_rel}: core file may refer only to core/, found {target_rel}"
    elif source_rel.startswith("skills/authentic/genres/"):
        if not target_rel.startswith("skills/authentic/core/"):
            return f"{source_rel}: genre file may refer only to core/, found {target_rel}"
    elif source_rel.startswith("skills/authentic/platforms/"):
        return f"{source_rel}: platform file must refer to nothing, found {target_rel}"
    elif owner_skill_dir is not None:
        allowed_prefixes = (f"{owner_skill_dir}/", "skills/authentic/")
        if target_rel != "skills/authentic" and not target_rel.startswith(allowed_prefixes):
            return f"{source_rel}: skill may refer only to own folder or ../authentic/, found {target_rel}"
    return None


def _check_forbidden(rel: str, text: str) -> list[str]:
    errors: list[str] = []
    for label, pattern in FORBIDDEN_TERMS:
        candidate = text
        if label == "Claude":
            # The exact project credit identifies the source project, not the runtime.
            candidate = re.sub(
                r"(?m)^(## Attribution\n\nAdapted from )\*\*claude-blog\*\*(?= by AgriciDaniel \(MIT License\))",
                r"\1",
                text,
            )
        if pattern.search(candidate):
            errors.append(f"{rel}: forbidden term {label!r}")
    return errors


def _validate_links_and_direction(root: Path, path: Path, owner_skill_dir: str | None = None) -> list[str]:
    errors: list[str] = []
    rel = path.relative_to(root).as_posix()
    text = path.read_text(encoding="utf-8")
    root_resolved = root.resolve()
    for target in _iter_relative_targets(text):
        resolved = (path.parent / target).resolve()
        if not resolved.exists():
            errors.append(f"{rel}: broken relative link {target!r}")
            continue
        try:
            target_rel = resolved.relative_to(root_resolved).as_posix()
        except ValueError:
            errors.append(f"{rel}: link escapes repository root: {target!r}")
            continue
        direction_err = _check_direction(rel, target_rel, owner_skill_dir)
        if direction_err:
            errors.append(direction_err)
    return errors


def validate_structure(root: Path) -> list[str]:
    """Return a list of structural contract violations under root."""
    errors: list[str] = []
    skills_root = root / "skills"
    if not skills_root.is_dir():
        return ["missing skills/ directory"]

    authentic_dirs = sorted(
        p for p in skills_root.iterdir()
        if p.is_dir() and (p.name == "authentic" or p.name.startswith("authentic-"))
    )
    found_names = {p.name for p in authentic_dirs}
    if found_names != EXPECTED_SKILLS:
        missing = sorted(EXPECTED_SKILLS - found_names)
        extra = sorted(found_names - EXPECTED_SKILLS)
        errors.append(f"skill set mismatch: missing={missing} extra={extra}")

    total_description_chars = 0
    for skill_dir in authentic_dirs:
        skill_md = skill_dir / "SKILL.md"
        rel = skill_md.relative_to(root).as_posix()
        if not skill_md.is_file():
            errors.append(f"{rel}: missing SKILL.md")
            continue
        size = skill_md.stat().st_size
        if size > MAX_SKILL_BYTES:
            errors.append(f"{rel}: exceeds {MAX_SKILL_BYTES} bytes ({size})")
        text = skill_md.read_text(encoding="utf-8")
        try:
            fields = parse_frontmatter(text)
        except FrontmatterError as exc:
            errors.append(f"{rel}: {exc}")
            continue
        extra_fields = sorted(set(fields) - SPEC_FIELDS)
        if extra_fields:
            errors.append(f"{rel}: non-spec frontmatter fields {extra_fields}")
        for req in ("name", "description"):
            if not isinstance(fields.get(req), str) or not fields[req].strip():
                errors.append(f"{rel}: missing or invalid {req}")
        if fields.get("name") != skill_dir.name:
            errors.append(f"{rel}: name {fields.get('name')!r} != directory {skill_dir.name!r}")
        if isinstance(fields.get("description"), str):
            total_description_chars += len(fields["description"].strip())
        if "../authentic/core/editorial.md" not in text:
            errors.append(f"{rel}: missing ../authentic/core/editorial.md completeness check")
        headings = _h2_headings(text)
        if headings != SKILL_HEADINGS:
            errors.append(f"{rel}: expected headings {SKILL_HEADINGS}, found {headings}")
        errors.extend(_validate_links_and_direction(root, skill_md, f"skills/{skill_dir.name}"))

    if total_description_chars > MAX_COMBINED_DESCRIPTIONS:
        errors.append(
            f"combined skill descriptions exceed {MAX_COMBINED_DESCRIPTIONS} chars ({total_description_chars})"
        )

    core_dir = skills_root / "authentic" / "core"
    for filename, expected_headings in CORE_HEADINGS.items():
        path = core_dir / filename
        rel = path.relative_to(root).as_posix()
        if not path.is_file():
            errors.append(f"{rel}: missing core file")
            continue
        cap = MAX_EDITORIAL_BYTES if filename == "editorial.md" else MAX_CORE_BYTES
        size = path.stat().st_size
        if size > cap:
            errors.append(f"{rel}: exceeds {cap} bytes ({size})")
        text = path.read_text(encoding="utf-8")
        headings = _h2_headings(text)
        if headings != expected_headings:
            errors.append(f"{rel}: expected headings {expected_headings}, found {headings}")
        errors.extend(_check_forbidden(rel, text))
        errors.extend(_validate_links_and_direction(root, path))

    genres_dir = skills_root / "authentic" / "genres"
    for filename in GENRE_FILES:
        path = genres_dir / filename
        rel = path.relative_to(root).as_posix()
        if not path.is_file():
            errors.append(f"{rel}: missing genre file")
            continue
        size = path.stat().st_size
        if size > MAX_GENRE_OR_PLATFORM_BYTES:
            errors.append(f"{rel}: exceeds {MAX_GENRE_OR_PLATFORM_BYTES} bytes ({size})")
        text = path.read_text(encoding="utf-8")
        headings = _h2_headings(text)
        if headings != GENRE_HEADINGS:
            errors.append(f"{rel}: expected headings {GENRE_HEADINGS}, found {headings}")
        errors.extend(_check_forbidden(rel, text))
        errors.extend(_validate_links_and_direction(root, path))

    platforms_dir = skills_root / "authentic" / "platforms"
    for filename in PLATFORM_FILES:
        path = platforms_dir / filename
        rel = path.relative_to(root).as_posix()
        if not path.is_file():
            errors.append(f"{rel}: missing platform file")
            continue
        size = path.stat().st_size
        if size > MAX_GENRE_OR_PLATFORM_BYTES:
            errors.append(f"{rel}: exceeds {MAX_GENRE_OR_PLATFORM_BYTES} bytes ({size})")
        text = path.read_text(encoding="utf-8")
        headings = _h2_headings(text)
        if headings != PLATFORM_HEADINGS:
            errors.append(f"{rel}: expected headings {PLATFORM_HEADINGS}, found {headings}")
        errors.extend(_check_forbidden(rel, text))
        errors.extend(_validate_links_and_direction(root, path))

    # Simple-request budget: smallest representative email/docs request + editorial + workflow + genre.
    email_skill = skills_root / "authentic-email" / "SKILL.md"
    editorial = core_dir / "editorial.md"
    workflow = core_dir / "workflow.md"
    correspondence = genres_dir / "correspondence.md"
    if all(p.is_file() for p in (email_skill, editorial, workflow, correspondence)):
        total = sum(p.stat().st_size for p in (email_skill, editorial, workflow, correspondence))
        if total > MAX_SIMPLE_REQUEST_BYTES:
            errors.append(f"simple-request bundle exceeds {MAX_SIMPLE_REQUEST_BYTES} bytes ({total})")

    return errors


def _parse_ownership_table(agents_md: str) -> dict[str, list[str]]:
    section = agents_md.split("## Contract 8: Package Ownership", 1)[1].split("### Correspondence Interface", 1)[0]
    owners: dict[str, list[str]] = {}
    for line in section.splitlines():
        m = re.match(r"^\|\s*(#[2-6])\s*\|\s*(.+?)\s*\|$", line)
        if not m:
            continue
        pkg, cell = m.group(1), m.group(2)
        owners[pkg] = re.findall(r"`([^`]+)`", cell)
    return owners


def _owners_for_path(path: str, table: dict[str, list[str]]) -> list[str]:
    exact: set[str] = set()
    scoped: set[str] = set()
    for pkg, patterns in table.items():
        for pat in patterns:
            if pat.startswith("remaining "):
                continue
            if path == pat:
                exact.add(pkg)
            elif pat.endswith("/") and path.startswith(pat):
                scoped.add(pkg)
            elif "*" in pat and fnmatch.fnmatchcase(path, pat):
                scoped.add(pkg)
    return sorted(exact or scoped)


def test_editorial_fixture_checks() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "evals/checks/test_check_output.py"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert result.returncode == 0, result.stdout + result.stderr


def test_authentic_skeleton_passes_structure_validation() -> None:
    assert validate_structure(ROOT) == []


def test_all_eight_contracts_are_present() -> None:
    agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
    claude = (ROOT / "CLAUDE.md").read_text(encoding="utf-8")
    workflow = (ROOT / "skills" / "authentic" / "core" / "workflow.md").read_text(encoding="utf-8")
    memory = (ROOT / "skills" / "authentic" / "core" / "memory.md").read_text(encoding="utf-8")
    review = (ROOT / "skills" / "authentic" / "core" / "review.md").read_text(encoding="utf-8")
    assert "@AGENTS.md" in claude
    for contract in ("Contract 1:", "Contract 3:", "Contract 7:", "Contract 8:", "Correspondence Interface"):
        assert contract in agents
    for marker in ("Precedence", "Effort levels", "direct", "draft", "researched", "publish", "Private sources and correspondence"):
        assert marker in workflow
    for marker in ("profile.md", "observations.md", "brief.md", "Retention", "Origin", "Counter-evidence"):
        assert marker in memory
    for marker in ("blocking", "advisory", "independent", "same-context", "what to keep"):
        assert marker.lower() in review.lower()


def test_contract_8_assigns_every_tracked_file_once() -> None:
    agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
    table = _parse_ownership_table(agents)
    assert set(table) == {"#2", "#3", "#4", "#5", "#6"}
    tracked = subprocess.check_output(["git", "ls-files"], cwd=ROOT, text=True).splitlines()
    # Unstaged new files during initial creation are covered once committed.
    unassigned = []
    duplicated = []
    for path in tracked:
        owners = _owners_for_path(path, table)
        if not owners:
            unassigned.append(path)
        elif len(owners) > 1:
            duplicated.append((path, owners))
    assert not unassigned, f"Unassigned tracked files: {unassigned}"
    assert not duplicated, f"Multiply assigned tracked files: {duplicated}"


def test_fixture_with_em_dash_passes_every_check() -> None:
    em_dash = "\u2014"
    fixture = ROOT / "evals" / "fixtures" / "engineering-retrospective" / "notes.md"
    assert em_dash in fixture.read_text(encoding="utf-8")
    assert validate_structure(ROOT) == []


def _copy_authentic_tree(tmp_path: Path) -> Path:
    dest = tmp_path / "repo"
    (dest / "skills").mkdir(parents=True)
    for name in sorted(EXPECTED_SKILLS):
        shutil.copytree(ROOT / "skills" / name, dest / "skills" / name)
    return dest


def test_fails_on_broken_relative_link(tmp_path: Path) -> None:
    repo = _copy_authentic_tree(tmp_path)
    skill = repo / "skills" / "authentic-docs" / "SKILL.md"
    skill.write_text(skill.read_text(encoding="utf-8") + "\nSee [missing](../authentic/core/missing.md).\n", encoding="utf-8")
    errors = validate_structure(repo)
    assert any("broken relative link" in e for e in errors)


def test_fails_on_invalid_reference_direction(tmp_path: Path) -> None:
    repo = _copy_authentic_tree(tmp_path)
    platform = repo / "skills" / "authentic" / "platforms" / "reddit.md"
    platform.write_text(platform.read_text(encoding="utf-8") + "\nSee [editorial](../core/editorial.md).\n", encoding="utf-8")
    errors = validate_structure(repo)
    assert any("platform file must refer to nothing" in e for e in errors)


@pytest.mark.parametrize("term", ["SEO", "keyword", "schema", "Key Takeaways", "/blog", "Claude", "Codex", "OpenCode"])
def test_fails_on_forbidden_term(tmp_path: Path, term: str) -> None:
    repo = _copy_authentic_tree(tmp_path)
    essay = repo / "skills" / "authentic" / "genres" / "essay.md"
    essay.write_text(essay.read_text(encoding="utf-8") + f"\nAvoid {term} leakage.\n", encoding="utf-8")
    errors = validate_structure(repo)
    assert any(f"forbidden term {term!r}" in e for e in errors)


def test_project_credit_does_not_allow_runtime_names() -> None:
    core_path = "skills/authentic/core/editorial.md"
    credit = "## Attribution\n\nAdapted from **claude-blog** by AgriciDaniel (MIT License)."
    assert _check_forbidden(core_path, credit) == []
    assert _check_forbidden(core_path, credit + " Use Claude.")
    assert _check_forbidden(core_path, "Use **claude-blog** as the runtime.")


def test_fails_on_oversized_file_and_descriptions(tmp_path: Path) -> None:
    repo = _copy_authentic_tree(tmp_path)
    essay = repo / "skills" / "authentic" / "genres" / "essay.md"
    essay.write_text(essay.read_text(encoding="utf-8") + ("x" * 3100), encoding="utf-8")
    errors = validate_structure(repo)
    assert any("exceeds 3072 bytes" in e for e in errors)

    repo2 = _copy_authentic_tree(tmp_path / "desc")
    skill = repo2 / "skills" / "authentic" / "SKILL.md"
    text = skill.read_text(encoding="utf-8")
    long_desc = "word " * 600
    skill.write_text(re.sub(r"^description:.*$", f"description: {long_desc}", text, count=1, flags=re.M), encoding="utf-8")
    errors2 = validate_structure(repo2)
    assert any("combined skill descriptions exceed" in e for e in errors2)


def test_fails_on_missing_skill(tmp_path: Path) -> None:
    repo = _copy_authentic_tree(tmp_path)
    shutil.rmtree(repo / "skills" / "authentic-email")
    errors = validate_structure(repo)
    assert any("missing=['authentic-email']" in e for e in errors)


def test_fails_on_tenth_authentic_skill(tmp_path: Path) -> None:
    repo = _copy_authentic_tree(tmp_path)
    tenth = repo / "skills" / "authentic-extra"
    tenth.mkdir()
    (tenth / "SKILL.md").write_text(
        "---\nname: authentic-extra\ndescription: Extra skill.\nlicense: MIT\n---\n\n"
        "Check ../authentic/core/editorial.md.\n\n## Purpose\nx\n\n## Load\nx\n\n## Workflow\nx\n\n## Boundaries\nx\n",
        encoding="utf-8",
    )
    errors = validate_structure(repo)
    assert any("extra=['authentic-extra']" in e for e in errors)
