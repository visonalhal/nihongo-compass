# Nihongo Compass 全局计划索引

## 结论

当前项目名是 **Nihongo Compass**。计划文档分三类：

- 当前结构重构：[`restructure/`](restructure/README.md)。
- N2 阶段历史计划：[`n2/`](n2/README.md)。
- N3 Compass 旧整改序列：[`history/n3-compass-00-16/`](history/n3-compass-00-16/00-baseline.md)。

不要再把旧 N3 00-16 轮当成当前主线继续追加。当前学习入口在 `n2/`，共享数据和脚本入口在 `shared/`。

## 当前结构重构计划

| 轮次 | 文档 | 状态 | 目标 |
|---:|---|---|---|
| 01 | [Top-Level Learning Layout](restructure/01-top-level-learning-layout.md) | 进行中 | 建立 `n2/` 和 `n3/` 一级学习入口 |
| 02 | [Shared Vocab Consolidation](restructure/02-shared-vocab-consolidation.md) | 进行中 | 收敛词汇数据、生成物、脚本和测试 |
| 03 | [Community And Tools Consolidation](restructure/03-community-and-tools-consolidation.md) | 进行中 | 收敛社区数据和跨域生成工具 |
| 04 | [Docs And Final Validation](restructure/04-docs-and-final-validation.md) | 进行中 | 更新计划历史、全局入口和最终验证 |

证据记录在 [restructure/evidence.md](restructure/evidence.md)，关键取舍记录在 [restructure/decisions.md](restructure/decisions.md)。

## N2 阶段计划

N2 计划记录 2026 年 12 月 JLPT N2 备考体系的建立过程。结构重构完成后，计划里的活跃路径应指向 `n2/**`、`shared/**` 和 `docs/plans/**`。

| N2 轮次 | 文档 | 状态 | 目标 |
|---:|---|---|---|
| 00 | [总纲](n2/00-master-plan.md) | 已完成 | 定义 N2 项目目标、目录边界和执行顺序 |
| 01 | [N3 归档](n2/01-n3-archive.md) | 已完成 | 归档 N3 学习内容 |
| 02 | [N2 知识体系](n2/02-knowledge-architecture.md) | 已完成 | 建立文字词汇、语法、敬语三大知识主干 |
| 03 | [考试执行系统](n2/03-exam-operations.md) | 已完成 | 承接阅读、听力、限时、模拟和疲劳复盘 |
| 04 | [工程和数据层](n2/04-engineering-data.md) | 已完成 | 接入 N2 词表、升级脚本输出和测试边界 |
| 05 | [稳定验收](n2/05-stabilization.md) | 已完成 | 完成断链、生成、测试和提交前验收 |
| 06 | [社区元数据导入](n2/06-community-metadata-import.md) | 已完成 | 抓取 Hanabira/Bluskyo N2 社区元数据 |
| 08 | [全量语法和词汇完成](n2/knowledge-buildout/08-full-grammar-vocab-completion.md) | 已完成 | 补齐 191 条语法和 1809 个 N2 词的全量学习入口 |
| 09 | [词汇释义与归类正确性门禁](n2/knowledge-buildout/09-vocab-meaning-classification-quality-gate.md) | 已完成 | 把 N2 1809 个词的释义和分类审查推进到正式数据层 |

## N3 历史整改序列

`history/n3-compass-00-16/` 是旧 N3 Compass 的历史整改记录。里面保留当时的路径和命令作为证据，不作为当前结构的活跃入口。

| 轮次 | 文档 | 目标 |
|---:|---|---|
| 00 | [基线冻结](history/n3-compass-00-16/00-baseline.md) | 固定现状、记录耗时和已知问题 |
| 01 | [查询 CLI](history/n3-compass-00-16/01-query-cli.md) | 建立查词、查分类、查源数据的入口 |
| 02 | [错误标签和审计](history/n3-compass-00-16/02-issue-tags-audit.md) | 让同类错误可批量定位 |
| 03 | [数据可信模型](history/n3-compass-00-16/03-data-trust-model.md) | 拆开词义、来源、状态、记忆梗 |
| 04 | [多源证据](history/n3-compass-00-16/04-source-evidence.md) | 用多源候选和词典事实替代单一词表迷信 |
| 05 | [生成脚本模块化](history/n3-compass-00-16/05-build-script-modularization.md) | 拆薄 `build_vocab.py` |
| 06 | [测试分层](history/n3-compass-00-16/06-test-layering.md) | 建立快速验证和全量回归边界 |
| 07 | [词汇分类体系](history/n3-compass-00-16/07-vocab-taxonomy.md) | 重建服务学习和考试的 taxonomy |
| 08 | [搞笑记忆模板](history/n3-compass-00-16/08-memory-template.md) | 把幽默变成记忆机制 |
| 09 | [语法体系](history/n3-compass-00-16/09-grammar-system.md) | 把语法从句型表改成考场判断系统 |
| 10 | [阅读听力场景](history/n3-compass-00-16/10-reading-listening.md) | 把词汇语法接入 N3 题型 |
| 11 | [文件结构迁移](history/n3-compass-00-16/11-file-structure.md) | 区分学习、查表、复盘、数据源 |
| 12 | [错题闭环](history/n3-compass-00-16/12-error-log-loop.md) | 让错题反向驱动内容修正 |
| 13 | [全量质量审计](history/n3-compass-00-16/13-full-quality-audit.md) | 防止系统自洽但学习失败 |
| 14 | [稳定提交](history/n3-compass-00-16/14-stabilization.md) | 固化主线、提交、push |
| 15 | [追加质量巡检](history/n3-compass-00-16/15-post-release-quality-sweeps.md) | 继续巡检翻译、分类和防回归 |
| 16 | [动作动词页普通名词巡检](history/n3-compass-00-16/16-action-verb-pos-sweep.md) | 修复动作动词页中动作性名词的词性显示 |

## 全局规则

- 固定在 `main` 上直接修改，不建临时分支。
- 不手改 `shared/vocab/generated/**` 绕过数据和脚本。
- 发现一个错误时，优先问：它属于哪类错误，能不能批量修。
- 每轮结束前必须跑本轮文档里的验证命令。
- 没有通过标准，不进入下一轮。
