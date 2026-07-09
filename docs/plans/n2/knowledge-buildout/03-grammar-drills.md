# 03 Grammar Drills：语法训练材料

## Objective

把语法学习页转成可练习的题型材料，覆盖 N2 的文法选择、语序排列、近义辨析和长句结构判断。

## Non-Goals

- 不做整套模拟题。
- 不复制商业题库。
- 不把练习写成只有答案、没有解析的列表。

## Scope

新增或更新：

- `n2/knowledge/grammar/drills/index.md`
- `n2/knowledge/grammar/drills/choice.md`
- `n2/knowledge/grammar/drills/word-order.md`
- `n2/knowledge/grammar/drills/confusions.md`
- `n2/knowledge/grammar/drills/long-sentence.md`

每题最少包含：

```text
题目：
选项或排序块：
答案：
为什么：
错误选项陷阱：
回流：
```

## Acceptance Criteria

- 至少 80 道文法选择题。
- 至少 40 道语序题。
- 至少 40 道近义辨析题。
- 至少 20 道长句结构判断题。
- 每题都能回流到一个 grammar 页面或 `n2/exam/timing.md`。
- 每种题型至少抽检 10 题，错误率低于 5%。

## Validation

```bash
find n2/knowledge/grammar/drills -maxdepth 1 -type f | sort
rg -n "题目：|答案：|为什么：|错误选项陷阱：|回流：" n2/knowledge/grammar/drills
python3 - <<'PY'
from pathlib import Path
targets={
  'choice.md':80,
  'word-order.md':40,
  'confusions.md':40,
  'long-sentence.md':20,
}
issues=[]
for name, minimum in targets.items():
    text=(Path('n2/knowledge/grammar/drills')/name).read_text(encoding='utf-8')
    count=text.count('题目：')
    if count < minimum:
        issues.append((name, count, minimum))
print(issues)
raise SystemExit(1 if issues else 0)
PY
```

同时运行 Markdown 链接检查和 `git diff --check`。

## Failure Signals

- 题目没有解析。
- 错误选项没有说明陷阱。
- 错题无法回流到具体知识点。
- 语序题没有拆块逻辑，只给最终顺序。

## Result

MVP Validated。

已新增 `n2/knowledge/grammar/drills/`，把 119 张 core 语法卡转成 180 道训练题：

| 题型 | 文件 | 数量 |
|---|---|---:|
| 文法选择 | `choice.md` | 80 |
| 语序排列 | `word-order.md` | 40 |
| 近义辨析 | `confusions.md` | 40 |
| 长句结构判断 | `long-sentence.md` | 20 |

每题包含题目、选项或排序块、答案、为什么、错误选项陷阱和回流。长句结构题按 5 个语法主线均衡抽样，每页 4 题。

抽检中发现并修正了两个问题：`か～ないかのうちに` 的语序切块不自然，以及长句结构题初版过度集中在结构页。修正后每类抽检 10 题未发现缺字段、缺答案或缺回流。

剩余风险：当前题目是 v1 训练材料，不是仿真真题。错误选项陷阱仍偏模板化，后续应结合真实错题继续改写。
