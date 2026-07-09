# Nihongo N2 Compass

面向 2026 年 12 月 JLPT N2 的当前备考主线。N2 内容分成三层：知识体系、考试执行、共享数据工具。

## 主入口

| 入口 | 用途 |
|---|---|
| [N2 备考计划](plan.md) | 从 2026-07 到 2026-12 的阶段目标和执行顺序。 |
| [N2 进度仪表盘](dashboard.md) | 每周更新知识、执行、模拟和风险状态。 |
| [文字・語彙](knowledge/moji-goi/index.md) | 汉字读音、构词、抽象词、搭配和语域。 |
| [文法](knowledge/grammar/index.md) | N2 语法体系、接续、语气、逻辑关系和语序拆块。 |
| [N2 全量词汇](knowledge/moji-goi/n2-full/index.md) | 1809 个 N2 词的全量学习入口。 |
| [N2 全量语法](knowledge/grammar/full/index.md) | 191 条 N2 语法的全量学习入口。 |
| [敬語・待遇表現](knowledge/keigo/index.md) | 尊敬语、谦让语、丁宁语、职场和服务表达。 |
| [考试执行](exam/timing.md) | 限时、阅读听力执行、模拟、疲劳和错题闭环。 |
| [N3 归档](../n3/ARCHIVE.md) | 已完成的 N3 备考材料。 |

## 结构原则

- `n2/knowledge/` 放长期知识体系，不放模拟记录。
- `n2/exam/` 放考试执行方法、限时、模拟和错题。
- `../shared/vocab/data/` 是正式词汇源数据。
- `../shared/vocab/generated/` 是词汇生成产物，不手改绕过数据。
- `../shared/community/data/` 是社区候选来源，不直接替代正式词库。
- `../n3/` 只作为历史资料查阅，不作为 N2 主线继续编辑。

## 使用顺序

1. 先看 [N2 备考计划](plan.md)，确认每个月的主攻点。
2. 每周更新 [N2 进度仪表盘](dashboard.md)。
3. 知识学习优先走 `n2/knowledge/` 三条主线。
4. 每周至少一次限时训练，记录到 `n2/exam/`。
5. 词汇或释义可疑时回到 `../shared/vocab/data/**` 和脚本验证，不直接改 `../shared/vocab/generated/**`。
