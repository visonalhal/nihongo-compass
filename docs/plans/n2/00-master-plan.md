# N2 第 00 轮：总纲

## 目标

把仓库从 N3 直考项目切换为 N2 备考项目。核心不是把所有文件里的 `N3` 改成 `N2`，而是重建结构：知识体系归知识体系，考试执行归考试执行，工程数据归工程数据。

## 实现策略

1. 确认 N2 项目边界：
   - 备考目标：2026 年 12 月 JLPT N2。
   - 当前基础：N3 已考完且预计能过。
   - 主要风险：N2 体量增加后，逐字读、反复确认、后半场疲劳会放大失分。
2. 采用新目录分层：
   ```text
   knowledge/
     moji-goi/
     grammar/
     keigo/
   exam/
     reading.md
     listening.md
     timing.md
     mock-tests.md
     error-log.md
   archive/
     n3-2026-07/
   scripts/
   data/
   tests/
   docs/plans/
   ```
3. 保留工程层独立：
   - `scripts/` 继续放生成和查询脚本。
   - `data/` 继续放源数据、人工覆盖、审计状态。
   - `tests/` 继续放脚本和数据验证。
   - `docs/plans/` 继续放执行计划和验收记录。
4. 不沿用 N3 的 `00-roadmap` 到 `11-error-log` 平铺方式作为长期结构。
5. N2 阶段按本目录 `00-05` 执行，不接 N3 历史整改的 `17`。

## 验证策略

本轮只验证计划可执行，不迁移文件：

```bash
git status --short
find docs/plans/n2 -maxdepth 1 -type f | sort
rg -n "knowledge|exam|archive/n3-2026-07|scripts|data|tests" docs/plans/n2/*.md
```

## 通过标准

- N2 计划有独立索引和独立轮次。
- 总纲明确知识、考试、工程三层边界。
- 目录规划写清楚，但本轮不创建实际学习目录。
- 没有移动 N3 文件、没有改脚本、没有生成词表。

## Checklist

- [x] 已确认 N2 不接 N3 第 17 轮。
- [x] 已确认 N2 目录分层。
- [x] 已确认工程层不塞进学习内容目录。
- [x] 已确认本轮只落计划，不执行迁移。

## 执行记录

- 已创建 N2 根入口：`README.md`、`00-plan.md`、`01-dashboard.md`。
- 已确认 N2 使用独立计划序列：`docs/plans/n2/00-05`。
- 已在根入口中明确 `knowledge/`、`exam/`、工程层和 N3 归档边界。
