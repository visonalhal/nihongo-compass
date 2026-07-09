# 第 12 轮：错题闭环

## 目标

错题本不能只是记录答案，必须反向驱动数据、分类和学习页修正。

## 实现策略

1. 扩展 `11-error-log.md` 错误类型：
   - `VOCAB-MEANING`
   - `VOCAB-READING`
   - `VOCAB-GROUP`
   - `GRAMMAR-CONN`
   - `GRAMMAR-NUANCE`
   - `READING-LOGIC`
   - `LISTENING-TRAP`
2. 每个错误类型绑定回看路径。
3. 连续错 3 次触发专项复习。
4. `10-practice.md` 增加专项入口。
5. 错题中发现词汇数据错误时，必须回到数据源或 known issues，不手改生成页。

## 验证策略

人工演练：

1. 模拟一个词义错题。
2. 模拟一个语法接续错题。
3. 模拟一个听力最终决定错题。
4. 确认每个错题都能定位到下一步动作。

文档检查：

```bash
rg -n "VOCAB-MEANING|GRAMMAR-CONN|READING-LOGIC|LISTENING-TRAP|连续错 3 次|专项" 10-practice.md 11-error-log.md
```

## 通过标准

- 错题类型覆盖词汇、语法、阅读、听力。
- 每类错误有明确回看路径。
- 错题能驱动数据或学习页修正。

## 执行结果

- `11-error-log.md` 已扩展错误类型：
  - `VOCAB-MEANING`
  - `VOCAB-READING`
  - `VOCAB-GROUP`
  - `GRAMMAR-CONN`
  - `GRAMMAR-NUANCE`
  - `READING-LOGIC`
  - `LISTENING-TRAP`
- 每个错误类型已绑定优先回看路径和下一步动作。
- 已定义连续错 3 次规则：停止混合刷题，进入专项。
- `10-practice.md` 已新增专项入口。
- 错题发现词汇数据错误时，明确回到 `data/vocab/manual-meanings.csv`、`data/vocab/known-issues.csv`、`data/vocab/taxonomy.csv` 或 `data/vocab/review-status.csv`，不手改生成页。

## 演练记录

| 演练 | 错误类型 | 闭环动作 |
|---|---|---|
| 词义/题型错题：`変更` 听成旧时间 | `VOCAB-MEANING` / `LISTENING-TRAP` | `python3 scripts/vocab_query.py word 変更`，确认 `exam_signal`；缺信号时补 `review-status.csv`。 |
| 语法接续错题：`駅に着いた（　）、電話してください` | `GRAMMAR-CONN` / `COND` | 回 `grammar/06-condition-concession.md`，确认请求句不用 `と`，动作完成后下一步用 `たら`。 |
| 听力最终决定错题：`それなら午後にしましょう` | `LISTENING-TRAP` | 回 `08-listening.md` 最终决定训练卡，标出 `それなら` 后的新安排。 |

## 验证记录

```bash
rg -n "VOCAB-MEANING|GRAMMAR-CONN|READING-LOGIC|LISTENING-TRAP|连续错 3 次|专项" 10-practice.md 11-error-log.md
```

结果：通过，有匹配。

```bash
python3 - <<'PY'
import re
from pathlib import Path
root = Path('.')
missing = []
for p in [Path('10-practice.md'), Path('11-error-log.md')]:
    text = p.read_text(encoding='utf-8')
    for m in re.finditer(r'\[[^\]]+\]\(([^)#]+\.md)\)', text):
        target = (p.parent / m.group(1)).resolve()
        if not target.exists():
            missing.append((str(p), m.group(1)))
print(missing)
raise SystemExit(1 if missing else 0)
PY
```

结果：`[]`。

```bash
git diff --check
```

结果：通过。

## Checklist

- [x] 已扩展错题类型。
- [x] 每个错误类型有回看路径。
- [x] 已定义连续错 3 次规则。
- [x] `10-practice.md` 有专项入口。
- [x] 已演练词义错题闭环。
- [x] 已演练语法错题闭环。
- [x] 已演练听力错题闭环。
- [x] 已完成本轮文档检查。
