# N2 学习循环和错题回流

## 1. 结论

错题本的本质不是存错题，而是强制路由：知识错误回知识页，执行错误回考试动作，数据错误回数据层，疲劳错误回状态训练。

只写“下次注意”没有价值。N2 的真实风险是考场调用慢、逐字读、后半场疲劳和知识边界不清，这些问题必须分开处理。

## 2. 闭环流程

| 步骤 | 动作 | 产物 |
|---:|---|---|
| 1 | 做完题后只记录题型、症状、错误答案和正确答案 | [error-log](../exam/error-log.md) 草稿 |
| 2 | 判断错误类型：知识错误、执行错误、时间错误、疲劳错误、数据错误 | 错误类型 |
| 3 | 写清知识回流、执行回流、数据回流 | 三条回流路径 |
| 4 | 当天只做一个修正动作 | 更新知识页、执行训练或数据修正 |
| 5 | 设置下次复测 | 3 天、7 天或下一次模拟 |

## 3. 错题记录字段

| 字段 | 要求 |
|---|---|
| 日期 | 真实记录日期。 |
| 题型 | 文法选择、语序、词汇、阅读、听力、模拟复盘。 |
| 错误类型 | 知识错误、执行错误、时间错误、疲劳错误、数据错误，只选主因。 |
| 知识回流 | 指向 `grammar`、`moji-goi` 或 `keigo` 的具体页。 |
| 执行回流 | 指向 `n2/exam/timing.md`、`n2/exam/reading.md` 或 `n2/exam/listening.md`。 |
| 数据回流 | 指向 `shared/vocab/data/**` 或 `shared/community/data/**`；无数据问题写 `无`。 |
| 下次复测 | 写具体复测时间或下一次材料。 |

## 4. 20 题样本演练

这组不是正式错题库，是验收样本。目的只有一个：证明 5 个文法选择、5 个语序、5 个词汇、3 个阅读执行、2 个听力疲劳都能被路由。

| id | 日期 | 题型 | 错误类型 | 症状 | 知识回流 | 执行回流 | 数据回流 | 下次复测 |
|---|---|---|---|---|---|---|---|---|
| R01 | 2026-07-09 | 文法选择 | 知识错误 | `一方だ` 和 `ばかりだ` 都看成变化 | [evaluation-limit](grammar/03-evaluation-limit.md) | [timing](../exam/timing.md) | 无 | 3 天后重做同组 |
| R02 | 2026-07-09 | 文法选择 | 知识错误 | `からすると` 的评价视角误判 | [evaluation-limit](grammar/03-evaluation-limit.md) | [timing](../exam/timing.md) | [curation](../../shared/community/data/grammar/curation.csv) 抽查来源 | 3 天后重做 |
| R03 | 2026-07-09 | 文法选择 | 执行错误 | 先通读全文，选项判断延迟 | [logic-connectors](grammar/02-logic-connectors.md) | [timing](../exam/timing.md) | 无 | 下一组限时题 |
| R04 | 2026-07-09 | 文法选择 | 知识错误 | `ものだ` 和 `ことだ` 语气混 | [evaluation-limit](grammar/03-evaluation-limit.md) | [timing](../exam/timing.md) | 无 | 7 天后混测 |
| R05 | 2026-07-09 | 文法选择 | 时间错误 | 60 秒后仍反复确认 | [pattern-index](grammar/06-pattern-index.md) | [timing](../exam/timing.md) | 无 | 下一次 10 题限时 |
| R06 | 2026-07-09 | 语序 | 知识错误 | 形式名词块没有整体移动 | [structure-forms](grammar/01-structure-forms.md) | [timing](../exam/timing.md) | 无 | 3 天后语序 5 题 |
| R07 | 2026-07-09 | 语序 | 知识错误 | `にしたがって` 拆错块 | [logic-connectors](grammar/02-logic-connectors.md) | [timing](../exam/timing.md) | 无 | 3 天后重排 |
| R08 | 2026-07-09 | 语序 | 执行错误 | 不先找固定搭配，直接排全句 | [formal-written-register](grammar/05-formal-written-register.md) | [timing](../exam/timing.md) | 无 | 下一组语序题 |
| R09 | 2026-07-09 | 语序 | 知识错误 | `をもとに` 和 `にもとづいて` 混 | [logic-connectors](grammar/02-logic-connectors.md) | [timing](../exam/timing.md) | 无 | 7 天后混测 |
| R10 | 2026-07-09 | 语序 | 时间错误 | 长修饰语没有切块 | [structure-forms](grammar/01-structure-forms.md) | [reading](../exam/reading.md) | 无 | 下一次长句拆块 |
| R11 | 2026-07-09 | 词汇 | 知识错误 | 抽象评价词只记中文，读文反应慢 | [abstract-functions](moji-goi/05-abstract-functions.md) | [reading](../exam/reading.md) | [review-status](../../shared/vocab/data/review-status.csv) | 3 天后复测 |
| R12 | 2026-07-09 | 词汇 | 数据错误 | 读音候选冲突，需要查正式源 | [kanji-reading](moji-goi/01-kanji-reading.md) | 无 | [manual-meanings](../../shared/vocab/data/manual-meanings.csv) | 修数据后复测 |
| R13 | 2026-07-09 | 词汇 | 知识错误 | 动作动词没有搭配对象 | [action-verbs](moji-goi/06-action-verbs.md) | [reading](../exam/reading.md) | 无 | 7 天后搭配题 |
| R14 | 2026-07-09 | 词汇 | 知识错误 | 书面语和口语词感混 | [register-collocations](moji-goi/07-register-collocations.md) | [reading](../exam/reading.md) | 无 | 下一篇阅读 |
| R15 | 2026-07-09 | 词汇 | 数据错误 | 社区票有词形但正式释义未审 | [vocab-intake](moji-goi/04-n2-vocab-intake.md) | 无 | [intake-priority](../../shared/community/data/vocab/intake-priority.csv) | 人工审后复测 |
| R16 | 2026-07-09 | 阅读 | 执行错误 | 题干没先行，定位慢 | [grammar](grammar/index.md) | [reading](../exam/reading.md) | 无 | 下一篇限时阅读 |
| R17 | 2026-07-09 | 阅读 | 时间错误 | 长文逐句翻译，后题没时间 | [logic-connectors](grammar/02-logic-connectors.md) | [timing](../exam/timing.md) | 无 | 下一次段落功能训练 |
| R18 | 2026-07-09 | 阅读 | 执行错误 | 态度词漏掉，作者立场反了 | [abstract-functions](moji-goi/05-abstract-functions.md) | [reading](../exam/reading.md) | 无 | 3 天后态度题 |
| R19 | 2026-07-09 | 听力 | 疲劳错误 | 后置听力时最终决定漏听 | [keigo-listening](keigo/04-workplace-listening.md) | [listening](../exam/listening.md) | 无 | 下一次后置听力 |
| R20 | 2026-07-09 | 听力 | 疲劳错误 | 颈椎痛后注意力下降 | [keigo](keigo/index.md) | [listening](../exam/listening.md)、[timing](../exam/timing.md) | 无 | 下次模拟记录身体状态 |

## 5. 复测规则

| 情况 | 复测 |
|---|---|
| 知识错误 | 3 天后同类 5 题；仍错则回知识页补边界。 |
| 执行错误 | 下一次限时训练只练一个动作，不扩题量。 |
| 时间错误 | 设 60 秒止损线，超时题只做标记回收。 |
| 疲劳错误 | 必须安排后置听力，记录身体状态。 |
| 数据错误 | 先修 `shared/vocab/data/**` 或 `shared/community/data/**`，再运行对应校验。 |

## 6. 词汇构词路径复测

词汇主路径见 [全量构词记忆路径](moji-goi/word-formation/index.md)，复测记录写入 `n2/progress/vocab-recall.csv`。

| 项目 | 规则 |
|---|---|
| 测试类型 | 词义回忆、读音回忆、语境选择；词元路线另加同族猜义。 |
| 间隔 | 固定记录 3、7、30 日。 |
| 有效样本 | 某路径至少 20 次 30 日测试后，才报告描述性回忆率。 |
| 路径回退 | 30 日正确率低于 70%，或同一词连续两次失败，回到整词、读音和搭配路线。 |
| 家族修订 | `family_inference` 方向正确率低于 70%，重写家族核心义或撤销关系。 |

## 7. 失败信号

| 信号 | 处理 |
|---|---|
| 错题记录没有错误类型 | 这条记录无效，补类型。 |
| 知识回流只写“复习语法” | 无效，必须指到具体页。 |
| 执行回流只写“注意时间” | 无效，必须指到限时、阅读或听力动作。 |
| 疲劳错误写成“下次集中” | 无效，必须调整模拟位置、坐姿或听力前任务。 |
| 数据错误没有数据入口 | 无效，必须指向 `shared/vocab/data/**` 或 `shared/community/data/**`。 |
| 只看构词页但没有 3/7/30 日记录 | 无法判断路线有效，不能把页面完成当学习验证。 |
