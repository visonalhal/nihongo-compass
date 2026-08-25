# M1 学习模板与三领域试点

## Goal

在扩写全量课程前，用 grammar、moji-goi、keigo 各一个真实 lesson 验证 summary-first、对比驱动和课末小测的内容合同。

## Non-Goals

- 不一次重写整个领域。
- 不为了保留旧文件名迁就错误分组。
- 不在试点中建立新生成器。
- 不用文件数量或字段计数宣布模板可用。

## Scope

- Grammar 试点：`grammar/01-time-phase-state.md`，覆盖动作阶段、状态和至少一个真实近义组。
- Moji-goi 试点：`moji-goi/04-semantic-contrasts.md`，覆盖至少一个包含读音、核心义、搭配和语境差异的近义词群。
- Keigo 试点：`keigo/03-speech-acts.md`，覆盖至少一个能明确人物关系和礼貌差异的请求或拒绝场景。
- 三个领域的 index 草案，只提供学习顺序，不提供状态和数据入口。

## Checklist

- [x] 每个试点先写 `## 本课小结`。
- [x] 每个 learning unit 先写 `> 小结：`。
- [x] Grammar 试点核验所有接续、语义边界和例句。
- [x] Moji-goi 试点核验所有读音、词义、助词搭配和例句。
- [x] Keigo 试点核验动作主体、对话对象、内外关系和礼貌程度。
- [x] 每个试点只有一组课末小测和答案。
- [x] 每个试点至少包含一道不能靠中文直译回答的辨析题。
- [x] 完成独立于结构脚本的逐项内容 review。
- [x] 把 review 发现的问题回写内容合同或决策记录，再决定是否进入 M2。

## Acceptance Criteria

- 三个试点均可在不查看来源、ID 或考试标签的情况下独立学习。
- 学习者读完每个 unit 的小结后，能说明核心功能；读完正文后，能解释至少一个使用边界。
- Grammar 试点不存在接续错误、把多个功能压成同一句泛化解释或不自然例句。
- Moji-goi 试点不存在英语同源词直译、通用伪例句或无依据的助词搭配。
- Keigo 试点不把“较直接”写成“错误”，并能解释形式选择中的人物关系。
- 小测题干不泄露答案；答案解释指出决定性语言线索。
- 内容 reviewer 明确记录模板可以扩展的依据，而不是只判断三个样本格式整齐。

## Validation

```bash
rg -n '^## 本课小结$|^> 小结：|^## 小测$|^## 答案$' \
  n2/knowledge/grammar/01-time-phase-state.md \
  n2/knowledge/moji-goi/04-semantic-contrasts.md \
  n2/knowledge/keigo/03-speech-acts.md
if rg -n '来源：|状态：|priority|考试信号：|错题回流：|^- 回流：|hanabira-n2-|shared/(community|vocab)/' \
  n2/knowledge/grammar/01-time-phase-state.md \
  n2/knowledge/moji-goi/04-semantic-contrasts.md \
  n2/knowledge/keigo/03-speech-acts.md; then exit 1; fi
git diff --check
```

人工 review 记录必须写入 `evidence.md`，包括：

- review 文件；
- 发现的问题；
- 修改结果；
- 模板是否批准扩展。

## Failure Signals

- 为通过结构检查而机械添加小结、对比表或小测。
- 三个试点仍然是一词一条或一语法一记录的表格。
- reviewer 只能判断“格式整齐”，不能判断用法是否准确。
- 试点需要引用旧 full/index 才能理解。

## Result

Completed，2026-08-22。

- 三个试点均按 summary-first 合同完成，并各保留一组课末小测。
- review 发现 `～一方だ` 的一个正面例句虽可解释但不够自然，已换成中性单向趋势例句。
- 敬语请求按动作主体重新核验，避免把许可形式当作通用请求敬语。
- 实施 agent 完成逐项内容 QA 并扩展模板；这不是独立学习者批准。2026-08-25 的后续 review 发现课末小测合同仍有缺口，修正记录见 [evidence](./evidence.md)。
