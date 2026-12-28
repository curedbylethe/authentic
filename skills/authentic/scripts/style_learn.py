#!/usr/bin/env python3
"""Describe writing in author-selected samples and propose preferences for review."""

from __future__ import annotations

import argparse
import json
import os
import re
import stat
import statistics
import sys
import tempfile
from collections import Counter
from pathlib import Path
from typing import Any, Sequence

SUPPORTED_EXTENSIONS = {".md", ".mdx", ".markdown", ".txt"}
MAX_SAMPLE_BYTES = 2 * 1024 * 1024

STOPWORDS = frozenset(
    "a about above after again against all also am an and any are as at "
    "be because been before being below between both but by can could did do does "
    "doing down during each few for from further had has have having he her here "
    "hers him his how i if in into is it its itself just me more "
    "most my no nor not now of off on once only or other our ours "
    "out over own same she should so some such than that the their theirs them "
    "then there these they this those through to too under until up very was we "
    "were what when where which while who why will with would you your yours "
    .split()
)

FIRST_PERSON_TERMS = frozenset("i i'd i'll i'm i've me mine my myself our ours ourselves us we we'd we'll we're we've".split())
PUNCTUATION = {
    "em_dash": "—",
    "en_dash": "–",
    "hyphen": "-",
    "semicolon": ";",
    "colon": ":",
    "parentheses": "()",
}
FRONTMATTER = re.compile(r"\A---[ \t]*\n(.*?)\n---[ \t]*(?:\n|\Z)", re.DOTALL)
ORIGIN = re.compile(r"^[ \t]*Origin[ \t]*:[ \t]*(.*)$", re.IGNORECASE | re.MULTILINE)
PRIVATE_METADATA = re.compile(
    r"^[ \t]*(?:Genre[ \t]*:[ \t]*['\"]?correspondence|"
    r"Retention[ \t]*:[ \t]*['\"]?none)\b",
    re.IGNORECASE | re.MULTILINE,
)
WORD = re.compile(r"[^\W_]+(?:['’][^\W_]+)*", re.UNICODE)


def collect_sample_paths(inputs: Sequence[str | Path]) -> tuple[list[Path], list[str]]:
    """Collect supported files in a stable order and skip symlinks."""
    warnings = []
    found = {}
    for item in inputs:
        path = Path(item)
        candidates = sorted(path.rglob("*")) if path.is_dir() and not path.is_symlink() else [path]
        for candidate in candidates:
            if candidate.is_symlink():
                warnings.append(f"Skipped symlinked sample: {candidate}")
            elif candidate.is_file() and candidate.suffix.lower() in SUPPORTED_EXTENSIONS:
                resolved = candidate.resolve()
                if any(
                    part.casefold() == ".authentic" and next_part.casefold() != "samples"
                    for part, next_part in zip(resolved.parts, resolved.parts[1:])
                ):
                    continue
                found.setdefault(resolved, candidate)
    return [found[key] for key in sorted(found)], warnings


def read_sample(path: Path) -> str:
    """Read bounded UTF-8 data from a regular file and enforce sample origin."""
    if path.is_symlink():
        raise ValueError("refusing symlinked sample")
    flags = os.O_RDONLY | getattr(os, "O_BINARY", 0)
    flags |= getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    with os.fdopen(os.open(path, flags), "rb") as stream:
        info = os.fstat(stream.fileno())
        if not stat.S_ISREG(info.st_mode):
            raise ValueError("sample must be a regular file")
        if info.st_size > MAX_SAMPLE_BYTES:
            raise ValueError("sample exceeds the size limit")
        data = stream.read(MAX_SAMPLE_BYTES + 1)
    if len(data) > MAX_SAMPLE_BYTES:
        raise ValueError("sample exceeds the size limit")
    content = data.decode("utf-8-sig").replace("\r\n", "\n").replace("\r", "\n")
    frontmatter = FRONTMATTER.match(content)
    header = frontmatter[1] if frontmatter else content.split("\n\n", 1)[0]
    if PRIVATE_METADATA.search(header):
        raise ValueError("private or correspondence text cannot be analyzed as a sample")
    origins = ORIGIN.findall(header)
    for origin in origins:
        value = origin.split("#", 1)[0].strip().strip("\"'").casefold()
        if value != "author":
            raise ValueError("only Origin: author samples can be analyzed")
    if frontmatter:
        return content[frontmatter.end():]
    return ORIGIN.sub("", content, count=len(origins)) if origins else content


def strip_to_plain_text(content: str) -> str:
    """Keep authored prose and remove common markup, quotes, and code."""
    content = re.sub(r"(?ms)^ {0,3}(`{3,}|~{3,})[^\n]*\n.*?(?:^ {0,3}\1[ \t]*$|\Z)", "", content)
    content = re.sub(r"<!--.*?(?:-->|\Z)", "", content, flags=re.DOTALL)
    content = re.sub(r"(?m)^[ \t]*>.*$|^[ \t]*[-*_]{3,}[ \t]*$", "", content)
    content = re.sub(r"`+[^`\n]*`+", "", content)
    content = re.sub(r"<[^>]+>", "", content)
    content = re.sub(r"!\[[^\]\n]{0,300}\]\([^)\n]{0,1000}\)", "", content)
    content = re.sub(r"\[([^\]\n]{1,300})\]\([^)\n]{1,1000}\)", r"\1", content)
    content = re.sub(r"(?m)^\s{0,3}#{1,6}[ \t]+|^[ \t]*[-*+][ \t]+", "", content)
    return content.strip()


def signature_phrases(samples: Sequence[str], limit: int = 12) -> list[dict[str, Any]]:
    """Find contiguous phrases used at least three times across two samples."""
    uses: Counter[tuple[str, ...]] = Counter()
    sample_counts: Counter[tuple[str, ...]] = Counter()
    for sample in samples:
        counts: Counter[tuple[str, ...]] = Counter()
        for sentence in re.split(r"[.!?\n]+", sample):
            tokens = WORD.findall(sentence.casefold())
            for size in (2, 3):
                for index in range(len(tokens) - size + 1):
                    phrase = tuple(tokens[index:index + size])
                    if len(set(phrase)) > 1 and not STOPWORDS.intersection(phrase):
                        counts[phrase] += 1
        uses.update(counts)
        sample_counts.update(counts.keys())

    typical = [phrase for phrase in uses if uses[phrase] >= 3 and sample_counts[phrase] >= 2]
    ranked = sorted(typical, key=lambda phrase: (-uses[phrase], len(phrase), phrase))
    return [
        {
            "phrase": " ".join(phrase),
            "count": uses[phrase],
            "samples": sample_counts[phrase],
            "ngram_size": len(phrase),
        }
        for phrase in ranked[:limit]
    ]


def _lengths(groups: Sequence[str]) -> list[int]:
    counts = [len(WORD.findall(group)) for group in groups]
    return [count for count in counts if count]


def _summarize_lengths(counts: list[int]) -> dict[str, int | float]:
    return {
        "mean_words": round(statistics.mean(counts), 2) if counts else 0,
        "median_words": statistics.median(counts) if counts else 0,
    }


def learn_style(inputs: Sequence[str | Path], min_posts: int = 5) -> dict[str, Any]:
    """Return descriptive metrics and review-only proposals for the sample corpus."""
    paths, warnings = collect_sample_paths(inputs)
    texts = []
    files = []
    for path in paths:
        try:
            texts.append(strip_to_plain_text(read_sample(path)))
            files.append(str(path))
        except (OSError, ValueError) as exc:
            warnings.append(f"Skipped sample {path}: {exc}")

    if len(files) < min_posts:
        warnings.append(f"Only {len(files)} sample(s) supplied. Recommended minimum is {min_posts}.")

    words = [word for sample in texts for word in WORD.findall(sample.casefold())]
    if not words:
        warnings.append("No analyzable words found in the sample corpus.")
    sentences = [length for sample in texts for length in _lengths(re.split(r"[.!?]+", sample))]
    paragraphs = [length for sample in texts for length in _lengths(re.split(r"\n[ \t]*\n", sample))]
    first_person = sum(word.replace("’", "'") in FIRST_PERSON_TERMS for word in words)
    unique = len(set(words))

    punctuation = {
        label: sum(sample.count(char) for sample in texts for char in chars)
        for label, chars in PUNCTUATION.items()
    }
    proposals = []
    if punctuation["em_dash"]:
        proposals.append({
            "kind": "style",
            "observation": "The author uses em dashes in the supplied samples.",
            "suggestion": "Preserve intentional em dashes in this kind of writing.",
            "occurrences": punctuation["em_dash"],
            "samples": sum("—" in sample for sample in texts),
        })

    return {
        "sample": {
            "post_count": len(files),
            "min_recommended": min_posts,
            "files": files,
            "warnings": warnings,
        },
        "sentence_length": {
            **_summarize_lengths(sentences),
            "burstiness_variance": round(statistics.pvariance(sentences), 2) if sentences else 0,
            "sentence_count": len(sentences),
        },
        "vocabulary": {
            "ttr": round(unique / len(words), 3) if words else 0,
            "total_words": len(words),
            "unique_words": unique,
        },
        "rates": {
            "first_person_per_1k_words": round(first_person * 1000 / len(words), 2) if words else 0,
        },
        "paragraph_lengths": {
            **_summarize_lengths(paragraphs),
            "paragraph_count": len(paragraphs),
        },
        "punctuation": punctuation,
        "signature_phrases": signature_phrases(texts),
        "proposals": proposals,
    }


def render_json(profile: dict[str, Any]) -> str:
    return json.dumps(profile, indent=2, sort_keys=True, ensure_ascii=False) + "\n"


def render_markdown(profile: dict[str, Any]) -> str:
    sample = profile["sample"]
    sentence = profile["sentence_length"]
    paragraphs = profile["paragraph_lengths"]
    vocabulary = profile["vocabulary"]
    phrases = [
        f"- `{item['phrase']}` ({item['count']} uses across {item['samples']} samples)"
        for item in profile["signature_phrases"]
    ]
    proposals = [
        f"- {item['observation']} {item['suggestion']}"
        for item in profile["proposals"]
    ]
    return "\n".join([
        "## Sample Style Observations",
        "",
        f"{sample['post_count']} sample(s). Author approval is required for any rule.",
        "",
        f"- Sentence length averages {sentence['mean_words']} words.",
        f"- Paragraph length averages {paragraphs['mean_words']} words.",
        f"- Vocabulary includes {vocabulary['unique_words']} distinct words across {vocabulary['total_words']} words.",
        "",
        "### Punctuation",
        "",
        *(f"- {label.replace('_', ' ').capitalize()} ({count})" for label, count in profile["punctuation"].items()),
        "",
        "### Signature Phrases",
        "",
        *(phrases or ["- No phrases met the recurrence threshold."]),
        "",
        "### Proposals for Review",
        "",
        *(proposals or ["- None."]),
        "",
    ])


def write_report(path: Path, text: str) -> None:
    if path.is_symlink():
        raise ValueError("refusing symlinked output")
    if path.parent.resolve().name.casefold() == ".authentic" and path.name.casefold() == "profile.md":
        raise ValueError("sample reports cannot be written to an approved profile")
    fd, temporary = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            stream.write(text)
        os.replace(temporary, path)
    finally:
        Path(temporary).unlink(missing_ok=True)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="+", help="Author-selected sample files or directories")
    parser.add_argument("--min", type=int, default=5, help="Minimum sample count before warning")
    parser.add_argument("--output", type=Path, help="Write the report to this file")
    parser.add_argument("--format", choices=("json", "markdown"), default="json")
    args = parser.parse_args(argv)
    missing = [path for path in args.paths if not Path(path).exists()]
    if missing:
        parser.error(f"sample path missing: {', '.join(missing)}")

    profile = learn_style(args.paths, min_posts=args.min)
    for warning in profile["sample"]["warnings"]:
        print(f"Warning: {warning}", file=sys.stderr)
    if not profile["vocabulary"]["total_words"]:
        print("Error: no analyzable author text. No report was written.", file=sys.stderr)
        return 1

    rendered = render_markdown(profile) if args.format == "markdown" else render_json(profile)
    if args.output is None:
        print(rendered, end="")
    else:
        try:
            write_report(args.output, rendered)
        except (OSError, ValueError) as exc:
            print(f"Error: {exc}", file=sys.stderr)
            return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
