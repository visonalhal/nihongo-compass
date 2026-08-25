# Nihongo Compass

日语 JLPT 备考资料库。根目录只做路由：学习内容按级别进入，跨级别数据和工具进入 `shared/`。

## 主入口

| 入口 | 用途 |
|---|---|
| [N2 当前主线](n2/README.md) | 面向 2026 年 12 月 JLPT N2 的学习计划、知识体系和考试执行。 |
| [N3 归档](n3/ARCHIVE.md) | 已完成的 2026 年 7 月 N3 备考资料。 |
| [共享词汇系统](shared/vocab/generated/kanji.md) | N2/N3/N4/N5 融合词表和汉字生成产物。 |
| [词汇源数据](shared/vocab/data/README.md) | 正式词库、人工释义、分类、审计状态和来源证据。 |
| [结构重构历史](docs/archive/plans/restructure/README.md) | 本仓库从 N2 根目录重构为 Nihongo Compass 的历史实施记录。 |
| [全局计划索引](docs/plans/README.md) | 历史计划、N2 计划和结构计划的总索引。 |

## 结构原则

- `n2/` 是当前主学习入口。
- `n3/` 只作为历史归档查阅，不作为当前主线继续扩写。
- `shared/vocab/` 是词汇数据、生成产物、脚本和测试。
- `shared/community/` 是社区来源元数据，不直接等同正式词库。
- `shared/tools/` 是跨语法、词汇和 N2 学习页的维护工具。
- `docs/` 记录计划、证据和历史决策。

## 使用顺序

1. 当前备考先看 [n2/README.md](n2/README.md)。
2. 每周更新 [N2 dashboard](n2/dashboard.md)。
3. 学习内容只从 `n2/knowledge/` 和 `n2/exam/` 进入。
4. 词义、读音、分类或生成结果可疑时，回到 `shared/vocab/data/**` 和脚本验证。
5. 旧 N3 内容只从 `n3/` 查回，不在归档里继续扩写。
