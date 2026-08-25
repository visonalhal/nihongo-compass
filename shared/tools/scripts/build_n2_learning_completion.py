#!/usr/bin/env python3
"""Validate the hand-authored N2 Knowledge contract.

The former generator produced full tables, route indexes, per-card quizzes and
source metadata inside ``n2/knowledge``.  Those outputs are intentionally
retired.  This command is now read-only and prevents the legacy structure from
returning.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
KNOWLEDGE_ROOT = ROOT / "n2/knowledge"

LESSONS = {
    "grammar": [
        "00-foundation.md",
        "01-time-phase-state.md",
        "02-condition-assumption.md",
        "03-cause-result-purpose.md",
        "04-contrast-concession.md",
        "05-possibility-tendency-risk.md",
        "06-obligation-prohibition-necessity.md",
        "07-evaluation-degree-limit.md",
        "08-basis-viewpoint-target-scope.md",
        "09-discourse-flow.md",
    ],
    "moji-goi": [
        "01-reading-orthography.md",
        "02-affixes-morphemes.md",
        "03-compound-verbs.md",
        "04-semantic-contrasts.md",
        "05-collocations-register.md",
        "06-fixed-expressions.md",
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

LEGACY_DIRS = [
    KNOWLEDGE_ROOT / "grammar/full",
    KNOWLEDGE_ROOT / "grammar/drills",
    KNOWLEDGE_ROOT / "moji-goi/n2-full",
    KNOWLEDGE_ROOT / "moji-goi/word-formation",
]
RETIRED_DATA_FILES = [
    ROOT / "shared/vocab/data/formation-families.csv",
    ROOT / "shared/vocab/data/word-formation-overrides.csv",
    ROOT / "n2/progress/vocab-recall.csv",
]

FORBIDDEN_NOISE = re.compile(
    r"来源：|状态：|priority|考试信号：|听力信号：|错题回流：|^- 回流：|"
    r"hanabira-n2-|shared/(?:community|vocab)/",
    re.MULTILINE,
)
FORBIDDEN_QUIZ_HINTS = (
    "填入表示“除非”的形式",
    "填入表示最低条件",
    "要突出折腾后的结果",
    "填表示主动目的的形式",
    "要表达相对标准",
    "要带责备",
    "表示反复倾向",
    "表示轻微状态",
    "表示性质印象",
    "填入警告坏结果的形式",
    "表示理论可能",
    "表达规范判断",
    "表示程度",
    "否定过强概括",
    "表示能吃但有所保留",
    "表示越早越稳妥",
    "表示事实远非",
    "表示相应调整",
    "突出突然开始",
    "表示全部读完",
    "表示持续",
    "突出努力完成成果",
)
MARKDOWN_LINK = re.compile(r"\[[^\]]+\]\(([^)#]+\.md)(?:#[^)]+)?\)")


def expected_markdown_files() -> set[Path]:
    files = {KNOWLEDGE_ROOT / "README.md"}
    for domain, lessons in LESSONS.items():
        domain_root = KNOWLEDGE_ROOT / domain
        files.add(domain_root / "index.md")
        files.update(domain_root / lesson for lesson in lessons)
    return files


def validate_knowledge() -> list[str]:
    issues: list[str] = []
    expected = expected_markdown_files()
    actual = set(KNOWLEDGE_ROOT.rglob("*.md"))

    for path in sorted(expected - actual):
        issues.append(f"missing Knowledge file: {path.relative_to(ROOT)}")
    for path in sorted(actual - expected):
        issues.append(f"unexpected Knowledge file: {path.relative_to(ROOT)}")

    for legacy_dir in LEGACY_DIRS:
        legacy_pages = sorted(legacy_dir.glob("*.md")) if legacy_dir.exists() else []
        for path in legacy_pages:
            issues.append(f"legacy generated page still exists: {path.relative_to(ROOT)}")

    for path in RETIRED_DATA_FILES:
        if path.exists():
            issues.append(f"retired route data still exists: {path.relative_to(ROOT)}")

    for domain, lessons in LESSONS.items():
        for filename in lessons:
            path = KNOWLEDGE_ROOT / domain / filename
            if not path.exists():
                continue
            text = path.read_text(encoding="utf-8")
            relative = path.relative_to(ROOT)
            required_once = ["## 本课小结", "## 小测", "## 答案"]
            for heading in required_once:
                count = text.count(heading)
                if count != 1:
                    issues.append(f"{relative}: expected one {heading!r}, found {count}")
            if "> 小结：" not in text:
                issues.append(f"{relative}: missing summary-first learning unit")
            if text.find("## 小测") > text.find("## 答案"):
                issues.append(f"{relative}: answers must follow quiz")
            quiz_start = text.find("## 小测")
            answer_start = text.find("## 答案")
            if 0 <= quiz_start < answer_start:
                quiz = text[quiz_start:answer_start]
                for hint in FORBIDDEN_QUIZ_HINTS:
                    if hint in quiz:
                        issues.append(
                            f"{relative}: quiz leaks target label {hint!r}"
                        )

    for path in sorted(actual):
        text = path.read_text(encoding="utf-8")
        relative = path.relative_to(ROOT)
        match = FORBIDDEN_NOISE.search(text)
        if match:
            issues.append(f"{relative}: forbidden Knowledge noise {match.group(0)!r}")
        for link in MARKDOWN_LINK.findall(text):
            target = (path.parent / link).resolve()
            if not target.exists():
                issues.append(f"{relative}: broken Markdown link {link}")

    return issues


def check_completion() -> None:
    issues = validate_knowledge()
    if issues:
        raise SystemExit("\n".join(issues))
    print(
        "N2 Knowledge contract check passed: "
        "22 lessons, 3 indexes, no legacy pages or route data"
    )


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Read-only validator for the hand-authored N2 Knowledge lessons."
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="validate the canonical Knowledge structure (default behavior)",
    )
    parser.parse_args()
    check_completion()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
