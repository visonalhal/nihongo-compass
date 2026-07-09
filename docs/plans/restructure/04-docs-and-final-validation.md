# 04 Docs And Final Validation

## Objective

收尾全局文档、计划历史和验证命令，确保新结构不是“目录换皮”，而是入口、脚本、测试和治理规则一致。

目标移动：

| 当前路径 | 目标路径 |
|---|---|
| `docs/plans/00-*.md` 到 `docs/plans/16-*.md` | `docs/plans/history/n3-compass-00-16/` |
| `docs/plans/n2/**` | 保留为当前 N2 计划历史，更新新路径引用 |
| `docs/plans/README.md` | 改成全局计划索引 |
| `AGENTS.md` | 更新为新结构和新验证命令 |

## Non-goals

- 不重写历史计划正文中的执行证据。
- 不删除 N3/N2 历史计划。
- 不做外层目录或远端仓库 rename。
- 不把计划文档更新伪装成学习内容完成。

## Scope

- 建立 `docs/plans/history/n3-compass-00-16/` 并迁入旧 00-16 计划。
- 更新 `docs/plans/README.md`，区分当前结构重构、N2 历史计划和 N3 历史整改。
- 更新 `AGENTS.md` 中默认入口、生成产物边界和验证命令。
- 更新活跃文档中所有旧路径引用。
- 记录完整验证证据和剩余风险。

## Acceptance

- `docs/plans/README.md` 能解释当前计划、N2 历史计划、N3 历史整改和结构重构计划的关系。
- `AGENTS.md` 中当前主线入口为 `n2/**`，共享系统入口为 `shared/**`。
- 旧 `docs/plans/00-16` 不再平铺在 `docs/plans/` 根下。
- 所有最终验证命令都通过，或失败原因和剩余风险记录在 `evidence.md`。
- 旧活跃路径残留全部处理；历史语境中的旧路径不被误改。

## Validation

```bash
git status --short
python3 shared/vocab/scripts/build_vocab.py --check
python3 -m unittest discover shared/vocab/tests
python3 -m unittest discover shared/community/tests
python3 -m unittest discover shared/tools/tests
find docs/plans -maxdepth 2 -type f | sort
rg -n "knowledge/|exam/|data/vocab|data/community|vocab/|scripts/|tests/" README.md AGENTS.md n2 n3 shared docs/plans -g '*.md'
```

最后一个 `rg` 命令必须人工审阅：输出只允许出现在新路径、历史计划或 evidence 语境中。

## Failure signals

- README 已改名为 Nihongo Compass，但 AGENTS 仍按 N2 根目录工作。
- docs/plans 根目录仍混放当前计划和 N3 历史整改。
- 测试命令仍依赖旧根目录 `scripts/` 或 `tests/`。
- evidence 只写结论，不写命令和结果。

## Result

Status：Implementation Done。

已完成文档和最终验证收尾：

- 旧 N3 计划 `00-16` 已迁入 `docs/plans/history/n3-compass-00-16/`。
- `docs/plans/n2/**` 保留为 N2 计划历史，并已更新新路径引用。
- `docs/plans/README.md` 已改为全局计划索引。
- `AGENTS.md` 已更新为 `n2/**`、`n3/**`、`shared/**` 新结构和新验证命令。
- 最终验证命令已通过；旧根路径窄查无命中。
