---
doc_type: archive
status: superseded
archived_on: 2026-08-22
superseded_by: ../../2026-08-22-n2-knowledge-rebuild/README.md
---

# N2 知识体系学习化历史计划

> 本目录保留第一版 Knowledge 建设的实施与验证记录，不再定义当前 Learning-Ready 或 Release Ready 状态。现行重建目标与验收证据见 [N2 Knowledge 重建计划](../../2026-08-22-n2-knowledge-rebuild/README.md)。

## 目标

把 `shared/community/data/**` 和 `shared/vocab/data/**` 中的候选数据转成真正可复习、可做题、可回流错题的 N2 学习内容。

这个长计划不是为了多写 Markdown。目标是防止两种假完成：

- 只有元数据索引，看起来完整，但不能学习。
- 直接生成大量内容，看起来丰富，但来源、边界、练习和验收都不可靠。

## 非目标

- 本计划落库时不生成新的 `n2/knowledge/**` 学习页。
- 不把 Hanabira/Bluskyo 词汇候选票写入正式 `shared/vocab/data/source-votes.csv`。
- 不重建 `shared/vocab/generated/**`。
- 不从 JLPT Sensei、Bunpro、Kanshudo 等受限网页抓正文。
- 不把敬语从普通语法点里硬凑出来。

## Milestone 顺序

| 轮次 | 文档 | 目标 | 完成级别 |
|---:|---|---|---|
| 01 | [语法分组和取舍](01-grammar-curation.md) | 把 Hanabira 191 条语法转成可执行 curation 表 | Implementation Done |
| 02 | [语法学习页](02-grammar-learning-pages.md) | 把 core 语法写成可学习页面 | MVP Validated |
| 03 | [语法训练](03-grammar-drills.md) | 补文法选择、语序、近义辨析训练 | MVP Validated |
| 04 | [词汇接入](04-vocab-intake.md) | 用社区票和正式词库决定 N2 词汇清洗顺序 | Implementation Done |
| 05 | [词汇学习页](05-vocab-learning-pages.md) | 把高优先级词汇转成可背、可查、可回流的内容 | MVP Validated |
| 06 | [敬语体系](06-keigo-buildout.md) | 单独建立 N2 敬语和待遇表达体系 | MVP Validated |
| 07 | [学习循环](07-study-loop.md) | 把知识页、错题、模拟、疲劳问题接成复习闭环 | MVP Validated |
| 08 | [全量语法和词汇完成](08-full-grammar-vocab-completion.md) | 补齐 191 条语法和 1809 个 N2 词的全量学习入口 | Release Ready |
| 09 | [词汇释义与归类正确性门禁](09-vocab-meaning-classification-quality-gate.md) | 让 1809 个 N2 词在正式数据层完成释义和分类审查 | Implementation Done |
| 10 | [全量词元索引](10-word-family-morpheme-index.md) | 建立全等级词元关系审计 | Implementation Done |
| 11 | [N2 全量构词与科学记忆路径](11-word-formation-learning-routes.md) | 为 1809 词分配唯一主学习路径并修正词元审核门禁 | Implementation Done |
| 12 | [词元读音与学习视图降噪](12-morpheme-reading-learning-view.md) | 合并等级分区，补全词元家族实际读音 | Implementation Done |

默认一次只执行一个 milestone。每个 milestone 完成时必须更新该文档的 `Result`，并把证据写入 [evidence.md](evidence.md)。

## Learning-Ready Criteria

一页内容只有同时满足这些条件，才算进入“可学习阶段”：

| 标准 | 要求 |
|---|---|
| 学习目标 | 写清这页解决什么考试判断问题。 |
| 来源追踪 | 能回到 `shared/community/data/**`、`shared/vocab/data/**` 或明确人工来源。 |
| 中文重写 | 不能直接搬英文释义，必须改写成中文学习说明。 |
| 边界 | 语法要有接续和语义边界；词汇要有读音、词义、搭配或语域边界。 |
| 考试信号 | 写清看到什么前后文、选项或场景时应该调用它。 |
| 易混对照 | 至少列出 1-3 个最容易混的点。 |
| 最小练习 | 至少有小测、判断题、语序题或错题回流入口。 |
| 验收方式 | 能抽检，不能只说“看起来还行”。 |

不满足这些标准的内容只能标为 `draft`、`reference` 或 `metadata`，不能当作主学习材料。

## 跨轮不变量

- `n2/knowledge/` 只放学习内容，不放原始抓取数据。
- `shared/community/data/` 继续保存社区元数据和社区候选票。
- `shared/vocab/data/` 继续保存正式词库、人工修正、审计状态和 source evidence。
- `shared/vocab/generated/**` 是生成产物，不能手改。
- 阅读、听力、限时、模拟和疲劳问题继续归 `n2/exam/`，不塞进知识页。
- 所有“完成”都必须有命令、样本、抽检记录或人工审阅证据。

## 完成门槛

长计划整体只在以下条件都满足时才算完成：

- 语法 core 内容能覆盖 N2 文法选择、语序、阅读长句三类场景。
- N2 词汇有明确清洗优先级，高优先级内容能进入可学习页。
- 敬语有独立体系，不依赖零散语法点拼凑。
- 错题能回流到 `n2/knowledge/`、`shared/vocab/data/**` 或 `n2/exam/`。
- `evidence.md` 记录每轮命令、样本和剩余风险。

## 当前状态

- 已完成 [社区元数据导入](../06-community-metadata-import.md)。
- Hanabira N2 grammar raw/normalized：191 条。
- Hanabira N2 vocab raw：1835 条。
- Bluskyo N2 vocab cleaned：1846 条。
- 社区 vocab source votes：3678 条。
- 已完成 [01-grammar-curation.md](01-grammar-curation.md)，产出 `shared/community/data/grammar/curation.csv`。
- 已完成 [02-grammar-learning-pages.md](02-grammar-learning-pages.md)，产出 5 个 core 语法学习页和 1 个 191 条去向索引。
- 已完成 [03-grammar-drills.md](03-grammar-drills.md)，产出 180 道 N2 语法训练题。
- 已完成 [04-vocab-intake.md](04-vocab-intake.md)，产出 N2 词汇清洗优先级和接入看板。
- 已完成 [05-vocab-learning-pages.md](05-vocab-learning-pages.md)，产出 150 个 N2 P1 词汇学习条目并回写数据层。
- 已完成 [06-keigo-buildout.md](06-keigo-buildout.md)，产出 N2 敬语和待遇表达 MVP。
- 已完成 [07-study-loop.md](07-study-loop.md)，产出错题、模拟、疲劳和数据回流闭环。
- 已完成 [08-full-grammar-vocab-completion.md](08-full-grammar-vocab-completion.md)，产出 191 条语法和 1809 个 N2 词的全量学习入口。
- 已完成 [09-vocab-meaning-classification-quality-gate.md](09-vocab-meaning-classification-quality-gate.md)，把 N2 1809 个词的释义和分类审查推进到正式数据层。
- 已完成 [10-word-family-morpheme-index.md](10-word-family-morpheme-index.md)，建立全等级词元审计。
- 已完成 [11-word-formation-learning-routes.md](11-word-formation-learning-routes.md)，为 1809 个 N2 词建立唯一主路径、逐词关系门禁和 3/7/30 日记录入口。
- 已完成 [12-morpheme-reading-learning-view.md](12-morpheme-reading-learning-view.md)，把 88 个正式词元组改成读音、方向和对应词优先的无等级分区学习视图。
- 长计划 01-12 已完成实现；后续进入真实复习验证，不再用“继续生成页面”代替回忆数据。
