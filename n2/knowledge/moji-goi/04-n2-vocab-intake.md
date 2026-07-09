# N2 文字・語彙 04：词汇接入看板

## 1. 结论

本页不是背诵页。它只回答一个问题：正式 N2 词库里，哪些词应该先人工清洗。

主词库仍是 `shared/vocab/data/jlpt-n2-n3-n4-n5.csv`。社区来源只进入 `shared/community/data/vocab/intake-priority.csv` 的 `community_sources`，用于排序和发现冲突，不改词义、不改等级、不覆盖 `shared/vocab/data/**`。

## 2. 数据关系

| 层 | 文件 | 用途 |
|---|---|---|
| 正式词库 | `shared/vocab/data/jlpt-n2-n3-n4-n5.csv` | 当前可查询、可生成的本地词库。 |
| 社区候选票 | `shared/community/data/vocab/source-votes.csv` | Hanabira / Bluskyo 的 N2 候选命中，只作为 C 级候选证据。 |
| 接入队列 | `shared/community/data/vocab/intake-priority.csv` | 把正式 N2 词库全部排进清洗优先级。 |
| 生成词表 | `shared/vocab/generated/**` | 不在本轮改动。 |

规则很简单：正式词库决定“有哪些词”；社区票只影响“先查哪些词”。

## 3. 当前统计

| 项 | 数量 |
|---|---:|
| 正式 N2 条目 | 1809 |
| 社区票命中 | 1494 |
| 无社区票 | 315 |

| priority | 数量 | 含义 |
|---|---:|---|
| 1 | 480 | 第一批人工清洗队列。只允许阅读抽象、动作动词、逻辑/评价/变化相关条目进入，并受容量限制。 |
| 2 | 876 | 第二批队列。社区命中，但不是第一批。 |
| 3 | 453 | 暂缓。低优先级、无社区票、已 reviewed 或等错题触发。 |

| next_action | 数量 |
|---|---:|
| `manual_review` | 480 |
| `queue_after_p1` | 875 |
| `defer_until_error_or_source` | 312 |
| `defer` | 127 |
| `keep_reviewed` | 13 |
| `manual_review_reading_conflict` | 2 |

## 4. Priority 1 分布

| study_domain | 数量 |
|---|---:|
| 阅读抽象词/因果/变化/评价/比较 | 257 |
| 动作动词 | 223 |

| semantic_group | 数量 |
|---|---:|
| 其他抽象 | 170 |
| 其他动作 | 110 |
| 手部操作 | 23 |
| 移动到达 | 17 |
| 出入放置 | 15 |
| 自然变化 | 13 |
| 时间抽象 | 11 |
| 范围限定 | 11 |
| 社会行为 | 10 |
| 语言文本 | 10 |
| 判断评价 | 10 |
| 方法条件 | 7 |
| 规则制度 | 7 |
| 损坏消失 | 6 |
| 感知认知 | 6 |

## 5. 已标出的冲突

| expression | reading | priority | next_action | 原因 |
|---|---|---:|---|---|
| 蒸す | ふす | 2 | `manual_review_reading_conflict` | 社区票只按 expression 命中，读音不一致。 |
| 琴 | きん | 3 | `manual_review_reading_conflict` | 社区票只按 expression 命中，读音不一致。 |

这两条不能直接进入学习页。下一步要查词典事实和当前 open-anki 行，再决定是否修 `shared/vocab/data/**`。

## 6. 使用方式

| 场景 | 动作 |
|---|---|
| 准备人工清洗 | 先过滤 `priority=1,next_action=manual_review`。 |
| 遇到读音冲突 | 过滤 `next_action=manual_review_reading_conflict`，先查词典事实。 |
| 错题触发词义怀疑 | 查 `intake-priority.csv`，如果是 P2/P3，可提前拉入人工清洗。 |
| 要生成背诵页 | 停止。本页不是背诵入口，不能直接生成 `shared/vocab/generated/**`。 |

## 7. 下一轮入口

下一轮 [05-vocab-learning-pages](../../../docs/plans/n2/knowledge-buildout/05-vocab-learning-pages.md) 不能直接吃全部 P1。正确做法是先抽一小批 P1，例如 80-120 个，人工确认中文释义、读音、词性、搭配和考试信号，再进入学习页。
