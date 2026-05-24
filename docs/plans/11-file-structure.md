# 第 11 轮：文件结构迁移

## 目标

最后再动目录。目录重排必须建立在数据、查询、模板稳定之后。

## 实现策略

1. 推荐目标结构：
   ```text
   grammar/
   vocab/study/
   vocab/reference/
   vocab/review/
   data/vocab/
   scripts/
   tests/
   docs/plans/
   ```
2. 迁移语法文件：
   - `05-grammar-patterns.md` -> `grammar/index.md`
   - `05-grammar-*.md` -> `grammar/*.md`
3. 迁移查表文件：
   - `vocab/by-pos/` -> `vocab/reference/`
4. `vocab/study/README.md` 可改为 `vocab/study/index.md`。
5. 更新所有内部链接。
6. 根目录保留路线入口：
   - `README.md`
   - `00-roadmap.md`
   - `01-checklist.md`
   - `06-vocab-kanji.md`
   - `10-practice.md`
   - `11-error-log.md`

## 验证策略

运行：

```bash
python3 scripts/build_vocab.py --check
python3 -m unittest
```

链接检查：

```bash
python3 - <<'PY'
import re
from pathlib import Path
root = Path(".")
missing = []
for p in root.rglob("*.md"):
    text = p.read_text(encoding="utf-8")
    for m in re.finditer(r"\[[^\]]+\]\(([^)#]+\.md)\)", text):
        target = (p.parent / m.group(1)).resolve()
        if not target.exists():
            missing.append((str(p), m.group(1)))
for item in missing:
    print(item)
raise SystemExit(1 if missing else 0)
PY
```

## 通过标准

- 没有断链。
- 学习入口不超过两跳。
- 学习、查表、复盘路径分离。
- 生成脚本输出到新结构。

## 执行结果

- 语法文件已迁移：
  - `05-grammar-patterns.md` -> `grammar/index.md`
  - `05-grammar-01-foundation.md` -> `grammar/01-foundation.md`
  - `05-grammar-02-time.md` -> `grammar/02-time.md`
  - `05-grammar-03-change.md` -> `grammar/03-change.md`
  - `05-grammar-04-inference.md` -> `grammar/04-inference.md`
  - `05-grammar-05-cause-purpose.md` -> `grammar/05-cause-purpose.md`
  - `05-grammar-06-condition-concession.md` -> `grammar/06-condition-concession.md`
  - `05-grammar-07-obligation-negation.md` -> `grammar/07-obligation-negation.md`
  - `05-grammar-08-degree-limit.md` -> `grammar/08-degree-limit.md`
  - `05-grammar-09-index-drills.md` -> `grammar/09-index-drills.md`
- 词汇查表生成路径已迁移：
  - `vocab/by-pos/` -> `vocab/reference/`
- 主题词表入口已迁移：
  - `vocab/study/README.md` -> `vocab/study/index.md`
- `scripts/vocab/core.py` 已更新生成路径和清理路径，旧 `vocab/by-pos/` 会在生成时删除。
- `tests/test_build_vocab.py` 已更新路径断言。
- `README.md`、`00-roadmap.md`、`01-checklist.md`、`06-vocab-kanji.md`、`10-practice.md`、`11-error-log.md` 已更新到新入口。
- `scripts/vocab_query.py word 食べる` 已能定位到 `vocab/reference/index.md`、`vocab/reference/verbs.md` 和 `vocab/study/05-actions-verbs-part-2.md`。

## 验证记录

```bash
python3 scripts/build_vocab.py
```

结果：`built 3524 vocabulary entries`。

生成后确认：

```text
vocab/reference/index.md
vocab/reference/verbs.md
vocab/reference/adjectives-adverbs.md
vocab/reference/nouns-expressions.md
vocab/study/index.md
```

且旧目录/文件不再生成：

```text
vocab/by-pos/
vocab/study/README.md
```

```bash
python3 scripts/build_vocab.py --check
```

结果：通过。

```bash
python3 -m unittest
```

结果：`Ran 98 tests in 108.571s OK`。

```bash
python3 - <<'PY'
import re
from pathlib import Path
root = Path('.')
missing = []
for p in root.rglob('*.md'):
    text = p.read_text(encoding='utf-8')
    for m in re.finditer(r'\[[^\]]+\]\(([^)#]+\.md)\)', text):
        target = (p.parent / m.group(1)).resolve()
        if not target.exists():
            missing.append((str(p), m.group(1)))
for item in missing:
    print(item)
raise SystemExit(1 if missing else 0)
PY
```

结果：通过，无断链。

```bash
git diff --check
```

结果：通过。

## Checklist

- [x] 已迁移语法目录。
- [x] 已迁移词汇 reference 目录。
- [x] 已处理 study 入口文件。
- [x] 已更新 README。
- [x] 已更新 roadmap。
- [x] 已更新 checklist。
- [x] 已更新生成脚本输出路径。
- [x] 已完成链接检查。
- [x] 已运行本轮验证命令。
