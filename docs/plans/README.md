# N3 Compass 全局整改计划索引

## 结论

先打技术基础，再改内容体系。原因很直接：当前最大风险不是资料少，而是数据、分类、生成、学习表达混在一起。没有查询、错误标签和分层验证，后续长任务一定漂移。

本计划按轮次执行。每轮只做本轮范围内的事，完成后按文档 checklist 验收，再进入下一轮。

## 执行顺序

| 轮次 | 文档 | 目标 |
|---:|---|---|
| 00 | [基线冻结](00-baseline.md) | 固定现状、记录耗时和已知问题 |
| 01 | [查询 CLI](01-query-cli.md) | 建立查词、查分类、查源数据的入口 |
| 02 | [错误标签和审计](02-issue-tags-audit.md) | 让同类错误可批量定位，已知坏词不能过审计 |
| 03 | [数据可信模型](03-data-trust-model.md) | 拆开词义、来源、状态、记忆梗 |
| 04 | [多源证据](04-source-evidence.md) | 用多源候选和词典事实替代单一词表迷信 |
| 05 | [生成脚本模块化](05-build-script-modularization.md) | 拆薄 `build_vocab.py`，不改变行为 |
| 06 | [测试分层](06-test-layering.md) | 建立快速验证和全量回归的边界 |
| 07 | [词汇分类体系](07-vocab-taxonomy.md) | 重建服务学习和考试的 taxonomy |
| 08 | [搞笑记忆模板](08-memory-template.md) | 把幽默变成记忆机制，不污染释义 |
| 09 | [语法体系](09-grammar-system.md) | 把语法从句型表改成考场判断系统 |
| 10 | [阅读听力场景](10-reading-listening.md) | 把词汇语法接入 N3 题型 |
| 11 | [文件结构迁移](11-file-structure.md) | 区分学习、查表、复盘、数据源 |
| 12 | [错题闭环](12-error-log-loop.md) | 让错题反向驱动内容修正 |
| 13 | [全量质量审计](13-full-quality-audit.md) | 防止系统自洽但学习失败 |
| 14 | [稳定提交](14-stabilization.md) | 固化主线、提交、push |

## 当前进度

| 轮次 | 状态 | 证据 |
|---:|---|---|
| 00 | 已完成 | [00-baseline.md](00-baseline.md) checklist 全部完成 |
| 01 | 已完成 | [01-query-cli.md](01-query-cli.md) checklist 全部完成 |
| 02 | 已完成 | [02-issue-tags-audit.md](02-issue-tags-audit.md) checklist 全部完成 |
| 03 | 已完成 | [03-data-trust-model.md](03-data-trust-model.md) checklist 全部完成 |
| 04 | 已完成 | [04-source-evidence.md](04-source-evidence.md) checklist 全部完成 |
| 05 | 已完成 | [05-build-script-modularization.md](05-build-script-modularization.md) checklist 全部完成 |
| 06 | 已完成 | [06-test-layering.md](06-test-layering.md) checklist 全部完成 |
| 07 | 已完成 | [07-vocab-taxonomy.md](07-vocab-taxonomy.md) checklist 全部完成 |
| 08 | 已完成 | [08-memory-template.md](08-memory-template.md) checklist 全部完成 |
| 09 | 已完成 | [09-grammar-system.md](09-grammar-system.md) checklist 全部完成 |
| 10 | 已完成 | [10-reading-listening.md](10-reading-listening.md) checklist 全部完成 |
| 11 | 已完成 | [11-file-structure.md](11-file-structure.md) checklist 全部完成 |
| 12 | 已完成 | [12-error-log-loop.md](12-error-log-loop.md) checklist 全部完成 |
| 13 | 已完成 | [13-full-quality-audit.md](13-full-quality-audit.md) checklist 全部完成 |
| 14 | 已完成 | [14-stabilization.md](14-stabilization.md) checklist 全部完成 |
| 15 | 已完成 | [15-post-release-quality-sweeps.md](15-post-release-quality-sweeps.md) checklist 全部完成 |
| 16 | 已完成 | [16-action-verb-pos-sweep.md](16-action-verb-pos-sweep.md) checklist 全部完成 |

## 全局规则

- 固定在 `main` 上直接修改，不建临时分支。
- 不手改生成产物绕过数据和脚本。
- 发现一个错误时，优先问：它属于哪类错误，能不能批量修。
- 每轮结束前必须跑本轮文档里的验证命令。
- 没有通过标准，不进入下一轮。
- 搞笑记忆只能服务考点，不替代准确解释。

## 全局完成标准

- 词汇数据能追溯来源和校对状态。
- 查询一个词能定位到源数据、生成页、分类、错误标签。
- 已知坏词会触发审计失败。
- 常用单元验证能快速运行，全量回归保留。
- 学习页包含考场信号、易混点、小测和记忆梗。
- 文件结构能让学习路径和查表路径分离。
- README 和路线图能解释新结构。
