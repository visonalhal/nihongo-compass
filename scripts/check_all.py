#!/usr/bin/env python3
"""Full integrity validator for Nihongo Compass."""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build_vocab  # noqa: E402

LESSONS = {
    "grammar": [
        "00-foundation.md",
        "01-time-point-and-sequence.md",
        "02-trend-linkage-and-scope.md",
        "03-condition-assumption-regardless.md",
        "04-cause-result-purpose.md",
        "05-contrast-concession.md",
        "06-tendency-conjecture-difficulty.md",
        "07-obligation-constraint-no-choice.md",
        "08-emotion-degree-extremes.md",
        "09-limit-addition-partial-negation.md",
        "10-evaluation-essence.md",
        "11-basis-viewpoint-target.md",
        "12-discourse-and-listing.md",
    ],
    "moji-goi": [
        "01-reading-orthography.md",
        "02-affixes-morphemes.md",
        "03-compound-verbs.md",
        "04-semantic-contrasts.md",
        "05-collocations-register.md",
        "06-adverbs.md",
        "07-mimetics.md",
        "08-loanwords.md",
    ],
    "keigo": [
        "01-actor-relationship.md",
        "02-form-system.md",
        "03-speech-acts.md",
        "04-scenario-dialogues.md",
    ],
}

LINK_RE = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
KATA_FURI_RE = re.compile(r"[\u30a0-\u30ff]+\([\u3040-\u309f]+\)")
FORBIDDEN_NOISE = re.compile(
    r"^- (?:来源|状态|回流)：|priority|考试信号：|听力信号：|错题回流：|hanabira-n2-|shared/(?:community|vocab)/|n2/knowledge",
    re.MULTILINE,
)


def extract_headings(text: str) -> set[str]:
    headings: set[str] = set()
    for h in re.findall(r"^#{1,6}\s+(.+)$", text, re.M):
        clean = h.strip()
        headings.add(clean)
        headings.add(clean.replace(" ", "-"))
    return headings


def validate_all() -> list[str]:
    issues: list[str] = []

    # 1. Check expected lesson files (no missing, no stray)
    for domain, files in LESSONS.items():
        droot = ROOT / domain
        expected = {droot / "index.md"} | {droot / f for f in files}
        actual = set(droot.glob("*.md"))
        for p in sorted(expected - actual):
            issues.append(f"missing lesson: {p.relative_to(ROOT)}")
        for p in sorted(actual - expected):
            issues.append(f"unexpected file: {p.relative_to(ROOT)}")

        for fname in files:
            p = droot / fname
            if not p.exists():
                continue
            txt = p.read_text(encoding="utf-8")
            rel = p.relative_to(ROOT)
            for heading in ("## 本课小结", "## 小测", "## 答案"):
                if txt.count(heading) != 1:
                    issues.append(f"{rel}: expected 1x {heading!r}, got {txt.count(heading)}")
            if "小结：" not in txt:
                issues.append(f"{rel}: missing summary-first '小结：'")
            if txt.find("## 小测") > txt.find("## 答案"):
                issues.append(f"{rel}: answers must follow quiz")
            for m in KATA_FURI_RE.finditer(txt):
                issues.append(f"{rel}: katakana with furigana {m.group(0)!r}")

    # 2. Check all Markdown files in repo for broken links, broken anchors, forbidden noise
    md_files = [
        p for p in sorted(ROOT.rglob("*.md"))
        if ".obsidian" not in p.parts and ".git" not in p.parts
    ]
    heading_cache = {p.resolve(): extract_headings(p.read_text(encoding="utf-8")) for p in md_files}

    for p in md_files:
        txt = p.read_text(encoding="utf-8")
        rel = p.relative_to(ROOT)
        m = FORBIDDEN_NOISE.search(txt)
        if m:
            issues.append(f"{rel}: forbidden noise {m.group(0)!r}")
        for raw_link in LINK_RE.findall(txt):
            if raw_link.startswith(("http://", "https://", "mailto:")):
                continue
            if raw_link.startswith("#"):
                anchor = raw_link[1:]
                if anchor not in heading_cache[p.resolve()]:
                    issues.append(f"{rel}: broken internal anchor #{anchor}")
                continue
            file_part, _, anchor = raw_link.partition("#")
            target = (p.parent / file_part).resolve()
            if not target.exists():
                issues.append(f"{rel}: broken link {raw_link}")
            elif anchor and target in heading_cache:
                if anchor not in heading_cache[target]:
                    issues.append(f"{rel}: broken cross-file anchor {raw_link}")

    # 3. Check vocab generated pages match CSVs
    issues.extend(build_vocab.build_all(check_only=True))
    return issues


def main() -> int:
    issues = validate_all()
    if issues:
        raise SystemExit("\n".join(issues))
    print("Nihongo Compass check passed: 25 lessons, vocab synced, 0 broken links/anchors.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
