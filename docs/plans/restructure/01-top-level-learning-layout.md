# 01 Top-Level Learning Layout

## Objective

建立以学习级别为第一入口的目录结构，让当前 N2 学习内容进入 `n2/`，已完成 N3 内容进入 `n3/`。

目标移动：

| 当前路径 | 目标路径 |
|---|---|
| `00-plan.md` | `n2/plan.md` |
| `01-dashboard.md` | `n2/dashboard.md` |
| `knowledge/**` | `n2/knowledge/**` |
| `exam/**` | `n2/exam/**` |
| `archive/n3-2026-07/**` | `n3/**` |

根目录 `README.md` 改成路由页，展示名为 **Nihongo Compass**，默认指向 `n2/`。

## Non-goals

- 不移动 `data/`、`vocab/`、`scripts/`、`tests/`。
- 不改写 N2 学习内容本身。
- 不把 N3 归档改造成和 N2 完全一致的结构。
- 不处理外层目录或远端仓库 rename。

## Scope

- 创建 `n2/`，迁入当前 N2 学习入口、知识体系和考试执行。
- 创建 `n3/`，迁入现有 N3 归档内容。
- 更新 `README.md`、`AGENTS.md`、`n2/README.md`、`n3/README.md` 的入口说明。
- 修正被本轮移动影响的 Markdown 相对链接。

## Acceptance

- 根目录不再包含 `00-plan.md`、`01-dashboard.md`、`knowledge/`、`exam/`、`archive/n3-2026-07/`。
- `n2/README.md` 能作为当前 N2 学习主入口。
- `n3/README.md` 或 `n3/ARCHIVE.md` 能查回旧 N3 内容。
- README 中明确 `shared/` 后续才会收敛，避免本轮制造半迁移状态。
- `AGENTS.md` 中当前内容入口指向 `n2/**`。

## Validation

```bash
git status --short
test -f n2/plan.md
test -f n2/dashboard.md
test -d n2/knowledge
test -d n2/exam
test -f n3/ARCHIVE.md
rg -n "00-plan.md|01-dashboard.md|knowledge/|exam/|archive/n3-2026-07" README.md AGENTS.md n2 n3 docs/plans/restructure
```

`rg` 输出允许存在于本计划文档和历史说明中；活跃入口必须使用新路径。

## Failure signals

- 根 README 仍像 N2 专属 README，而不是全局路由。
- `n2/` 内链接大量断裂，只能靠旧根目录位置阅读。
- N3 内容被重写或强行重排，导致归档证据失真。
- 本轮顺手移动了 `data/`、`vocab/`、`scripts/` 或 `tests/`。

## Result

Status：Implementation Done。

已完成顶层学习入口迁移：

- `n2/plan.md` 和 `n2/dashboard.md` 成为当前 N2 入口。
- `n2/knowledge/**` 和 `n2/exam/**` 承载当前学习内容。
- `n3/**` 承载旧 N3 归档内容。
- 根 `README.md` 已改为 **Nihongo Compass** 路由页。
- 根目录不再保留 `00-plan.md`、`01-dashboard.md`、`knowledge/`、`exam/`、`archive/`。
