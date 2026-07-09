# 08 Full Grammar/Vocab Completion：全量语法和词汇完成验收

## Objective

把 N2 全量语法和 N2 全量词汇处理到可学习、可查、可回流、可验证的状态。

这轮补的是 01-07 没有完成的真实缺口：

- 语法不能只停在 119 条 core 和 191 条索引。
- 词汇不能只停在 150 个学习条目和 1809 个生成词表。

## Non-Goals

- 不把本轮产物当作 JLPT 官方范围。
- 不声称每个词都有真实错题例句。
- 不手改 `shared/vocab/generated/**` 生成页。
- 不把全量表替代 core 精读页；全量入口负责覆盖，精读页负责深学。

## Scope

新增或更新：

- `shared/tools/scripts/build_n2_learning_completion.py`
- `n2/knowledge/grammar/full/**`
- `n2/knowledge/moji-goi/n2-full/**`
- `shared/community/data/grammar/learning-zh-cache.csv`
- `shared/vocab/data/manual-meanings.csv`
- `shared/vocab/data/review-status.csv`
- `shared/tools/tests/test_n2_learning_completion.py`

同步更新入口：

- `README.md`
- `n2/dashboard.md`
- `n2/knowledge/README.md`
- `n2/knowledge/grammar/index.md`
- `n2/knowledge/moji-goi/index.md`

## Acceptance Criteria

- Hanabira N2 grammar 191 条全部进入 `n2/knowledge/grammar/full/**`。
- 每条语法都有来源、接续、核心判断、语义边界、考试信号、易混、例句、小测和错题回流。
- `shared/vocab/data/jlpt-n2-n3-n4-n5.csv` 中 1809 个 N2 词全部进入 `n2/knowledge/moji-goi/n2-full/**`。
- N2 full 词汇页必须按学习域和小类分节，不能退回单个 `阅读抽象词` 大表。
- N2 词义不再出现旧待审标记、英文残留或已知坏翻译片段。
- N2 词全部 `review_status=reviewed` 且 `needs_review=no`。
- 入口文档明确区分 core 精读页和 full 全量入口。

## Validation

```bash
python3 shared/tools/scripts/build_n2_learning_completion.py --check
python3 -m unittest shared/tools/tests/test_n2_learning_completion.py
python3 shared/vocab/scripts/build_vocab.py --check
python3 -m unittest shared/vocab/tests/test_build_vocab.py
git diff --check
```

Markdown 链接检查：

```bash
python3 - <<'PY'
import re
from pathlib import Path
missing=[]
for p in Path('.').rglob('*.md'):
    text=p.read_text(encoding='utf-8')
    for m in re.finditer(r'\[[^\]]+\]\(([^)#]+\.md)\)', text):
        target=(p.parent / m.group(1)).resolve()
        if not target.exists():
            missing.append((str(p), m.group(1)))
for item in missing:
    print(item)
raise SystemExit(1 if missing else 0)
PY
```

## Failure Signals

- 语法 ID 只出现在索引，不出现在学习卡片。
- 词汇只在 `shared/vocab/generated/all.md` 出现，没有 N2 专属学习入口。
- N2 词仍有 `needs_review=yes`。
- `build_vocab.py --check` 不拦截旧待审标记。
- dashboard 仍写“首批内容已建”，没有反映全量完成状态。

## Result

Release Ready。

已完成全量语法和全量词汇学习化：

- 191 条 N2 语法全部进入 `n2/knowledge/grammar/full/**`。
- 1809 个 N2 词全部进入 `n2/knowledge/moji-goi/n2-full/**`，并按学习域和小类重排。
- N2 词库全部 `reviewed` / `needs_review=no`。
- 新增脚本和单测用于复跑和防回归。
