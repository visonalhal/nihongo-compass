#!/usr/bin/env python3
"""Query the local JLPT vocabulary CSV and generated Markdown locations."""

from __future__ import annotations

import argparse
import csv
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Sequence


ROOT = Path(__file__).resolve().parents[3]
VOCAB_ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = VOCAB_ROOT / "data" / "jlpt-n2-n3-n4-n5.csv"
KNOWN_ISSUES_PATH = VOCAB_ROOT / "data" / "known-issues.csv"
SOURCE_VOTES_PATH = VOCAB_ROOT / "data" / "source-votes.csv"
RAW_DIR = VOCAB_ROOT / "data" / "raw" / "open-anki-jlpt-decks"
VOCAB_DIR = VOCAB_ROOT / "generated"
ROOT_GENERATED_FILES = (VOCAB_DIR / "kanji.md",)

DISPLAY_FIELDS = (
    "expression",
    "reading",
    "level",
    "seen_in_levels",
    "candidate_levels",
    "meaning_zh",
    "meaning_en",
    "dict_gloss",
    "pos_guess",
    "pos",
    "inflection_type",
    "study_domain",
    "semantic_group",
    "scene",
    "priority",
    "source",
    "source_refs",
    "exam_signal",
    "mnemonic_zh",
    "confusion_note",
    "review_status",
    "issue_tags",
    "needs_review",
)


@dataclass(frozen=True)
class Entry:
    row: dict[str, str]
    csv_line: int


@dataclass(frozen=True)
class KnownIssue:
    row: dict[str, str]
    csv_line: int


@dataclass(frozen=True)
class SourceVote:
    row: dict[str, str]
    csv_line: int


def split_variants(value: str) -> set[str]:
    normalized = value.replace("、", ";").replace("；", ";")
    return {part.strip() for part in normalized.split(";") if part.strip()}


def read_entries(path: Path = DATA_PATH) -> list[Entry]:
    with path.open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        return [Entry(row=row, csv_line=index) for index, row in enumerate(reader, start=2)]


def read_known_issues(path: Path = KNOWN_ISSUES_PATH) -> list[KnownIssue]:
    if not path.exists():
        return []
    with path.open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        return [KnownIssue(row=row, csv_line=index) for index, row in enumerate(reader, start=2)]


def read_source_votes(path: Path = SOURCE_VOTES_PATH) -> list[SourceVote]:
    if not path.exists():
        return []
    with path.open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        return [SourceVote(row=row, csv_line=index) for index, row in enumerate(reader, start=2)]


def match_word(entry: Entry, query: str) -> bool:
    expression = entry.row.get("expression", "")
    return query == expression or query in split_variants(expression)


def match_reading(entry: Entry, query: str) -> bool:
    reading = entry.row.get("reading", "")
    return query == reading or query in split_variants(reading)


def filter_entries(entries: Sequence[Entry], mode: str, values: Sequence[str]) -> list[Entry]:
    if not values:
        return []
    if mode == "word":
        query = values[0]
        exact = [entry for entry in entries if match_word(entry, query)]
        return exact or [entry for entry in entries if query in entry.row.get("expression", "")]
    if mode == "reading":
        query = values[0]
        exact = [entry for entry in entries if match_reading(entry, query)]
        return exact or [entry for entry in entries if query in entry.row.get("reading", "")]
    if mode == "domain":
        query = values[0]
        return [entry for entry in entries if entry.row.get("study_domain") == query]
    if mode == "group":
        if len(values) == 1:
            group = values[0]
            return [entry for entry in entries if entry.row.get("semantic_group") == group]
        domain, group = values[0], values[1]
        return [
            entry
            for entry in entries
            if entry.row.get("study_domain") == domain and entry.row.get("semantic_group") == group
        ]
    if mode == "pos":
        query = values[0]
        return [entry for entry in entries if entry.row.get("pos_guess") == query]
    raise ValueError(f"unsupported mode: {mode}")


def filter_issues(issues: Sequence[KnownIssue], tag: str) -> list[KnownIssue]:
    return [issue for issue in issues if issue.row.get("issue_tag") == tag]


def entry_matches_issue(issue: KnownIssue, entry: Entry) -> bool:
    expression = issue.row.get("expression", "")
    reading = issue.row.get("reading", "")
    if not expression or expression.endswith(".md"):
        return False
    if not match_word(entry, expression):
        return False
    return not reading or match_reading(entry, reading)


def source_vote_matches_entry(vote: SourceVote, entry: Entry) -> bool:
    expression = vote.row.get("expression", "")
    reading = vote.row.get("reading", "")
    if not expression or not match_word(entry, expression):
        return False
    return not reading or match_reading(entry, reading)


def raw_location(entry: Entry) -> str:
    source = entry.row.get("source", "")
    if ":" not in source:
        return "-"
    _source_name, filename = source.split(":", 1)
    raw_path = RAW_DIR / filename
    if not raw_path.exists():
        return str(raw_path.relative_to(ROOT))
    expression = entry.row.get("expression", "")
    reading = entry.row.get("reading", "")
    with raw_path.open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        for line_no, row in enumerate(reader, start=2):
            if row.get("expression") == expression and row.get("reading") == reading:
                return f"{raw_path.relative_to(ROOT)}:{line_no}"
    return str(raw_path.relative_to(ROOT))


def generated_markdown_files() -> list[Path]:
    files = sorted(VOCAB_DIR.glob("**/*.md"))
    files.extend(path for path in ROOT_GENERATED_FILES if path.exists())
    return files


def generated_locations(entry: Entry, limit: int = 8) -> list[str]:
    expression = entry.row.get("expression", "")
    reading = entry.row.get("reading", "")
    markers = {f"| {expression} | {reading} |"}
    locations: list[str] = []
    for path in generated_markdown_files():
        text = path.read_text(encoding="utf-8")
        if not any(marker in text for marker in markers):
            continue
        locations.append(str(path.relative_to(ROOT)))
        if len(locations) >= limit:
            break
    return locations


def format_entry(entry: Entry) -> str:
    lines = [
        f"- csv: {DATA_PATH.relative_to(ROOT)}:{entry.csv_line}",
        f"  raw: {raw_location(entry)}",
    ]
    for field in DISPLAY_FIELDS:
        value = entry.row.get(field, "")
        lines.append(f"  {field}: {value or '-'}")
    locations = generated_locations(entry)
    lines.append("  generated:")
    if locations:
        lines.extend(f"    - {location}" for location in locations)
    else:
        lines.append("    - -")
    lines.append("  source_votes:")
    source_votes = [vote for vote in read_source_votes() if source_vote_matches_entry(vote, entry)]
    if source_votes:
        for vote in source_votes:
            lines.append(
                "    - "
                f"{SOURCE_VOTES_PATH.relative_to(ROOT)}:{vote.csv_line} "
                f"{vote.row.get('source')} "
                f"[{vote.row.get('source_level')}/{vote.row.get('source_kind')}] "
                f"confidence={vote.row.get('confidence')} "
                f"note={vote.row.get('note')}"
            )
    else:
        lines.append("    - -")
    return "\n".join(lines)


def format_issue(issue: KnownIssue, entries: Sequence[Entry]) -> str:
    lines = [
        f"- issue: {KNOWN_ISSUES_PATH.relative_to(ROOT)}:{issue.csv_line}",
        f"  expression: {issue.row.get('expression') or '-'}",
        f"  reading: {issue.row.get('reading') or '-'}",
        f"  issue_tag: {issue.row.get('issue_tag') or '-'}",
        f"  status: {issue.row.get('status') or '-'}",
        f"  expected: {issue.row.get('expected') or '-'}",
        f"  reason: {issue.row.get('reason') or '-'}",
        "  entries:",
    ]
    matches = [entry for entry in entries if entry_matches_issue(issue, entry)]
    if matches:
        for entry in matches:
            lines.append(f"    - {DATA_PATH.relative_to(ROOT)}:{entry.csv_line}")
    else:
        lines.append("    - -")
    return "\n".join(lines)


def format_results(matches: Sequence[Entry], limit: int) -> str:
    shown = matches if limit == 0 else matches[:limit]
    lines = [f"matches: {len(matches)}"]
    if limit and len(matches) > limit:
        lines.append(f"showing: {limit} (use --limit 0 for all)")
    for entry in shown:
        lines.append(format_entry(entry))
    return "\n\n".join(lines)


def format_issue_results(matches: Sequence[KnownIssue], entries: Sequence[Entry], limit: int) -> str:
    shown = matches if limit == 0 else matches[:limit]
    lines = [f"matches: {len(matches)}"]
    if limit and len(matches) > limit:
        lines.append(f"showing: {limit} (use --limit 0 for all)")
    for issue in shown:
        lines.append(format_issue(issue, entries))
    return "\n\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Query local JLPT vocabulary data.")
    parser.add_argument("--limit", type=int, default=25, help="maximum rows to print; 0 prints all")
    subparsers = parser.add_subparsers(dest="mode", required=True)
    for mode in ("word", "reading", "domain", "pos"):
        sub = subparsers.add_parser(mode)
        sub.add_argument("--limit", type=int, dest="command_limit", help="maximum rows to print; 0 prints all")
        sub.add_argument("value")
    group = subparsers.add_parser("group")
    group.add_argument("--limit", type=int, dest="command_limit", help="maximum rows to print; 0 prints all")
    group.add_argument("values", nargs="+", help="semantic group, or domain followed by semantic group")
    issue = subparsers.add_parser("issue")
    issue.add_argument("--limit", type=int, dest="command_limit", help="maximum rows to print; 0 prints all")
    issue.add_argument("value", help="known issue tag, e.g. bad_translation or pos_error")
    return parser


def main(argv: Iterable[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(list(argv) if argv is not None else None)
    entries = read_entries()
    limit = args.command_limit if getattr(args, "command_limit", None) is not None else args.limit
    if args.mode == "issue":
        matches = filter_issues(read_known_issues(), args.value)
        print(format_issue_results(matches, entries, limit))
        return 0 if matches else 1
    values = args.values if args.mode == "group" else [args.value]
    matches = filter_entries(entries, args.mode, values)
    print(format_results(matches, limit))
    return 0 if matches else 1


if __name__ == "__main__":
    raise SystemExit(main())
