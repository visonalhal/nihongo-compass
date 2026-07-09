# 07 Study Loop：学习循环和错题回流

## Objective

把知识页、练习、错题、模拟和疲劳问题接成复习闭环。N2 的风险不是只有“不知道”，还有考场调用慢、后半场疲劳、逐字读和反复确认。

## Non-Goals

- 不重写 `n2/exam/**`。
- 不做每日打卡系统。
- 不把所有错题都塞进一个 Markdown。

## Scope

更新或新增：

- `n2/knowledge/README.md` 或根入口中的学习循环说明。
- `n2/exam/error-log.md` 的知识回流规则。
- `n2/exam/mock-tests.md` 的 milestone 复盘入口。
- 必要时新增 `n2/knowledge/review-loop.md`。

错题记录最少包含：

```text
日期：
题型：
错误类型：
知识回流：
执行回流：
数据回流：
下次复测：
```

## Acceptance Criteria

- 错题能分到知识错误、执行错误、时间错误、疲劳错误、数据错误。
- 知识错误能回流到 grammar、moji-goi 或 keigo。
- 执行错误能回流到 `n2/exam/timing.md`、`n2/exam/reading.md` 或 `n2/exam/listening.md`。
- 数据错误能回流到 `shared/vocab/data/**` 或 `shared/community/data/**`。
- 至少完成一次 20 题样本演练，证明回流路径可用。

## Validation

```bash
rg -n "知识错误|执行错误|时间错误|疲劳错误|数据错误|知识回流|执行回流|数据回流" n2/knowledge n2/exam
rg -n "grammar|moji-goi|keigo|n2/exam/timing|shared/vocab/data|shared/community/data" n2/knowledge n2/exam
git diff --check
```

人工演练：

- 5 个文法选择错题。
- 5 个语序错题。
- 5 个词汇错题。
- 3 个阅读执行错题。
- 2 个听力疲劳错题。

## Failure Signals

- 错题只记录答案，没有归因。
- 知识错误和执行错误混在一起。
- 疲劳问题被当成“下次努力集中”。
- 数据错误没有进入数据修正入口。

## Result

MVP Validated。

已新增 `n2/knowledge/README.md` 和 `n2/knowledge/review-loop.md`，并更新：

- `n2/exam/error-log.md`
- `n2/exam/mock-tests.md`

现在错题记录必须区分知识错误、执行错误、时间错误、疲劳错误和数据错误，并显式写出知识回流、执行回流、数据回流和下次复测。已落入 20 题样本演练：5 个文法选择、5 个语序、5 个词汇、3 个阅读执行、2 个听力疲劳，证明回流路径可用。
