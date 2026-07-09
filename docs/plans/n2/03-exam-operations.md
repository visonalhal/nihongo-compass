# N2 第 03 轮：考试执行系统

## 目标

把阅读、听力、限时、模拟、错题和身体状态管理放进独立执行层。N2 的风险不是只缺知识，而是考试时知识调用变慢、精力下降、后半场听力集中度不足。

## 实现策略

1. 创建考试目录：
   ```text
   n2/exam/
     reading.md
     listening.md
     timing.md
     mock-tests.md
     error-log.md
   ```
2. `n2/exam/reading.md` 只写执行方法：
   - 题干先行。
   - 定位关键词。
   - 长文结构判断。
   - 作者态度、转折、让步、结论定位。
3. `n2/exam/listening.md` 只写听力执行方法：
   - 任务理解、重点理解、概要理解、即时应答。
   - 最终决定、修正信息、委婉拒绝。
   - 疲劳状态下的信息抓取。
4. `n2/exam/timing.md` 处理考试节奏：
   - 文法限时。
   - 阅读跳题和回收规则。
   - 听力前补水、坐姿、颈椎和关节风险记录。
5. `n2/exam/mock-tests.md` 记录半套、整套模拟安排：
   - 每两周至少一次半套或整套。
   - 记录分数、耗时、崩盘点、疲劳状态。
6. `n2/exam/error-log.md` 承接错题闭环：
   - 错误类型包含知识错误、执行错误、时间错误、疲劳错误。
   - 知识错误回 `n2/knowledge/`。
   - 词汇数据错误回 `shared/vocab/data/**`。

## 验证策略

```bash
find exam -maxdepth 1 -type f | sort
rg -n "限时|疲劳|听力|阅读|错题|knowledge|shared/vocab/data" exam
```

人工演练：

- 模拟一题文法逐字读导致超时，能回流到 `n2/exam/timing.md`。
- 模拟一题语法接续错误，能回流到 `n2/knowledge/grammar/`。
- 模拟一题听力疲劳错，能记录到 `n2/exam/error-log.md`。

## 通过标准

- 阅读和听力不再作为根目录主干知识文件。
- 考试执行层能记录限时和疲劳问题。
- 错题能区分知识错误和执行错误。
- 模拟记录能服务 12 月 N2 冲刺。

## Checklist

- [x] 已创建 `n2/exam/reading.md`。
- [x] 已创建 `n2/exam/listening.md`。
- [x] 已创建 `n2/exam/timing.md`。
- [x] 已创建 `n2/exam/mock-tests.md`。
- [x] 已创建 `n2/exam/error-log.md`。
- [x] 已完成三类错题回流演练。

## 执行记录

- 已创建 `n2/exam/reading.md`，只放阅读执行动作和限时失败信号。
- 已创建 `n2/exam/listening.md`，加入疲劳状态训练和听力陷阱。
- 已创建 `n2/exam/timing.md`，专门处理逐字读、反复确认、跳题和身体状态。
- 已创建 `n2/exam/mock-tests.md`，记录半套/整套模拟和崩盘点。
- 已创建 `n2/exam/error-log.md`，把错题拆成知识错误、执行错误、时间错误、疲劳错误和数据错误。

演练结果：

| 演练 | 类型 | 回流 |
|---|---|---|
| 文法接续错 | `GRAMMAR-CONN` | `n2/knowledge/grammar/` |
| 阅读逐字读导致超时 | `TIMING` / `READING-EXEC` | `n2/exam/timing.md`、`n2/exam/reading.md` |
| 听力后半段疲劳漏听 | `FATIGUE` / `LISTENING-EXEC` | `n2/exam/listening.md`、`n2/exam/error-log.md` |
