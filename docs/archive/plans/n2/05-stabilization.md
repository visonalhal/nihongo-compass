# N2 第 05 轮：稳定验收

## 目标

把 N2 重构后的结构固定下来。稳定验收不是继续扩展内容，而是确认结构、链接、生成、测试和提交前状态都可靠。

## 实现策略

1. 检查工作区：
   ```bash
   git status --short --branch
   git diff --stat
   ```
2. 检查目录边界：
   - `n3/` 能查回 N3 内容。
   - `n2/knowledge/` 是知识体系。
   - `n2/exam/` 是考试执行系统。
   - `shared/` 承载词汇、社区元数据和跨域工具，`docs/plans/` 承载治理记录。
3. 跑 Markdown 断链检查。
4. 如果本轮之前改过脚本、数据或生成词表，运行：
   ```bash
   python3 -m unittest
   python3 shared/vocab/scripts/build_vocab.py --check
   ```
5. 如果只改内容文档，至少运行断链检查和 `git diff --check`。
6. 更新 README 和 N2 dashboard，让入口能说明新结构。

## 验证策略

```bash
git status --short --branch
git diff --check
python3 - <<'PY'
import re
from pathlib import Path
missing = []
for p in Path('.').rglob('*.md'):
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

脚本或数据变更时追加：

```bash
python3 -m unittest
python3 shared/vocab/scripts/build_vocab.py --check
```

## 通过标准

- 目录边界符合 N2 总纲。
- 没有 Markdown 断链。
- 没有 whitespace error。
- 脚本和数据变更时自动验证通过。
- README 能解释 N2 新结构和 N3 归档入口。

## Checklist

- [x] 已检查工作区状态。
- [x] 已检查目录边界。
- [x] 已完成断链检查。
- [x] 已完成必要自动验证。
- [x] 已更新 README 和 N2 入口。

## 执行记录

目录边界：

- `n3/` 保留 N3 学习内容、语法目录、专项练习和考前导出。
- `n2/knowledge/` 承载文字词汇、语法、敬语三条长期知识主线。
- `n2/exam/` 承载阅读、听力、限时、模拟、错题和疲劳复盘。
- `shared/vocab/`、`shared/community/`、`shared/tools/` 和 `docs/plans/` 继续作为辅助系统和治理层存在。

验证结果：

```bash
python3 -m unittest
# Ran 107 tests in 455.063s
# OK

python3 shared/vocab/scripts/build_vocab.py --check
# merged unique: 5333
# N2: 1809
```

Markdown 链接检查结果：

```text
markdown links ok
```

提交前检查：

```bash
git diff --check
# OK
```

注意：

- `.obsidian/app.json` 和 `.obsidian/workspace.json` 是本轮前已有未提交修改，本轮不纳入处理。
- `shared/vocab/generated/review/high-frequency-compound-roots.md` 曾被旧清理逻辑误删，已恢复到仓库版本，并已补脚本和测试防止再次删除。
