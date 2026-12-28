#!/usr/bin/env python3
"""Manage optional local editorial memory with the Python standard library."""

from __future__ import annotations

import argparse
import difflib
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

from load_context import PROFILE_MAX_BYTES, _read_safely, checked_memory_directory, find_project_memory

PROFILE = "# Profile\n\n## Rules\n\n## Terminology\n\n## Interests\n\n## Exceptions\n"
OBSERVATIONS = "# Observations\n"
PIECE_LIMIT = 1024 * 1024
BRIEF_FIELDS = ("Title", "Genre", "Platform", "Audience", "Status", "Retention", "Origin")
GENRES = {
    "announcement", "correspondence", "discussion", "essay", "proposal",
    "reference", "sequence", "tutorial", "none",
}
PROFILE_SECTIONS = ("Rules", "Terminology", "Interests", "Exceptions")
RULE_FIELDS = ("Applies", "Rule", "Source", "Supersedes")
OBSERVATION_FIELDS = ("Kind", "Applies", "Status", "Evidence", "Counter-evidence")
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")


def memory_root(args: argparse.Namespace) -> Path:
    home = Path.home().resolve()
    if args.location == "author":
        return checked_memory_directory(home / ".authentic")
    start = Path(args.root).resolve(strict=True)
    if not start.is_dir() or start == home:
        raise ValueError("project memory requires a working folder other than home")
    return find_project_memory(start) or checked_memory_directory(start / ".authentic")


def private_directory(path: Path) -> None:
    checked_memory_directory(path).mkdir(mode=0o700, exist_ok=True)


def write_new(path: Path, content: bytes) -> None:
    """Create one private file, refusing to replace an existing entry."""
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0)
    fd = os.open(path, flags, 0o600)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(content)
    except OSError:
        path.unlink()
        raise


def require_ignore(root: Path) -> None:
    try:
        rules = _read_safely(root / ".gitignore", PIECE_LIMIT)
    except FileNotFoundError:
        raise ValueError("missing memory .gitignore; run init after author approval") from None
    if rules not in ("*", "*\n"):
        raise ValueError("memory .gitignore must contain only *")


def init(root: Path) -> None:
    private_directory(root)
    try:
        write_new(root / ".gitignore", b"*\n")
    except FileExistsError:
        require_ignore(root)
    for name, content in (("profile.md", PROFILE), ("observations.md", OBSERVATIONS)):
        path = root / name
        try:
            write_new(path, content.encode())
        except FileExistsError:
            _read_safely(path, PIECE_LIMIT)
    for name in ("samples", "pieces"):
        private_directory(root / name)


def fields(text: str, required: tuple[str, ...], *, header_only: bool = False) -> dict[str, str]:
    result = {}
    if header_only:
        lines = text.lstrip("\ufeff\n").splitlines()
        if lines and lines[0].startswith("# "):
            lines = lines[1:]
        text = "\n".join(lines).lstrip("\n").split("\n\n", 1)[0]
    for line in text.splitlines():
        key, separator, value = line.partition(":")
        if separator and key in required:
            if key in result:
                raise ValueError(f"duplicate field {key}")
            result[key] = value.strip()
    for key in required:
        if key not in result or (not result[key] and key != "Evidence"):
            raise ValueError(f"missing field {key}")
    return result


def normalized(text: str) -> str:
    return text.replace("\r\n", "\n").replace("\r", "\n")


def brief_fields(text: str) -> dict[str, str]:
    result = fields(text, BRIEF_FIELDS, header_only=True)
    if result["Genre"].casefold() not in GENRES:
        raise ValueError("Genre must be a supported genre or none")
    if result["Retention"] not in {"normal", "none"}:
        raise ValueError("Retention must be normal or none")
    if result["Origin"] not in {"author", "agent", "mixed"}:
        raise ValueError("Origin must be author, agent, or mixed")
    return result


def read_input(path: Path) -> bytes:
    with path.open("rb") as stream:
        content = stream.read(PIECE_LIMIT + 1)
    if len(content) > PIECE_LIMIT:
        raise ValueError("input exceeds the 1 MiB size cap")
    content.decode("utf-8")
    return content


def piece_directory(root: Path, slug: str) -> Path:
    if len(slug) > 100 or not SLUG.fullmatch(slug):
        raise ValueError("piece slug must be lowercase kebab-case, up to 100 characters")
    return checked_memory_directory(checked_memory_directory(root / "pieces") / slug)


def snapshot_number(piece: Path, requested: int | None, *, next_version: bool = False) -> int:
    if requested is not None:
        if requested < 1:
            raise ValueError("snapshot version must be positive")
        return requested
    latest = 0
    if piece.is_dir():
        for path in piece.iterdir():
            match = re.fullmatch(r"delivered-([1-9][0-9]*)\.md", path.name)
            if match:
                latest = max(latest, int(match[1]))
    if next_version:
        return latest + 1
    if not latest:
        raise ValueError("no delivered snapshots for this piece")
    return latest


def snapshot(root: Path, args: argparse.Namespace) -> None:
    piece = piece_directory(root, args.slug)
    brief = piece / "brief.md"
    if args.brief is not None:
        raw = read_input(args.brief)
        try:
            existing = _read_safely(brief, PIECE_LIMIT)
        except FileNotFoundError:
            existing = None
        if existing is not None and existing != normalized(raw.decode()):
            raise ValueError("update the existing brief directly before saving a new snapshot")
        metadata = brief_fields(raw.decode())
    else:
        raw = None
        metadata = brief_fields(_read_safely(brief, PIECE_LIMIT))

    correspondence = metadata["Genre"].casefold() == "correspondence"
    if args.correspondence and not correspondence:
        raise ValueError("use Genre: correspondence in the brief for a message")
    if correspondence and not args.keep_message:
        raise ValueError("correspondence requires explicit permission to keep this message")
    if metadata["Retention"] == "none":
        raise ValueError("brief specifies Retention: none")
    if not root.is_dir():
        raise ValueError("memory is not initialized; run init after author approval")

    require_ignore(root)
    git_tracking(root, shared_profile=args.location == "project")
    data = read_input(args.delivered)
    version = snapshot_number(piece, args.version, next_version=True)
    private_directory(piece.parent)
    private_directory(piece)
    if raw is not None and existing is None:
        try:
            write_new(brief, raw)
        except FileExistsError:
            raise ValueError("brief created concurrently; retry using the existing brief") from None
    target = piece / f"delivered-{version}.md"
    write_new(target, data)
    print(target.name)


def compare(root: Path, args: argparse.Namespace) -> None:
    piece = piece_directory(root, args.slug)
    metadata = brief_fields(_read_safely(piece / "brief.md", PIECE_LIMIT))
    if metadata["Retention"] == "none":
        raise ValueError("brief specifies Retention: none")
    correspondence = args.correspondence or metadata["Genre"].casefold() == "correspondence"
    if correspondence and (not args.author_only or not args.edited_author_only):
        raise ValueError("comparison requires separately identified author-only text from both versions")

    version = snapshot_number(piece, args.version)
    delivered = piece / f"delivered-{version}.md"
    saved = _read_safely(delivered, PIECE_LIMIT)
    if correspondence:
        # The author must supply the identified part of the actual saved reply.
        before = normalized(read_input(args.author_only).decode())
        if not before.strip() or before not in saved:
            raise ValueError("author-only baseline is not in the saved reply")
        after = normalized(read_input(args.edited_author_only).decode())
    else:
        before = saved
        after = normalized(read_input(args.edited).decode())
    changes = difflib.unified_diff(
        before.splitlines(keepends=True),
        after.splitlines(keepends=True),
        fromfile=delivered.name,
        tofile="author-edited",
        n=0,
    )
    for line in changes:
        sys.stdout.write(line)
        if not line.endswith("\n"):
            sys.stdout.write("\n\\ No newline at end of file\n")


def parse_records(
    text: str, prefix: str, required: tuple[str, ...]
) -> list[tuple[str, str, dict[str, str], str]]:
    seen = set()
    records = []
    in_profile_section = False
    for record in re.split(r"(?m)(?=^#{1,3} )", text.removeprefix("\ufeff")):
        heading, _, body = record.partition("\n")
        if not heading.startswith("### "):
            if prefix == "R":
                is_section = heading.rstrip() in {f"## {section}" for section in PROFILE_SECTIONS}
                is_title = not in_profile_section and heading.startswith("# ")
                in_profile_section = in_profile_section or is_section
                if body.strip() or (heading.strip() and not (is_section or is_title)):
                    raise ValueError("profile contains text outside an approved rule record")
            continue
        match = re.fullmatch(rf"### ({prefix}-[1-9][0-9]*): (.+)", heading)
        if not match or match[1] in seen:
            raise ValueError("missing or duplicate record ID")
        seen.add(match[1])
        record_fields = fields(body, required)
        scope = record_fields["Applies"]
        keys = set()
        if scope != "all":
            for entry in re.split(r"\s*,\s*|\s+(?=(?:genre|platform|audience)=)", scope):
                key, separator, value = entry.partition("=")
                if not separator or key not in {"genre", "platform", "audience"} or not value.strip() or key in keys:
                    raise ValueError("invalid Applies scope")
                keys.add(key)
        if prefix == "R":
            if record_fields["Source"].casefold() == "none":
                raise ValueError("missing field Source")
            if any(line.strip() and line.partition(":")[0] not in RULE_FIELDS
                   for line in body.splitlines()):
                raise ValueError("profile contains text outside approved rule fields")
        if prefix == "O":
            if record_fields["Kind"] not in {"style", "structure"} or "genre" not in keys:
                raise ValueError("observations require style or structure and genre scope")
            if not re.fullmatch(r"candidate|rejected|approved as R-[1-9][0-9]*", record_fields["Status"]):
                raise ValueError("invalid observation Status")
            if not evidence(body):
                raise ValueError("observation requires a piece and delivery reference in Evidence")
        records.append((match[1], match[2], record_fields, body))
    return records


def evidence(body: str) -> set[tuple[str, str, str]]:
    block = body.partition("Evidence:\n")[2].partition("\nCounter-evidence:")[0]
    return set(re.findall(r"(?m)^- ([a-z0-9-]+), (delivered-[1-9][0-9]*): (\S[^\n]*)$", block))


def propose(root: Path, args: argparse.Namespace) -> None:
    text = _read_safely(root / "observations.md", PIECE_LIMIT)
    records = parse_records(text, "O", OBSERVATION_FIELDS)
    rejected = [
        (entry["Kind"], entry["Applies"], {(piece, delivery) for piece, delivery, _ in evidence(body)})
        for _, _, entry, body in records
        if entry["Status"] == "rejected"
    ]
    for identifier, title, entry, body in records:
        if entry["Status"] != "candidate" or entry["Counter-evidence"] != "none":
            continue
        examples = evidence(body)
        deliveries = {(piece, delivery) for piece, delivery, _ in examples}
        if any(
            entry["Kind"] == kind and entry["Applies"] == scope and deliveries <= references
            for kind, scope, references in rejected
        ):
            continue
        if len(examples) >= 3 and len({piece for piece, _, _ in examples}) >= 2:
            print(f"{identifier} \t{title} \t{entry['Applies']}")
            return


def git_tracking(root: Path, shared_profile: bool) -> str | None:
    if shutil.which("git") is None:
        return "Git tracking check skipped (Git unavailable)"
    probe = subprocess.run(
        ["git", "-C", str(root.parent), "rev-parse", "--show-toplevel"],
        text=True, capture_output=True, check=False,
    )
    if probe.returncode:
        # A Git error inside a repository must not pass as an outside-Git check.
        if any((folder / ".git").exists() for folder in (root.parent, *root.parent.parents)):
            raise ValueError("could not inspect Git worktree")
        return "Git tracking check skipped (outside a Git worktree)"
    top = Path(probe.stdout.strip())
    prefix = root.relative_to(top).as_posix()
    tracked = subprocess.run(
        ["git", "--literal-pathspecs", "-C", str(top), "ls-files", "-z", "--", prefix],
        capture_output=True, text=True, check=True,
    )
    allowed = f"{prefix}/profile.md" if shared_profile else None
    if any(path and path != allowed for path in tracked.stdout.split("\0")):
        raise ValueError("Git tracks private memory files")
    return None


def check(root: Path, args: argparse.Namespace) -> None:
    require_ignore(root)
    profile = _read_safely(root / "profile.md", PROFILE_MAX_BYTES)
    for section in PROFILE_SECTIONS:
        if not re.search(rf"(?m)^## {section}\s*$", profile):
            raise ValueError(f"profile is missing {section}")
    parse_records(profile, "R", RULE_FIELDS)
    observations = root / "observations.md"
    if observations.exists() or observations.is_symlink():
        parse_records(_read_safely(observations, PIECE_LIMIT), "O", OBSERVATION_FIELDS)
    pieces = checked_memory_directory(root / "pieces")
    if pieces.is_dir():
        for piece in pieces.iterdir():
            if piece.is_dir() or piece.is_symlink():
                brief_fields(_read_safely(piece_directory(root, piece.name) / "brief.md", PIECE_LIMIT))
    if args.shared_profile and args.location != "project":
        raise ValueError("only a project profile can be shared")
    skipped = git_tracking(root, args.shared_profile)
    if skipped:
        print(skipped)
    print("Memory check passed")


def reset(root: Path, args: argparse.Namespace) -> None:
    if not args.confirm:
        raise ValueError("reset requires explicit confirmation with --confirm")
    if root.exists():
        shutil.rmtree(root)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--location", choices=("author", "project"), default="project")
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="Project lookup start")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("init")
    for name in ("snapshot", "diff"):
        command = commands.add_parser(name)
        command.add_argument("slug")
        command.add_argument("delivered" if name == "snapshot" else "edited", type=Path)
        command.add_argument("--version", type=int)
        command.add_argument("--correspondence", action="store_true")
        if name == "snapshot":
            command.add_argument("--brief", type=Path)
            command.add_argument("--keep-message", action="store_true")
        else:
            command.add_argument("--author-only", type=Path)
            command.add_argument("--edited-author-only", type=Path)
    commands.add_parser("propose")
    commands.add_parser("check").add_argument("--shared-profile", action="store_true")
    commands.add_parser("reset").add_argument("--confirm", action="store_true")
    args = parser.parse_args(argv)
    try:
        root = memory_root(args)
        if args.command == "init":
            init(root)
        else:
            actions = {"snapshot": snapshot, "diff": compare, "check": check, "propose": propose, "reset": reset}
            actions[args.command](root, args)
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
