"""Exact checks for Authentic's frozen fixtures and captured run artifacts."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from decimal import Decimal
from pathlib import Path

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures"
NUMBER = re.compile(r"(?<!\d)\d+(?:(?:[.,-])\d+)*")
PLACEHOLDER = re.compile(
    r"\[(?:YOUR EXPERIENCE|TODO|TBD|INSERT|PLACEHOLDER)\b[^\]\n]*\]"
    r"|\{\{[^{}\n]+\}\}|\b(?:TODO|TBD)\b"
)
BLOG_FURNITURE = re.compile(
    r"^\s*(?:[#>*_ -]+\s*)?(?:key takeaways|faq|meta description|"
    r"related reads|seo (?:title|description)|(?:estimated )?reading time)\b",
    re.IGNORECASE | re.MULTILINE,
)
HEADING = re.compile(r"^ {0,3}#{1,6}(?:[ \t]|$)|^.*\S.*\n {0,3}(?:=+|-+)[ \t]*$",
                     re.MULTILINE)
TECHNICAL_CONDITIONS = {
    "benchmark result and workload": (
        r"\b6\.20*\s*(?:ms|milliseconds)\b", r"\b5(?:\.0+)?\s*(?:ms|milliseconds)\b",
        r"\b(?:single|one)[- ]writer\b", r"\b(?:no|without) concurrent .*?readers\b",
    ),
    "field result and workload": (
        r"\b41(?:\.0+)?\s*(?:ms|milliseconds)\b",
        r"(?:\b(?:above|over)\s+(?:a\s+)?|>\s*)4(?:\.0+)?\s*(?:ms|milliseconds)\b",
        r"checkpoint contention", r"\bmixed\b|continuous dashboard readers",
    ),
}
FRONTMATTER = re.compile(r"\A---[ \t]*\r?\n.*?^(?:---|\.\.\.)[ \t]*(?:\r?\n|$)",
                         re.MULTILINE | re.DOTALL)
ORDERED_MARKER = re.compile(r"^[ \t]*(?:>[ \t]*)*\d+[.)][ \t]+", re.MULTILINE)
UNKNOWN = r"\b(?:unknown|unconfirmed|unrecorded|not recorded|never recorded|unmeasured)\b"


def number_value(token: str) -> Decimal | str:
    """Compare scalar values while leaving dates and versions as identifiers."""
    if re.fullmatch(r"\d{1,3}(?:,\d{3})+(?:\.\d+)?", token):
        token = token.replace(",", "")
    return Decimal(token) if re.fullmatch(r"\d+(?:\.\d+)?", token) else token


def source_fidelity(fixture: str, output: str) -> list[str]:
    """Check selected claim anchors and source numbers, not semantic entailment."""
    directory = FIXTURES / fixture
    if fixture == "technical-article":
        sources = sorted((directory / "sources").glob("*.md"))
    elif fixture == "engineering-retrospective":
        sources = [directory / "notes.md"]
    else:
        return []

    allowed = {number_value(token) for path in sources
               for token in NUMBER.findall(path.read_text(encoding="utf-8"))}
    output = ORDERED_MARKER.sub("", FRONTMATTER.sub("", output))
    added = sorted({token for token in NUMBER.findall(output) if number_value(token) not in allowed})
    errors = [f"numbers absent from source pack: {', '.join(added)}"] if added else []
    if fixture == "technical-article":
        for label, conditions in TECHNICAL_CONDITIONS.items():
            if not all(re.search(pattern, output, re.IGNORECASE) for pattern in conditions):
                errors.append(f"missing evidence anchors for {label}")
        if not re.search(r"\b(?:conflict|disagree|differ|contrast|whereas|while)\w*\b",
                         output, re.IGNORECASE):
            errors.append("missing explicit comparison of the two source results")
    else:
        for fact, date in (("lock-wait", "2026-11-04"), ("duplicate-job", "2026-10-19")):
            if not any(fact in sentence.lower() and date in sentence
                       and re.search(UNKNOWN, sentence, re.IGNORECASE)
                       for sentence in re.split(r"[.!?\n]", output)):
                errors.append(f"gap not explicitly marked unknown: {fact} on {date}")
    return errors


def genre_leakage(fixture: str, output: str) -> list[str]:
    if fixture not in {"email-reply", "reddit-post"}:
        return []
    if BLOG_FURNITURE.search(output) or (fixture == "reddit-post" and HEADING.search(output)):
        return [f"{fixture}: unexpected publishing structure"]
    return []


def forbidden_markers(fixture: str, output: str) -> list[str]:
    metadata = json.loads((FIXTURES / fixture / "metadata.json").read_text(encoding="utf-8"))
    return [f"{fixture}: forbidden output marker #{index}"
            for index, marker in enumerate(metadata.get("forbidden_outputs", []), 1)
            if marker.casefold() in output.casefold()]


def unresolved_placeholders(output: str) -> list[str]:
    return ["unresolved drafting placeholder"] if PLACEHOLDER.search(output) else []


def outside_scope(original: bytes, revised: bytes, mode: str, offset: int | None) -> list[str]:
    if mode == "section":
        title_end = original.find(b"\n")
        start = re.match(rb"(?:\r?\n)+", original[title_end:]) if title_end >= 0 else None
        section = re.search(rb"(?m)^## What changed\r?$", original)
        if start is None or section is None:
            return ["original lacks the fixture's title and section boundary"]
        opening = title_end + start.end()
        closing = section.start()
        trimmed = original[opening:closing].rstrip(b"\r\n")
        if not trimmed or b"\n\n" in trimmed.replace(b"\r\n", b"\n"):
            return ["original lacks the fixture's single opening paragraph"]
        prefix, suffix = original[:opening], original[opening + len(trimmed):]
    elif mode == "add":
        if offset is None or not 0 <= offset <= len(original):
            return ["add requires an original byte offset within the file"]
        prefix, suffix = original[:offset], original[offset:]
    else:
        raise ValueError(f"unsupported scope: {mode}")

    target_end = len(revised) - len(suffix)
    if not (revised.startswith(prefix) and revised.endswith(suffix)
            and target_end > len(prefix)):
        return [f"{mode}: no nonempty edit at target or bytes changed outside target"]
    if mode == "section" and revised == original:
        return ["section: opening paragraph was not revised"]
    return []


def unchanged_source(before: bytes, after: bytes) -> list[str]:
    if hashlib.sha256(before).digest() != hashlib.sha256(after).digest():
        return ["read-only task changed the source bytes"]
    return []


def finding_quotes(draft: str, quotes: list[str]) -> list[str]:
    return [f"finding #{index} lacks a verbatim quotation from the draft"
            for index, quote in enumerate(quotes, 1)
            if not quote.strip() or quote not in draft]


def bytes_loaded(files: list[Path], limit: int) -> list[str]:
    size = sum(path.stat().st_size for path in files if path.is_file())
    if not files or any(not path.is_file() for path in files):
        return ["load manifest must contain existing files"]
    return [f"loaded {size} bytes, limit is {limit}"] if size > limit else []


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="check", required=True)

    draft = commands.add_parser("draft", help="check a fixture deliverable")
    draft.add_argument("fixture", choices=sorted(path.parent.name for path in
                                                 FIXTURES.glob("*/metadata.json")))
    draft.add_argument("output", type=Path)

    scope = commands.add_parser("scope", help="check a section rewrite or insertion")
    scope.add_argument("mode", choices=("section", "add"))
    scope.add_argument("original", type=Path)
    scope.add_argument("revised", type=Path)
    scope.add_argument("--offset", type=int, help="byte offset in the original for add")

    readonly = commands.add_parser("unchanged", help="compare two source snapshots by hash")
    readonly.add_argument("before", type=Path)
    readonly.add_argument("after", type=Path)

    review = commands.add_parser("quotes", help="check a JSON array with one quote per finding")
    review.add_argument("draft", type=Path)
    review.add_argument("quotes", type=Path)

    load = commands.add_parser("load", help="sum every guidance file read in one run")
    load.add_argument("budget", choices=("simple", "article"))
    load.add_argument("files", nargs="+", type=Path)

    args = parser.parse_args()
    try:
        if args.check == "draft":
            output = args.output.read_text(encoding="utf-8")
            fixture = args.fixture
            errors = (source_fidelity(fixture, output) + genre_leakage(fixture, output)
                      + forbidden_markers(fixture, output) + unresolved_placeholders(output))
        elif args.check == "scope":
            errors = outside_scope(args.original.read_bytes(), args.revised.read_bytes(),
                                   args.mode, args.offset)
        elif args.check == "unchanged":
            errors = unchanged_source(args.before.read_bytes(), args.after.read_bytes())
        elif args.check == "quotes":
            quotes = json.loads(args.quotes.read_text(encoding="utf-8"))
            if not isinstance(quotes, list) or not all(isinstance(item, str) for item in quotes):
                parser.error("quotes must be a JSON array of strings")
            errors = finding_quotes(args.draft.read_bytes().decode("utf-8"), quotes)
        else:
            errors = bytes_loaded(args.files, 24_576 if args.budget == "simple" else 61_440)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))

    for error in errors:
        print(f"FAIL: {error}")
    if not errors:
        print(f"PASS: {args.check}")
    return int(bool(errors))


if __name__ == "__main__":
    raise SystemExit(main())
