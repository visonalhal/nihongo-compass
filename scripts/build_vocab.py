#!/usr/bin/env python3
"""Build and validate clean N2 core + N5-N3 foundation vocab pages.

Source CSVs:
- vocab/data/n2-core.csv          -> vocab/n2/{index,01..05}.md
- vocab/data/foundation-n5-n3.csv -> vocab/foundation/{index,n5,n4,n3}.md
- Both                            -> vocab/README.md
"""

from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VOCAB_ROOT = ROOT / "vocab"
DATA_ROOT = VOCAB_ROOT / "data"

N2_BOOKS = [
    ("01-reading-abstract", "01 · 阅读高频抽象词与逻辑概念", "长文读解拉分第一优先级：因果、视角、变化、评价与结构。"),
    ("02-core-verbs", "02 · 核心动词与高频复合动词", "语法接续与阅读主谓定位核心：思考沟通、处理、变化与复合动词。"),
    ("03-adverbs-adjectives", "03 · 高频副词、形容词与拟态词", "文字词汇与语气呼应杀手：否定呼应副词、进阶形容词与拟态词。"),
    ("04-workplace-society", "04 · 职场、经济、制度与社会新闻", "商务听力与社会说明文高频词：业务流程、财务经济与公共制度。"),
    ("05-daily-life-nature", "05 · 心理、生活、自然与高频外来语", "日常沟通、情感表达、自然环境与高风险外来语。"),
]

FOUNDATION_LEVELS = [
    ("N5", "n5.md", "N5 基础词表", "起步核心词：日常称谓、基础动词、形容词与生活高频词。"),
    ("N4", "n4.md", "N4 基础词表", "进阶日常词：敬语起步、常见自他动词与生活表达。"),
    ("N3", "n3.md", "N3 基础词表", "N2 考前地基：中级阅读抽象词、核心动作动词与常用副词。"),
]


def load_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def render_n2_book(book_id: str, title: str, desc: str, rows: list[dict[str, str]]) -> str:
    groups: dict[str, list[dict[str, str]]] = defaultdict(list)
    for r in rows:
        groups[r["group"]].append(r)

    lines = [
        f"# {title}",
        "",
        "[词库总览](../README.md) · [N2 专项目录](index.md) · [文字・語彙精讲](../../moji-goi/index.md)",
        "",
        f"> [!abstract] 本册共 {len(rows)} 词",
        f"> {desc}",
        "",
    ]
    for group_name, items in groups.items():
        lines.extend([
            f"## {group_name}（{len(items)} 词）",
            "",
            "| 词形 | 读音 | 词性 | 中文释义 | 高频搭配 / 语境 |",
            "|---|---|---|---|---|",
        ])
        for it in items:
            lines.append(
                f"| **{it['expression']}** | {it['reading']} | {it['pos']} | {it['meaning_zh']} | {it['collocation']} |"
            )
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def render_n2_index(n2_rows: list[dict[str, str]]) -> str:
    counts = defaultdict(int)
    for r in n2_rows:
        counts[r["book"]] += 1

    lines = [
        "# N2 专项核心词表",
        "",
        "[词库总览](../README.md) · [N5–N3 基础词表](../foundation/index.md) · [首页](../../README.md)",
        "",
        f"> [!abstract] 纯 N2 高纯度精选（当前 {len(n2_rows)} 词，按提分优先级排序）",
        "> 剔除旧词库的 N5 污染与英文机翻错误，每词附准确词性、地道中文与带假名高频搭配。发现新高频词直接追加到 `vocab/data/n2-core.csv` 后运行 `python3 scripts/build_vocab.py` 即可同步。",
        "",
        "## 背诵顺序（按 N2 提分权重）",
        "",
        "| 顺序 | 分册 | 词数 | 主攻目标 |",
        "|---:|---|---:|---|",
    ]
    for idx, (book_id, title, desc) in enumerate(N2_BOOKS, 1):
        lines.append(f"| {idx} | [{title}]({book_id}.md) | {counts[book_id]} | {desc} |")
    lines.append("")
    return "\n".join(lines)


def render_foundation_level(level: str, title: str, desc: str, rows: list[dict[str, str]]) -> str:
    themes: dict[str, list[dict[str, str]]] = defaultdict(list)
    for r in rows:
        themes[r["theme"]].append(r)

    lines = [
        f"# {title}（{len(rows)} 词）",
        "",
        "[词库总览](../README.md) · [基础词表目录](index.md) · [N2 专项核心词表](../n2/index.md)",
        "",
        f"> [!abstract] {desc}",
        "> 按 6 大主题清晰分组，供 N2 备考期间快速查漏补缺。",
        "",
        "## 主题导航",
        "",
    ]
    for theme_name, items in sorted(themes.items()):
        heading = f"{theme_name}（{len(items)} 词）"
        anchor = heading.replace(" ", "-")
        lines.append(f"- [{theme_name}](#{anchor})：{len(items)} 词")
    lines.append("")

    for theme_name, items in sorted(themes.items()):
        lines.extend([
            f"## {theme_name}（{len(items)} 词）",
            "",
            "| 词形 | 读音 | 词性 | 中文释义 |",
            "|---|---|---|---|",
        ])
        for it in items:
            lines.append(
                f"| {it['expression']} | {it['reading']} | {it['pos']} | {it['meaning_zh']} |"
            )
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def render_foundation_index(rows: list[dict[str, str]]) -> str:
    counts = defaultdict(int)
    for r in rows:
        counts[r["level"]] += 1

    lines = [
        "# N2 之前完整基础词表（N5–N3）",
        "",
        "[词库总览](../README.md) · [N2 专项核心词表](../n2/index.md) · [首页](../../README.md)",
        "",
        f"> [!abstract] 完整 N5–N3 地基词库（共 {len(rows)} 词）",
        "> 已清理旧版读音括号杂音与明显机翻错误，按级别分册、每册统一按 6 大主题排序，专供查漏补缺。",
        "",
        "## 分级目录",
        "",
        "| 级别 | 分册 | 词数 | 定位 |",
        "|---|---|---:|---|",
    ]
    for level, filename, title, desc in FOUNDATION_LEVELS:
        lines.append(f"| {level} | [{title}]({filename}) | {counts[level]} | {desc} |")
    lines.append("")
    return "\n".join(lines)


def render_vocab_readme(n2_count: int, f_counts: dict[str, int]) -> str:
    total_f = sum(f_counts.values())
    return "\n".join([
        "# 词汇系统总览",
        "",
        "[返回首页](../README.md) · [文字・語彙 8 课精讲](../moji-goi/index.md)",
        "",
        "> [!abstract] 两套词表，各司其职",
        "> 1. **[N2 专项核心词表](n2/index.md)**：日常主背！按提分优先级排 5 册，零机翻、全假名搭配。",
        "> 2. **[N5–N3 完整基础词表](foundation/index.md)**：查漏补缺！清晰按级别分册，不再混排。",
        "",
        "## 目录结构",
        "",
        "| 入口 | 词数 | 用途 |",
        "|---|---:|---|",
        f"| [N2 专项核心词表](n2/index.md) | {n2_count} | N2 主背词表（5 册：阅读抽象 → 核心动词 → 副词形容词 → 职场社会 → 生活自然） |",
        f"| [N5–N3 完整基础词表](foundation/index.md) | {total_f} | 完整 N2 之前词表（N5: {f_counts['N5']} / N4: {f_counts['N4']} / N3: {f_counts['N3']}） |",
        "",
        "## 维护方式",
        "",
        "- 源数据位于 `vocab/data/n2-core.csv` 与 `vocab/data/foundation-n5-n3.csv`。",
        "- 修改源数据后运行 `python3 scripts/build_vocab.py` 重新生成页面，运行 `python3 scripts/build_vocab.py --check` 校验同步。",
        "",
    ])


def build_all(check_only: bool = False) -> list[str]:
    n2_rows = load_csv(DATA_ROOT / "n2-core.csv")
    foundation_rows = load_csv(DATA_ROOT / "foundation-n5-n3.csv")

    outputs: dict[Path, str] = {}

    by_book: dict[str, list[dict[str, str]]] = defaultdict(list)
    for r in n2_rows:
        by_book[r["book"]].append(r)

    outputs[VOCAB_ROOT / "n2/index.md"] = render_n2_index(n2_rows)
    for book_id, title, desc in N2_BOOKS:
        outputs[VOCAB_ROOT / f"n2/{book_id}.md"] = render_n2_book(
            book_id, title, desc, by_book[book_id]
        )

    by_level: dict[str, list[dict[str, str]]] = defaultdict(list)
    for r in foundation_rows:
        by_level[r["level"]].append(r)

    outputs[VOCAB_ROOT / "foundation/index.md"] = render_foundation_index(foundation_rows)
    for level, filename, title, desc in FOUNDATION_LEVELS:
        outputs[VOCAB_ROOT / f"foundation/{filename}"] = render_foundation_level(
            level, title, desc, by_level[level]
        )

    f_counts = {lvl: len(by_level[lvl]) for lvl, _, _, _ in FOUNDATION_LEVELS}
    outputs[VOCAB_ROOT / "README.md"] = render_vocab_readme(len(n2_rows), f_counts)

    issues: list[str] = []
    # Validate data cleanliness
    seen_n2: set[tuple[str, str]] = set()
    for i, r in enumerate(n2_rows, 2):
        key = (r["expression"], r["reading"])
        if key in seen_n2:
            issues.append(f"n2-core.csv:{i}: duplicate {key}")
        seen_n2.add(key)
        for col in ("book", "group", "expression", "reading", "pos", "meaning_zh", "collocation"):
            if not r[col].strip():
                issues.append(f"n2-core.csv:{i}: empty {col}")

    seen_f: set[tuple[str, str]] = set()
    for i, r in enumerate(foundation_rows, 2):
        key = (r["expression"], r["reading"])
        if key in seen_f:
            issues.append(f"foundation-n5-n3.csv:{i}: duplicate {key}")
        seen_f.add(key)
        for col in ("level", "theme", "pos", "expression", "reading", "meaning_zh"):
            if not r[col].strip():
                issues.append(f"foundation-n5-n3.csv:{i}: empty {col}")
        if "(かん)" in r["expression"] or "(かん)" in r["reading"]:
            issues.append(f"foundation-n5-n3.csv:{i}: uncleaned (かん) tag")

    for path, content in outputs.items():
        if check_only:
            if not path.exists() or path.read_text(encoding="utf-8") != content:
                issues.append(f"out of sync: {path.relative_to(ROOT)}")
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")

    return issues


def main() -> int:
    parser = argparse.ArgumentParser(description="Build or check Nihongo Compass vocab pages.")
    parser.add_argument("--check", action="store_true", help="verify generated pages match CSVs")
    args = parser.parse_args()

    issues = build_all(check_only=args.check)
    if issues:
        raise SystemExit("\n".join(issues))
    mode = "check passed" if args.check else "build complete"
    print(f"Vocab {mode}: N2 core (5 books) + Foundation (N5/N4/N3)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
