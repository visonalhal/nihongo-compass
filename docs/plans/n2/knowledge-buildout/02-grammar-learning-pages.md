# 02 Grammar Learning Pages：语法学习页

## Objective

把 `curation.csv` 中的 core 语法转成可学习页面。重点不是覆盖全部 191 条，而是让核心语法能被复习、做题和回流错题。

## Non-Goals

- 不把 Hanabira 英文解释直接翻译粘贴。
- 不追求一次写完全部 reference 项。
- 不改词汇数据。
- 不写模拟考试记录。

## Scope

更新或新增：

- `n2/knowledge/grammar/01-structure-forms.md`
- `n2/knowledge/grammar/02-logic-connectors.md`
- `n2/knowledge/grammar/03-evaluation-limit.md`
- `n2/knowledge/grammar/04-discourse-connectors.md`
- `n2/knowledge/grammar/05-formal-written-register.md`
- `n2/knowledge/grammar/06-pattern-index.md`

每个核心语法卡统一字段：

```text
来源：
接续：
核心判断：
语义边界：
考试信号：
易混：
例句：
小测：
错题回流：
```

## Acceptance Criteria

- 每个 target 文件开头写清本页解决的考试判断问题。
- 每个 target 文件至少包含 8 个 core 语法卡，除非 curation 中该组不足 8 条。
- 所有 core 语法卡都有 `来源`，可回到 `hanabira-n2-xxxx` 或人工来源。
- 所有 core 语法卡都有中文 `核心判断`、`考试信号` 和 `小测`。
- 每页至少有 3 组易混对照。
- `06-pattern-index.md` 能列出 191 条语法的去向和状态。

## Validation

```bash
rg -n "来源：|接续：|核心判断：|考试信号：|小测：|错题回流：" n2/knowledge/grammar
rg -n "hanabira-n2-[0-9]{4}" n2/knowledge/grammar
python3 - <<'PY'
from pathlib import Path
required=['来源：','接续：','核心判断：','考试信号：','小测：','错题回流：']
issues=[]
for p in Path('n2/knowledge/grammar').glob('0[1-6]-*.md'):
    text=p.read_text(encoding='utf-8')
    if p.name == '06-pattern-index.md':
        continue
    for field in required:
        if field not in text:
            issues.append((str(p), field))
print(issues)
raise SystemExit(1 if issues else 0)
PY
```

同时运行 Markdown 链接检查和 `git diff --check`。

## Failure Signals

- 页面只是一张语法表，没有练习和错题回流。
- 大量英文 explanation 被直接搬进知识页。
- `source` 不可追踪。
- 易混点没有对比，只有孤立解释。

## Result

MVP Validated。

已把 `curation.csv` 中 119 条 core 语法写入 5 个学习页，并生成 191 条全量去向索引。每张 core 卡包含来源、接续、核心判断、语义边界、考试信号、易混、例句、小测和错题回流。

本轮同时修正了生成后的高风险例句错配，包括 `それで/それでも`、`すると/からすると`、`うちに/か～ないかのうちに`、`つつ/つつある`、`したがって/にしたがって`、`限り/に限り`、`次第/次第で` 等包含关系误伤。

剩余风险：本轮达到的是 v1 学习可用，不是最终定稿。部分 `核心判断` 和 `小测` 仍偏模板化，需要在 [03-grammar-drills.md](03-grammar-drills.md) 中通过选择题、语序题和近义辨析继续压实。
