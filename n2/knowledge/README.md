# N2 知识体系

## 1. 结论

N2 的知识体系只保留三条主线：文字词汇、语法、敬语。阅读、听力、限时和模拟不属于知识主干，它们是调用知识的考试执行场景。

如果一道题错了，先判断它是知识错误、执行错误、时间错误、疲劳错误还是数据错误，再回流到对应位置。错题不能只写答案。

## 2. 主入口

| 主线 | 入口 | 解决的问题 |
|---|---|---|
| 文字・語彙 | [moji-goi](moji-goi/index.md) / [构词记忆路径](moji-goi/word-formation/index.md) / [N2 全量词汇](moji-goi/n2-full/index.md) | 汉字读音、构词、和语、固定表达、外来语、搭配、语域；N2 1809 词全量入口 |
| 文法 | [grammar](grammar/index.md) / [N2 全量语法](grammar/full/index.md) | 接续、语义边界、逻辑关系、语序、长句拆块；N2 191 条全量入口 |
| 敬語・待遇表現 | [keigo](keigo/index.md) | 动作主体、内外关系、尊敬语、谦让语、服务场景 |
| 学习循环 | [review-loop](review-loop.md) | 错题归因、知识回流、执行回流、数据回流、复测 |

## 3. 学习顺序

| 场景 | 动作 |
|---|---|
| 新学知识 | 先进对应主线页，确认来源、边界、考试信号和易混点。 |
| 做题错误 | 写入 [error-log](../exam/error-log.md)，不要直接开新资料。 |
| 限时变形 | 回 [timing](../exam/timing.md)，固定考场动作。 |
| 阅读定位慢 | 回 [reading](../exam/reading.md)，练题干先行和段落功能。 |
| 听力后半段掉线 | 回 [listening](../exam/listening.md)，做疲劳状态训练。 |
| 释义或读音可疑 | 回 `shared/vocab/data/**` 或 `shared/community/data/**`，不要手改 `shared/vocab/generated/**`。 |

## 4. 回流规则

| 错误类型 | 判断标准 | 回流 |
|---|---|---|
| 知识错误 | 不知道接续、词义、敬语主体或语义边界 | `n2/knowledge/grammar`、`n2/knowledge/moji-goi`、`n2/knowledge/keigo` |
| 执行错误 | 知道但考场步骤错，定位、选项先行、最终决定漏掉 | `n2/exam/reading.md`、`n2/exam/listening.md`、`n2/exam/timing.md` |
| 时间错误 | 逐字读、反复确认、跳题失败 | `n2/exam/timing.md` |
| 疲劳错误 | 后半场迟钝、颈椎痛、关节痛、注意力下滑 | `n2/exam/listening.md`、`n2/exam/timing.md` |
| 数据错误 | 词义、读音、来源、生成结果可疑 | `shared/vocab/data/**`、`shared/community/data/**` |

## 5. 完成标准

| 检查项 | 标准 |
|---|---|
| 知识页 | 有中文重写、边界、考试信号、易混、最小练习或错题入口。 |
| 错题 | 有错误类型、知识回流、执行回流、数据回流、下次复测。 |
| 模拟 | 能定位最大崩盘点，不只记录分数。 |
| 数据修正 | 走数据层和脚本验证，不手改生成页。 |
