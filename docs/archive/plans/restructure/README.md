---
doc_type: archive
status: archived
archived_on: 2026-08-22
superseded_by: none
archive_reason: 目录迁移已经完成，当前事实由仓库结构与根 AGENTS.md 定义。
---

# Nihongo Compass 结构重构历史计划

## Objective

把仓库从当前的 N2 主线根目录，重构成以学习级别为第一入口的 **Nihongo Compass**。

目标结构：

```text
README.md
AGENTS.md
n2/
n3/
shared/
  vocab/
  community/
  tools/
docs/
```

重构后，日常学习只需要进入 `n2/`；历史 N3 内容进入 `n3/`；数据、脚本、测试和生成产物进入 `shared/`。根目录不保留 `scripts/` 或 `tests/` 兼容入口。

## Non-goals

- 本计划落库时不迁移任何现有文件。
- 不在本轮修改外层工作区目录名或远端仓库名。
- 不把 N3 归档强行改成 N2 的目录形态。
- 不用 wrapper 保留旧的根目录 `scripts/` / `tests/` 命令。
- 不在结构迁移中顺手改写学习内容质量。

## Milestone Order

| 轮次 | 文档 | 目标 | 完成级别 |
|---:|---|---|---|
| 01 | [Top-Level Learning Layout](01-top-level-learning-layout.md) | 建立 `n2/` 和 `n3/` 一级学习入口 | Implementation Done |
| 02 | [Shared Vocab Consolidation](02-shared-vocab-consolidation.md) | 收敛词汇数据、生成物、脚本和测试 | Implementation Done |
| 03 | [Community And Tools Consolidation](03-community-and-tools-consolidation.md) | 收敛社区数据和跨域生成工具 | Implementation Done |
| 04 | [Docs And Final Validation](04-docs-and-final-validation.md) | 更新计划历史、全局入口和最终验证 | Implementation Done |

默认一次只执行一个 milestone。每轮完成前必须更新该 milestone 的 `Result`，并把命令、样本和风险写入 [evidence.md](evidence.md)。

## Cross-Milestone Invariants

- `n2/` 是当前主学习入口，承载 N2 计划、dashboard、知识体系和考试执行。
- `n3/` 是已完成归档，可查回，但不作为当前主线继续扩写。
- `shared/` 是辅助系统，不是学习入口。
- `shared/vocab/generated/**` 是生成产物，不能手改绕过数据或脚本。
- 历史文档可以保留旧路径，但必须处在历史目录或 evidence 语境里。
- 每一轮都先确认 `git status --short`，不能覆盖未理解的已有改动。

## Completion Gate

整体结构重构只有在以下条件都满足时才算完成：

- 根目录展示名为 **Nihongo Compass**。
- 根目录只承担路由职责，不再把 N2 学习内容平铺在根目录。
- `n2/`、`n3/`、`shared/`、`docs/` 的边界在 README 和 AGENTS 中一致。
- 新脚本和测试命令全部从 `shared/` 路径运行，不依赖根目录 `scripts/` / `tests/` wrapper。
- 生成检查、词汇测试、社区数据测试和 N2 completion 测试全部通过。
- 旧活跃路径残留已经修正；历史语境中的旧路径已经被明确归档。

## Validation

计划文档落库后运行：

```bash
find docs/plans/restructure -maxdepth 1 -type f | sort
rg -n "Objective|Non-goals|Acceptance|Validation|Failure signals|Result" docs/plans/restructure
```

完整重构完成时运行：

```bash
python3 shared/vocab/scripts/build_vocab.py --check
python3 -m unittest discover shared/vocab/tests
python3 -m unittest discover shared/community/tests
python3 -m unittest discover shared/tools/tests
rg -n "knowledge/|exam/|data/vocab|data/community|vocab/|scripts/|tests/" README.md AGENTS.md n2 n3 shared docs/plans -g '*.md'
```

最后一个 `rg` 命令不是要求零输出；它要求所有输出都处在新路径、历史路径或证据语境中。
