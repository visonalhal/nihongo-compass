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
   n2/knowledge/
     moji-goi/
     grammar/
     keigo/
   n2/exam/
     reading.md
     listening.md
     timing.md
     mock-tests.md
     error-log.md
   n3/
   shared/
     vocab/
     community/
     tools/
   docs/plans/
   ```
3. 辅助系统收敛到 `shared/`：
   - `shared/vocab/` 放词汇源数据、生成产物、脚本和测试。
   - `shared/community/` 放社区元数据、抓取脚本和测试。
   - `shared/tools/` 放跨域学习完成度工具和测试。
   - `docs/plans/` 继续放执行计划和验收记录。
4. 不沿用 N3 的 `00-roadmap` 到 `11-error-log` 平铺方式作为长期结构。
5. N2 阶段按本目录 `00-05` 执行，不接 N3 历史整改的 `17`。

## 验证策略

本轮只验证计划可执行，不迁移文件：

```bash
git status --short
find docs/plans/n2 -maxdepth 1 -type f | sort
rg -n "n2/knowledge|n2/exam|n3|shared|docs/plans" docs/plans/n2/*.md
```

## 通过标准

- N2 计划有独立索引和独立轮次。
- 总纲明确知识、考试、工程三层边界。
- 目录规划写清楚，但本轮不创建实际学习目录。
- 没有移动 N3 文件、没有改脚本、没有生成词表。

## Checklist

- [x] 已确认 N2 不接 N3 第 17 轮。
- [x] 已确认 N2 目录分层。
- [x] 已确认辅助系统不塞进学习内容目录。
- [x] 已确认本轮只落计划，不执行迁移。

## 执行记录

- 已创建 N2 根入口：`README.md`、`n2/plan.md`、`n2/dashboard.md`。
- 已确认 N2 使用独立计划序列：`docs/plans/n2/00-05`。
- 已在根入口中明确 `n2/knowledge/`、`n2/exam/`、`shared/` 辅助系统和 N3 归档边界。
