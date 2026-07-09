# Nihongo N2 Compass

面向 2026 年 12 月 JLPT N2 的备考仓库。当前主线不再是 N3 直考复习，而是围绕 N2 建立三层系统：知识体系、考试执行、工程数据。

## 主入口

| 入口 | 用途 |
|---|---|
| [N2 备考计划](00-plan.md) | 从 2026-07 到 2026-12 的阶段目标和执行顺序。 |
| [N2 进度仪表盘](01-dashboard.md) | 每周更新知识、执行、模拟和风险状态。 |
| [文字・語彙](knowledge/moji-goi/index.md) | 汉字读音、构词、抽象词、搭配和语域。 |
| [文法](knowledge/grammar/index.md) | N2 语法体系、接续、语气、逻辑关系和语序拆块。 |
| [N2 全量词汇](knowledge/moji-goi/n2-full/index.md) | 1809 个 N2 词的全量学习入口。 |
| [N2 全量语法](knowledge/grammar/full/index.md) | 191 条 N2 语法的全量学习入口。 |
| [敬語・待遇表現](knowledge/keigo/index.md) | 尊敬语、谦让语、丁宁语、职场和服务表达。 |
| [考试执行](exam/timing.md) | 限时、阅读听力执行、模拟、疲劳和错题闭环。 |
| [N3 归档](archive/n3-2026-07/ARCHIVE.md) | 已完成的 N3 备考材料。 |

## 结构原则

- `knowledge/` 放长期知识体系，不放模拟记录。
- `exam/` 放考试执行方法、限时、模拟和错题。
- `vocab/`、`data/vocab/`、`scripts/`、`tests/` 是词汇生成和验证系统，不手改生成产物绕过数据。
- `archive/n3-2026-07/` 只作为 N3 历史资料，不作为 N2 主线继续编辑。

## 使用顺序

1. 先看 [N2 备考计划](00-plan.md)，确认每个月的主攻点。
2. 每周更新 [N2 进度仪表盘](01-dashboard.md)。
3. 知识学习优先走 `knowledge/` 三条主线。
4. 每周至少一次限时训练，记录到 `exam/`。
5. 词汇或释义可疑时回到 `data/vocab/**` 和脚本验证，不直接改 `vocab/**`。
