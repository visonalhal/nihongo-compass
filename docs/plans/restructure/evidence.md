# Nihongo Compass 结构重构证据记录

## Baseline Facts

记录日期：2026-07-09。

当前结构事实：

| 区域 | 当前路径 | 判断 |
|---|---|---|
| N2 当前学习入口 | `00-plan.md`、`01-dashboard.md`、`knowledge/**`、`exam/**` | 应迁入 `n2/` |
| N3 历史资料 | `archive/n3-2026-07/**` | 应迁入 `n3/` |
| 正式词库数据 | `data/vocab/**` | 应迁入 `shared/vocab/data/` |
| 词汇生成产物 | `vocab/**` | 应迁入 `shared/vocab/generated/` |
| 词汇脚本 | `scripts/build_vocab.py`、`scripts/vocab/**`、`scripts/vocab_query.py` | 应迁入 `shared/vocab/scripts/` |
| 社区元数据 | `data/community/**` | 应迁入 `shared/community/data/` |
| 跨域工具 | `scripts/build_n2_learning_completion.py` | 应迁入 `shared/tools/scripts/` |
| 旧 N3 计划 | `docs/plans/00-16` | 应迁入 `docs/plans/history/n3-compass-00-16/` |

计划落库时已确认：

- `git status --short` 在计划落库前为空。
- 当前只有 `docs/plans/` 和 `docs/plans/n2/knowledge-buildout/` 两套计划目录。
- 当时只创建计划文档，不迁移内容文件。

## Implementation Evidence

### 2026-07-09：计划文档落库

已创建：

- `docs/plans/restructure/README.md`
- `docs/plans/restructure/01-top-level-learning-layout.md`
- `docs/plans/restructure/02-shared-vocab-consolidation.md`
- `docs/plans/restructure/03-community-and-tools-consolidation.md`
- `docs/plans/restructure/04-docs-and-final-validation.md`
- `docs/plans/restructure/decisions.md`
- `docs/plans/restructure/evidence.md`

状态：

- 计划落库前 `git status --short` 为空。
- 计划落库后 `git status --short` 显示 `?? docs/plans/restructure/`。
- 计划落库后同时出现 `M .obsidian/workspace.json`，该文件不是本计划补丁修改范围，后续不要在本重构中处理。

### 2026-07-09：结构重构执行

已完成 4 个 milestone：

- Top-Level Learning Layout：`00-plan.md`、`01-dashboard.md`、`knowledge/**`、`exam/**` 已迁入 `n2/**`；`archive/n3-2026-07/**` 已迁入 `n3/**`。
- Shared Vocab Consolidation：`data/vocab/**`、`vocab/**`、词汇脚本和词汇测试已迁入 `shared/vocab/**`。
- Community And Tools Consolidation：`data/community/**`、社区抓取脚本、社区测试、N2 completion 工具和测试已迁入 `shared/community/**` 与 `shared/tools/**`。
- Docs And Final Validation：旧 `docs/plans/00-16` 已迁入 `docs/plans/history/n3-compass-00-16/`；`README.md`、`AGENTS.md` 和活跃 N2 计划路径已更新。

边界确认：

- 根目录不保留 `data/`、`scripts/`、`tests/`、`vocab/`、`knowledge/`、`exam/`、`archive/`。
- 未处理 `.obsidian/workspace.json`；该文件是本轮之外的既有未提交变更。
- 未处理外层工作区目录和远端仓库 rename。

## Validation Evidence

### 2026-07-09：计划文档结构检查

命令：

```bash
find docs/plans/restructure -maxdepth 1 -type f | sort
```

结果：通过。输出包含 7 个计划文件：

- `docs/plans/restructure/01-top-level-learning-layout.md`
- `docs/plans/restructure/02-shared-vocab-consolidation.md`
- `docs/plans/restructure/03-community-and-tools-consolidation.md`
- `docs/plans/restructure/04-docs-and-final-validation.md`
- `docs/plans/restructure/README.md`
- `docs/plans/restructure/decisions.md`
- `docs/plans/restructure/evidence.md`

命令：

```bash
rg -n "Objective|Non-goals|Acceptance|Validation|Failure signals|Result" docs/plans/restructure
```

结果：通过。4 个 milestone 文档均包含 `Objective`、`Non-goals`、`Acceptance`、`Validation`、`Failure signals`、`Result`；`README.md` 包含总体 `Objective`、`Non-goals` 和 `Validation`。

### 2026-07-09：结构重构最终验证

命令：

```bash
python3 shared/vocab/scripts/build_vocab.py --check
```

结果：通过。

```text
merged unique: 5333
N2: 1809
```

命令：

```bash
python3 -m unittest discover shared/vocab/tests
```

结果：通过。

```text
Ran 108 tests in 489.101s
OK
```

命令：

```bash
python3 -m unittest discover shared/community/tests
python3 -m unittest discover shared/tools/tests
```

结果：通过。

```text
Ran 5 tests in 0.023s
OK

Ran 6 tests in 0.112s
OK
```

补充脚本检查：

```bash
python3 shared/community/scripts/fetch_community_metadata.py --check
python3 shared/tools/scripts/build_n2_learning_completion.py --check
```

结果：通过。

```text
community metadata check passed
n2 learning completion check passed
```

结构和链接检查：

```bash
test ! -e data && test ! -e scripts && test ! -e tests && test ! -e vocab && test ! -e knowledge && test ! -e exam && test ! -e archive
git diff --check
```

结果：通过。

Markdown 本地链接检查结果：通过，无缺失目标。

旧根路径窄查：

```bash
rg --pcre2 -n 'archive/n3-2026-07|00-plan\.md|01-dashboard\.md|(?<!shared/community/)data/vocab|data/community|vocab/study|vocab/review|vocab/reference|vocab/all\.md|vocab/index\.md|vocab/kanji\.md|(?<!shared/vocab/)scripts/build_vocab\.py|(?<!shared/vocab/)scripts/vocab_query\.py|(?<!shared/community/)scripts/fetch_community_metadata\.py|(?<!shared/tools/)scripts/build_n2_learning_completion\.py|(?<!shared/vocab/)tests/test_vocab|(?<!shared/vocab/)tests/test_build_vocab|(?<!shared/community/)tests/test_community_metadata|(?<!shared/tools/)tests/test_n2_learning_completion' README.md AGENTS.md n2 n3 shared docs/plans/n2 docs/plans/README.md -g '*.md'
```

结果：通过，零命中。

广义残留检查：

```bash
rg -n "knowledge/|exam/|data/vocab|data/community|vocab/|scripts/|tests/" README.md AGENTS.md n2 n3 shared docs/plans -g '*.md'
```

结果：已人工审阅。输出只包含：

- 新结构路径，例如 `n2/knowledge/**`、`n2/exam/**`、`shared/vocab/**`、`shared/community/**`、`shared/tools/**`。
- 历史计划路径，例如 `docs/plans/history/n3-compass-00-16/**`。
- 本重构计划和 evidence 中的历史说明或验证命令。

## Remaining Risks

- 真实迁移会触碰大量硬编码路径，尤其是词汇生成脚本、查询脚本和测试断言。
- 历史计划里有大量旧路径，最终残留检查必须人工区分历史语境和活跃入口。
- 不保留 wrapper 会让旧命令失效，AGENTS 和 README 必须同步更新新命令。
