---
doc_type: archive
status: superseded
archived_on: 2026-08-22
superseded_by: ../2026-08-22-n2-knowledge-rebuild/README.md
---

# N2 Compass 历史计划索引

> 本目录记录 N2 第一版目录、数据和 Knowledge 建设过程，不是当前任务队列。其中 `knowledge-buildout` 的 Learning-Ready、全量覆盖和 Release Ready 判断，已由 [N2 Knowledge 重建计划](../2026-08-22-n2-knowledge-rebuild/README.md)替代。当前状态只看 [`docs/plans/README.md`](../../../plans/README.md)。

## 结论

N2 不应该沿用 N3 的平铺章节结构。N2 要先拆清楚三层：

- `n2/knowledge/`：文字词汇、语法、敬语这些长期知识体系。
- `n2/exam/`：阅读、听力、限时、模拟、错题和疲劳管理这些考试执行系统。
- `shared/`：词汇、社区元数据和跨域工具这些辅助系统；`docs/plans/` 继续放治理记录。

本计划不从 `17` 开始。`docs/plans/00-16` 属于 N3 Compass 历史整改；N2 使用本目录内的独立 `00-06` 计划序列。第 06 轮之后进入[知识体系学习化长计划](knowledge-buildout/README.md)，不要直接把社区元数据生成成学习页。

## 执行顺序

| 轮次 | 文档 | 目标 |
|---:|---|---|
| 00 | [总纲](00-master-plan.md) | 定义 N2 项目目标、目录边界和执行顺序 |
| 01 | [N3 归档](01-n3-archive.md) | 归档 N3 学习内容；辅助系统后续收敛到 `shared/` |
| 02 | [N2 知识体系](02-knowledge-architecture.md) | 建立文字词汇、语法、敬语三大知识主干 |
| 03 | [考试执行系统](03-exam-operations.md) | 承接阅读、听力、限时、模拟和疲劳复盘 |
| 04 | [工程和数据层](04-engineering-data.md) | 规划 N2 词表接入、脚本升级和测试边界 |
| 05 | [稳定验收](05-stabilization.md) | 完成断链、生成、测试和提交前验收 |
| 06 | [社区元数据导入](06-community-metadata-import.md) | 抓取 Hanabira/Bluskyo N2 社区元数据，先隔离落库再转知识体系 |
| 08 | [全量语法和词汇完成](knowledge-buildout/08-full-grammar-vocab-completion.md) | 补齐 191 条语法和 1809 个 N2 词的全量学习入口并 review |
| 09 | [词汇释义与归类正确性门禁](knowledge-buildout/09-vocab-meaning-classification-quality-gate.md) | 把 N2 1809 个词的释义和分类审查推进到正式数据层 |

## 知识体系学习化长计划

社区元数据导入完成后，下一步不是直接生成内容，而是按 [knowledge-buildout](knowledge-buildout/README.md) 的 milestone 推进。

| 轮次 | 文档 | 目标 |
|---:|---|---|
| 01 | [语法分组和取舍](knowledge-buildout/01-grammar-curation.md) | 把 Hanabira 191 条语法分组、定优先级、决定去向 |
| 02 | [语法学习页](knowledge-buildout/02-grammar-learning-pages.md) | 把 core 语法写成可复习、可做题的学习页 |
| 03 | [语法训练](knowledge-buildout/03-grammar-drills.md) | 构建文法选择、语序、近义辨析训练 |
| 04 | [词汇接入](knowledge-buildout/04-vocab-intake.md) | 用社区票和正式词库决定 N2 词汇清洗顺序 |
| 05 | [词汇学习页](knowledge-buildout/05-vocab-learning-pages.md) | 把高优先级词汇转成可学习内容 |
| 06 | [敬语体系](knowledge-buildout/06-keigo-buildout.md) | 单独补敬语和待遇表达体系 |
| 07 | [学习循环](knowledge-buildout/07-study-loop.md) | 把知识页、错题、模拟、疲劳问题接进复习闭环 |
| 08 | [全量语法和词汇完成](knowledge-buildout/08-full-grammar-vocab-completion.md) | 补齐 191 条语法和 1809 个 N2 词的全量学习入口 |
| 09 | [词汇释义与归类正确性门禁](knowledge-buildout/09-vocab-meaning-classification-quality-gate.md) | 修正正式词库的 N2 释义审查和分类门禁 |

长计划的完成证据统一记录在 [evidence.md](knowledge-buildout/evidence.md)，关键取舍记录在 [decisions.md](knowledge-buildout/decisions.md)。

## 当前进度

| 轮次 | 状态 | 证据 |
|---:|---|---|
| 00 | 已完成 | 已创建 N2 根入口、总计划和 dashboard |
| 01 | 已完成 | N3 学习内容已迁入 `n3/`，辅助系统已在后续重构中收敛到 `shared/` |
| 02 | 已完成 | 已创建 `n2/knowledge/moji-goi`、`n2/knowledge/grammar`、`n2/knowledge/keigo` |
| 03 | 已完成 | 已创建 `n2/exam/reading.md`、`n2/exam/listening.md`、`n2/exam/timing.md`、`n2/exam/mock-tests.md`、`n2/exam/error-log.md` |
| 04 | 已完成 | 已接入 N2 原始词表，生成 `jlpt-n2-n3-n4-n5.csv` 和 N2/N3/N4/N5 Markdown 词表 |
| 05 | 已完成 | 已通过统一测试、生成检查、Markdown 链接检查和 diff 检查 |
| 06 | 已完成 | 已抓取 Hanabira/Bluskyo N2 社区元数据到 `shared/community/data/`，并通过社区元数据检查 |
| knowledge-buildout 01-09 | 已完成 | 已完成语法、训练、词汇学习页、敬语体系、学习循环、191 条语法全量入口、1809 个 N2 词全量入口和正式词库质量门禁 |

## 全局规则

- 固定在 `main` 上直接修改，不建临时分支。
- 每轮开始前先运行 `git status --short`，确认不覆盖已有未提交内容。
- N3 学习内容只归档，不在归档时重写。
- 生成产物不能手改；词汇问题必须回到 `shared/vocab/data/**` 和 `shared/vocab/scripts/**`。
- 社区来源先进入 `shared/community/data/**`，确认后再转入正式知识体系或正式词库。
- 学习内容必须满足 knowledge-buildout 的 Learning-Ready Criteria；只有索引或机器释义不算可学习。
- 阅读和听力归入 `n2/exam/`，不要继续当作知识体系主干。
- 每轮结束前必须完成本轮验证命令和 checklist。

## 完成标准

- N3 内容能从归档入口完整查回。
- 根目录服务 N2 当前备考目标，不再混用 N3 直考叙述。
- `n2/knowledge/` 能承载文字词汇、语法、敬语三大体系。
- `n2/exam/` 能承接限时、模拟、错题、听力疲劳和阅读执行策略。
- 辅助系统收敛到 `shared/vocab/`、`shared/community/` 和 `shared/tools/`，不再保留根目录 scripts、data、tests。
