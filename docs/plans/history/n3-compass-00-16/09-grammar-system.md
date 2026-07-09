# 第 09 轮：语法体系

## 目标

把语法从句型表改成考场判断系统。N3 语法最先看接续和功能，不是先背中文。

## 实现策略

1. 保留当前功能块：
   - 接续地基
   - 时间阶段
   - 变化决定
   - 推测传闻
   - 原因目的
   - 条件让步
   - 义务否定
   - 程度限定
2. 每个语法点统一模板：
   ```md
   接续：
   核心意思：
   一句话判断：
   搞笑记忆：
   考试陷阱：
   例句：
   小测：
   ```
3. 每章开头写清楚本章的判断问题。
4. 每章结尾保留小测和易错点。
5. 明确边界：
   - 复合助词主要回 `04-particles.md`。
   - 副词、接续词、敬语回 `09-keigo-adverbs-connectors.md`。

## 验证策略

人工抽检：

- 抽 10 个语法点。
- 每个点必须能说清接续、语感、陷阱。
- 每个点必须有至少一个例句。

链接检查：

```bash
python3 - <<'PY'
import re
from pathlib import Path
root = Path(".")
missing = []
for p in root.glob("*.md"):
    text = p.read_text(encoding="utf-8")
    for m in re.finditer(r"\[[^\]]+\]\(([^)#]+\.md)\)", text):
        if not (p.parent / m.group(1)).exists():
            missing.append((str(p), m.group(1)))
print(missing)
raise SystemExit(1 if missing else 0)
PY
```

## 通过标准

- 语法页不再只是列表。
- 接续、语感、陷阱、小测齐全。
- 学习路线仍能从 `grammar/index.md` 进入。

## 执行结果

- `grammar/index.md` 已新增语法点统一模板，明确 `接续/核心意思/一句话判断/搞笑记忆/考试陷阱/例句/小测` 七个字段。
- `grammar/01-foundation.md` 已补本章判断问题、易错点和小测，用来承接 N4/N5 接续地基。
- `grammar/02-time.md` 到 `grammar/08-degree-limit.md` 已新增考场判断卡，共 29 张。
- `grammar/09-index-drills.md` 已补本章判断问题，明确它只负责覆盖检查和分流，不负责首次学习。
- 复合助词和阅读识别继续回 `04`；副词、接续词、文章逻辑继续回 `09`。

抽检语法点：

| 语法点 | 所在文件 | 抽检结论 |
|---|---|---|
| `ところ` | `grammar/02-time.md` | 接续、动作时间点、`たばかり` 陷阱、例句、小测齐全 |
| `うちに` | `grammar/02-time.md` | “条件会消失”语感明确 |
| `間/間に` | `grammar/02-time.md` | 持续 vs 期间内一次发生明确 |
| `ようになる/ようにする` | `grammar/03-change.md` | 结果变化 vs 主动努力明确 |
| `ことになる/ことにする` | `grammar/03-change.md` | 外部决定 vs 自己决定明确 |
| 样态/传闻 `そうだ` | `grammar/04-inference.md` | 词干接续 vs 普通形接续明确 |
| `はずだ/に違いない` | `grammar/04-inference.md` | 客观依据 vs 强断定明确 |
| `ために/ように` | `grammar/05-cause-purpose.md` | 主动目标 vs 状态目标明确 |
| `と/ば/たら/なら` | `grammar/06-condition-concession.md` | 请求句避开 `と`、话题承接用 `なら` 明确 |
| `ざるを得ない/しかない` | `grammar/07-obligation-negation.md` | 书面被迫 vs 直接只好明确 |
| `まま/っぱなし/だらけ` | `grammar/08-degree-limit.md` | 保持、放任、负面堆满明确 |

## 验证记录

```bash
python3 - <<'PY'
from pathlib import Path
required = ['- 接续：', '- 核心意思：', '- 一句话判断：', '- 搞笑记忆：', '- 考试陷阱：', '- 例句：', '- 小测：']
files = [Path(f) for f in [
    'grammar/02-time.md', 'grammar/03-change.md', 'grammar/04-inference.md',
    'grammar/05-cause-purpose.md', 'grammar/06-condition-concession.md',
    'grammar/07-obligation-negation.md', 'grammar/08-degree-limit.md',
]]
issues = []
total = 0
for p in files:
    text = p.read_text(encoding='utf-8')
    section = text.split('## 考场判断卡', 1)[1].split('## 句型表', 1)[0]
    cards = [c for c in section.split('\n### ') if c.strip()]
    for card in cards:
        total += 1
        missing = [field for field in required if field not in card]
        if missing:
            issues.append((p.name, card.splitlines()[0], missing))
print({'cards': total, 'issues': issues})
raise SystemExit(1 if issues or total < 10 else 0)
PY
```

结果：`{'cards': 29, 'issues': []}`。

```bash
python3 - <<'PY'
import re
from pathlib import Path
root = Path(".")
missing = []
for p in root.glob("*.md"):
    text = p.read_text(encoding="utf-8")
    for m in re.finditer(r"\[[^\]]+\]\(([^)#]+\.md)\)", text):
        if not (p.parent / m.group(1)).exists():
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

- [x] 已确认八个语法功能块。
- [x] 已定义语法点统一模板。
- [x] 每章有核心判断问题。
- [x] 每章有易错点。
- [x] 每章有小测。
- [x] 已明确 `04` 和 `09` 的分流边界。
- [x] 已抽检至少 10 个语法点。
- [x] 已检查本轮相关链接。
