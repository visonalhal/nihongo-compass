#!/usr/bin/env python3
"""Fetch and validate community JLPT N2 metadata snapshots."""

from __future__ import annotations

import argparse
import base64
import csv
import json
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Iterable


ROOT = Path(__file__).resolve().parents[3]
COMMUNITY_ROOT = Path(__file__).resolve().parents[1]
COMMUNITY_DIR = COMMUNITY_ROOT / "data"
SOURCES_JSON = COMMUNITY_DIR / "sources.json"
GRAMMAR_RAW = COMMUNITY_DIR / "grammar" / "raw" / "hanabira" / "n2.json"
GRAMMAR_NORMALIZED = COMMUNITY_DIR / "grammar" / "normalized.csv"
HANABIRA_VOCAB_RAW = COMMUNITY_DIR / "vocab" / "raw" / "hanabira" / "n2.json"
BLUSKYO_VOCAB_RAW = COMMUNITY_DIR / "vocab" / "raw" / "bluskyo" / "n2_vocab_cleaned.csv"
VOCAB_SOURCE_VOTES = COMMUNITY_DIR / "vocab" / "source-votes.csv"
FORMAL_VOCAB_SOURCE_VOTES = ROOT / "shared" / "vocab" / "data" / "source-votes.csv"
USER_AGENT = "nihongo-n2-compass-community-metadata/1.0"


SOURCE_DEFS = {
    "hanabira-grammar-n2": {
        "id": "hanabira-grammar-n2",
        "level": "N2",
        "kind": "grammar",
        "repo": "tristcoil/hanabira.org-japanese-content",
        "ref": "main",
        "path": "grammar_json/grammar_ja_N2_full_alphabetical_0001.json",
        "local_path": GRAMMAR_RAW,
        "license": "Creative Commons; credit Hanabira.org; see https://hanabira.org/about",
        "usage_boundary": "Primary N2 grammar metadata source; not an official JLPT range.",
    },
    "hanabira-vocab-n2": {
        "id": "hanabira-vocab-n2",
        "level": "N2",
        "kind": "vocab",
        "repo": "tristcoil/hanabira.org",
        "ref": "main",
        "path": "backend/express/json_data/wordsTanos_openai_JLPT_N2_tanos_vocab_list.json",
        "local_path": HANABIRA_VOCAB_RAW,
        "license": "Creative Commons/Tanos-derived; see Hanabira repository README.",
        "usage_boundary": "N2 vocabulary candidate cross-check only; do not replace open-anki.",
    },
    "bluskyo-vocab-n2": {
        "id": "bluskyo-vocab-n2",
        "level": "N2",
        "kind": "vocab",
        "repo": "Bluskyo/JLPT_Vocabulary",
        "ref": "main",
        "path": "data/vocab/parsedData/n2_vocab_cleaned.csv",
        "local_path": BLUSKYO_VOCAB_RAW,
        "license": "MIT repository; Tanos data under CC BY by Jonathan Waller.",
        "usage_boundary": "N2 vocabulary candidate cross-check only; contains word/reading, no meanings.",
    },
}

GRAMMAR_FIELDS = (
    "grammar_id",
    "level",
    "title",
    "pattern",
    "meaning_en",
    "formation",
    "example_count",
    "source_id",
    "review_status",
)

SOURCE_VOTE_FIELDS = (
    "expression",
    "reading",
    "level",
    "source_id",
    "source_level",
    "source_kind",
    "confidence",
    "note",
)

ROMAJI_SUFFIX_RE = re.compile(r"\s*\([A-Za-z0-9~ .,_+-]+\)\s*$")


def relative(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def github_contents_url(source: dict[str, object]) -> str:
    repo = str(source["repo"])
    path = urllib.parse.quote(str(source["path"]))
    ref = urllib.parse.quote(str(source["ref"]))
    return f"https://api.github.com/repos/{repo}/contents/{path}?ref={ref}"


def github_blob_url(source: dict[str, object]) -> str:
    repo = str(source["repo"])
    path = str(source["path"])
    ref = str(source["ref"])
    return f"https://github.com/{repo}/blob/{ref}/{path}"


def fetch_contents(source: dict[str, object]) -> tuple[bytes, dict[str, object]]:
    url = github_contents_url(source)
    request = urllib.request.Request(
        url,
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": USER_AGENT,
        },
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        metadata = json.load(response)
    if metadata.get("encoding") != "base64":
        raise ValueError(f"{source['id']} did not return base64 file content")
    content = base64.b64decode(str(metadata["content"]))
    return content, metadata


def source_record(source: dict[str, object], metadata: dict[str, object]) -> dict[str, str]:
    local_path = source["local_path"]
    assert isinstance(local_path, Path)
    return {
        "id": str(source["id"]),
        "level": str(source["level"]),
        "kind": str(source["kind"]),
        "repo": str(source["repo"]),
        "ref": str(source["ref"]),
        "path": str(source["path"]),
        "source_url": github_blob_url(source),
        "download_url": str(metadata.get("download_url") or ""),
        "api_url": github_contents_url(source),
        "blob_sha": str(metadata.get("sha") or ""),
        "license": str(source["license"]),
        "usage_boundary": str(source["usage_boundary"]),
        "local_path": relative(local_path),
    }


def read_sources() -> dict[str, dict[str, str]]:
    if not SOURCES_JSON.exists():
        return {}
    with SOURCES_JSON.open(encoding="utf-8") as handle:
        data = json.load(handle)
    return {row["id"]: row for row in data}


def write_sources(records: Iterable[dict[str, str]]) -> None:
    existing = read_sources()
    for record in records:
        existing[record["id"]] = record
    ordered = [existing[source_id] for source_id in SOURCE_DEFS if source_id in existing]
    SOURCES_JSON.parent.mkdir(parents=True, exist_ok=True)
    with SOURCES_JSON.open("w", encoding="utf-8") as handle:
        json.dump(ordered, handle, ensure_ascii=False, indent=2)
        handle.write("\n")


def fetch_source(source_id: str, force: bool = False) -> dict[str, str]:
    source = SOURCE_DEFS[source_id]
    local_path = source["local_path"]
    assert isinstance(local_path, Path)
    content, metadata = fetch_contents(source)
    local_path.parent.mkdir(parents=True, exist_ok=True)
    if force or not local_path.exists():
        local_path.write_bytes(content)
    return source_record(source, metadata)


def load_json_list(path: Path) -> list[dict[str, object]]:
    with path.open(encoding="utf-8") as handle:
        data = json.load(handle)
    if not isinstance(data, list):
        raise ValueError(f"{relative(path)} is not a JSON list")
    if not all(isinstance(row, dict) for row in data):
        raise ValueError(f"{relative(path)} contains non-object rows")
    return data


def clean(value: object) -> str:
    return str(value or "").strip()


def grammar_pattern(title: str) -> str:
    return ROMAJI_SUFFIX_RE.sub("", title).strip()


def write_grammar_normalized() -> None:
    if not GRAMMAR_RAW.exists():
        return
    rows = load_json_list(GRAMMAR_RAW)
    GRAMMAR_NORMALIZED.parent.mkdir(parents=True, exist_ok=True)
    with GRAMMAR_NORMALIZED.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=GRAMMAR_FIELDS)
        writer.writeheader()
        for index, row in enumerate(rows, start=1):
            examples = row.get("examples", [])
            writer.writerow(
                {
                    "grammar_id": f"hanabira-n2-{index:04d}",
                    "level": "N2",
                    "title": clean(row.get("title")),
                    "pattern": grammar_pattern(clean(row.get("title"))),
                    "meaning_en": clean(row.get("short_explanation")),
                    "formation": clean(row.get("formation")),
                    "example_count": len(examples) if isinstance(examples, list) else 0,
                    "source_id": "hanabira-grammar-n2",
                    "review_status": "raw",
                }
            )


def hanabira_vocab_votes() -> list[dict[str, str]]:
    if not HANABIRA_VOCAB_RAW.exists():
        return []
    rows = load_json_list(HANABIRA_VOCAB_RAW)
    votes = []
    for row in rows:
        expression = clean(row.get("vocabulary_original"))
        reading = clean(row.get("vocabulary_simplified"))
        if not expression or not reading:
            continue
        votes.append(
            {
                "expression": expression,
                "reading": reading,
                "level": "N2",
                "source_id": "hanabira-vocab-n2",
                "source_level": "C",
                "source_kind": "jlpt_candidate",
                "confidence": "0.55",
                "note": "Hanabira Tanos-derived N2 candidate; not an official JLPT range.",
            }
        )
    return votes


def bluskyo_vocab_votes() -> list[dict[str, str]]:
    if not BLUSKYO_VOCAB_RAW.exists():
        return []
    votes = []
    with BLUSKYO_VOCAB_RAW.open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            expression = clean(row.get("Kanji"))
            reading = clean(row.get("Reading"))
            if not expression or not reading:
                continue
            votes.append(
                {
                    "expression": expression,
                    "reading": reading,
                    "level": "N2",
                    "source_id": "bluskyo-vocab-n2",
                    "source_level": "C",
                    "source_kind": "jlpt_candidate",
                    "confidence": "0.50",
                    "note": "Bluskyo cleaned Tanos N2 candidate; no meanings.",
                }
            )
    return votes


def write_vocab_source_votes() -> None:
    votes = hanabira_vocab_votes() + bluskyo_vocab_votes()
    if not votes:
        return
    seen = set()
    deduped = []
    for vote in votes:
        key = (vote["expression"], vote["reading"], vote["source_id"])
        if key in seen:
            continue
        seen.add(key)
        deduped.append(vote)
    VOCAB_SOURCE_VOTES.parent.mkdir(parents=True, exist_ok=True)
    with VOCAB_SOURCE_VOTES.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=SOURCE_VOTE_FIELDS)
        writer.writeheader()
        writer.writerows(deduped)


def require_fields(row: dict[str, object], required: Iterable[str], label: str, issues: list[str]) -> None:
    for field in required:
        if field not in row:
            issues.append(f"{label} missing field {field}")


def validate_sources_json(issues: list[str]) -> None:
    if not SOURCES_JSON.exists():
        issues.append(f"{relative(SOURCES_JSON)} is missing")
        return
    try:
        with SOURCES_JSON.open(encoding="utf-8") as handle:
            rows = json.load(handle)
    except Exception as exc:  # pragma: no cover - message path
        issues.append(f"{relative(SOURCES_JSON)} is invalid JSON: {exc}")
        return
    if not isinstance(rows, list):
        issues.append(f"{relative(SOURCES_JSON)} is not a list")
        return
    by_id = {row.get("id"): row for row in rows if isinstance(row, dict)}
    for source_id in SOURCE_DEFS:
        row = by_id.get(source_id)
        if not row:
            issues.append(f"{relative(SOURCES_JSON)} missing source {source_id}")
            continue
        for field in ("license", "repo", "path", "blob_sha", "usage_boundary", "local_path"):
            if not clean(row.get(field)):
                issues.append(f"{source_id} missing {field}")


def validate_grammar(issues: list[str]) -> None:
    if not GRAMMAR_RAW.exists():
        issues.append(f"{relative(GRAMMAR_RAW)} is missing")
        return
    try:
        rows = load_json_list(GRAMMAR_RAW)
    except Exception as exc:
        issues.append(str(exc))
        return
    if not 180 <= len(rows) <= 220:
        issues.append(f"{relative(GRAMMAR_RAW)} expected about 191 rows, got {len(rows)}")
    required = ("title", "short_explanation", "long_explanation", "formation", "examples")
    for index, row in enumerate(rows, start=1):
        require_fields(row, required, f"grammar row {index}", issues)
    if not GRAMMAR_NORMALIZED.exists():
        issues.append(f"{relative(GRAMMAR_NORMALIZED)} is missing")
        return
    with GRAMMAR_NORMALIZED.open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        normalized = list(reader)
    if tuple(reader.fieldnames or ()) != GRAMMAR_FIELDS:
        issues.append(f"{relative(GRAMMAR_NORMALIZED)} has unexpected header")
    if len(normalized) != len(rows):
        issues.append(f"{relative(GRAMMAR_NORMALIZED)} row count does not match raw grammar")
    for index, row in enumerate(normalized, start=2):
        for field in ("grammar_id", "title", "pattern", "meaning_en", "source_id"):
            if not clean(row.get(field)):
                issues.append(f"{relative(GRAMMAR_NORMALIZED)}:{index} missing {field}")


def validate_hanabira_vocab(issues: list[str]) -> None:
    if not HANABIRA_VOCAB_RAW.exists():
        issues.append(f"{relative(HANABIRA_VOCAB_RAW)} is missing")
        return
    try:
        rows = load_json_list(HANABIRA_VOCAB_RAW)
    except Exception as exc:
        issues.append(str(exc))
        return
    if not 1750 <= len(rows) <= 1900:
        issues.append(f"{relative(HANABIRA_VOCAB_RAW)} expected about 1835 rows, got {len(rows)}")
    required = ("vocabulary_original", "vocabulary_simplified", "vocabulary_english", "p_tag")
    for index, row in enumerate(rows, start=1):
        require_fields(row, required, f"hanabira vocab row {index}", issues)


def validate_bluskyo_vocab(issues: list[str]) -> None:
    if not BLUSKYO_VOCAB_RAW.exists():
        issues.append(f"{relative(BLUSKYO_VOCAB_RAW)} is missing")
        return
    with BLUSKYO_VOCAB_RAW.open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        rows = list(reader)
    if reader.fieldnames != ["Kanji", "Reading"]:
        issues.append(f"{relative(BLUSKYO_VOCAB_RAW)} header must be Kanji,Reading")
    if not 1750 <= len(rows) <= 1900:
        issues.append(f"{relative(BLUSKYO_VOCAB_RAW)} expected about 1846 rows, got {len(rows)}")


def validate_source_votes(issues: list[str]) -> None:
    if not VOCAB_SOURCE_VOTES.exists():
        issues.append(f"{relative(VOCAB_SOURCE_VOTES)} is missing")
        return
    with VOCAB_SOURCE_VOTES.open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        rows = list(reader)
    if tuple(reader.fieldnames or ()) != SOURCE_VOTE_FIELDS:
        issues.append(f"{relative(VOCAB_SOURCE_VOTES)} has unexpected header")
    for index, row in enumerate(rows, start=2):
        if not clean(row.get("expression")) or not clean(row.get("reading")):
            issues.append(f"{relative(VOCAB_SOURCE_VOTES)}:{index} has empty expression or reading")
        if row.get("source_id") not in {"hanabira-vocab-n2", "bluskyo-vocab-n2"}:
            issues.append(f"{relative(VOCAB_SOURCE_VOTES)}:{index} has unexpected source_id")
    if FORMAL_VOCAB_SOURCE_VOTES.exists():
        formal = FORMAL_VOCAB_SOURCE_VOTES.read_text(encoding="utf-8")
        for source_id in ("hanabira-vocab-n2", "bluskyo-vocab-n2"):
            if source_id in formal:
                issues.append(f"{relative(FORMAL_VOCAB_SOURCE_VOTES)} contains community source {source_id}")


def validate_all() -> list[str]:
    issues: list[str] = []
    validate_sources_json(issues)
    validate_grammar(issues)
    validate_hanabira_vocab(issues)
    validate_bluskyo_vocab(issues)
    validate_source_votes(issues)
    return issues


def selected_sources(source: str) -> list[str]:
    if source == "all":
        return list(SOURCE_DEFS)
    return [source]


def main() -> int:
    parser = argparse.ArgumentParser(description="Fetch community JLPT N2 metadata snapshots.")
    parser.add_argument("--source", choices=("all", *SOURCE_DEFS.keys()), default="all")
    parser.add_argument("--force", action="store_true", help="overwrite existing raw metadata snapshots")
    parser.add_argument("--check", action="store_true", help="validate local snapshots without network or writes")
    args = parser.parse_args()

    if args.check:
        issues = validate_all()
        if issues:
            for issue in issues:
                print(f"community metadata issue: {issue}", file=sys.stderr)
            return 1
        print("community metadata check passed")
        return 0

    records = [fetch_source(source_id, force=args.force) for source_id in selected_sources(args.source)]
    write_sources(records)
    write_grammar_normalized()
    write_vocab_source_votes()

    issues = validate_all()
    if issues:
        for issue in issues:
            print(f"community metadata issue: {issue}", file=sys.stderr)
        return 1
    print("fetched community metadata")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
