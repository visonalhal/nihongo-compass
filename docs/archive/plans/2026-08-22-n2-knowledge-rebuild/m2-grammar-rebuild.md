# M2 Grammar 重建

## Goal

按语言功能和真实辨析关系重建 Grammar，使学习者能够理解接续、前后项关系、语气限制和篇章作用，而不是记住 source group 或中文标签。

## Non-Goals

- 不追求 Hanabira 191 条候选全量入课。
- 不把同含 `こと`、`もの`、`わけ` 的表达自动归为一组。
- 不建立独立题库或逐卡小测。
- 不把限时、错题回流和做题流程写进 grammar lesson。

## Scope

目标 lesson：

1. 接续基础与句子切分
2. 时间、阶段与状态
3. 条件、假设与前提
4. 原因、结果与目的
5. 转折、让步与对比
6. 可能性、倾向与风险
7. 义务、禁止与不得已
8. 评价、程度、限定与部分否定
9. 依据、视角、对象与范围
10. 连接词与篇章推进

## Checklist

- [x] 更新 grammar index，只保留目标、先修关系和学习顺序。
- [x] 完成 10 个目标 lesson；如调整数量，先记录决策。
- [x] 每个语法表达核验正确接续。
- [x] 每个语法表达用一句具体中文说明核心功能。
- [x] 每个语法表达至少有一个自然日语例句和中文含义。
- [x] 只有存在真实限制时才写边界。
- [x] 每个近义组有明确的决定性差异，不用泛化的“看上下文”。
- [x] 每课小测覆盖形式选择和实际使用；篇章课包含前后文关系判断。
- [x] 对现有高风险项逐项复核：`ことなく`、`上で`、`ままに`、`あまり`、`がち`、`っこない`、`ばかりだ`、`わけ` 系、`次第` 系和连接词组。
- [x] 完成一次全量人工语言 review 和一次交叉抽检。

## Acceptance Criteria

- 目标 10 个 lesson 均符合 plan-level lesson contract。
- 所有纳入课程的接续、含义、限制和例句均有人工 review 记录。
- 同一表达的多种功能被明确拆分；不同表达不会因共享表面字形而被错误合并。
- 每个对比表至少给出一个可观察差异：接续、主体、时间关系、说话人态度、语域或后项限制。
- 不存在“把前项名词化”“看前后谓语”“表达 A/B 关系”这类无法独立指导选择的泛化核心说明。
- 课末小测覆盖三类能力：选择合适形式、组合自然句子、判断篇章关系；不要求每课机械覆盖全部三类。
- Grammar 正文的 forbidden-noise 检索为零。
- 旧 `grammar/full/**`、`grammar/drills/**` 和去向索引不再被新入口引用。

## Validation

```bash
find n2/knowledge/grammar -maxdepth 1 -type f -name '*.md' | sort
rg -n '^## 本课小结$|^> 小结：|^## 小测$|^## 答案$' \
  n2/knowledge/grammar/{00-foundation,01-time-phase-state,02-condition-assumption,03-cause-result-purpose,04-contrast-concession,05-possibility-tendency-risk,06-obligation-prohibition-necessity,07-evaluation-degree-limit,08-basis-viewpoint-target-scope,09-discourse-flow}.md
if rg -n '来源：|状态：|priority|考试信号：|错题回流：|^- 回流：|hanabira-n2-|shared/community/' \
  n2/knowledge/grammar/{00-foundation,01-time-phase-state,02-condition-assumption,03-cause-result-purpose,04-contrast-concession,05-possibility-tendency-risk,06-obligation-prohibition-necessity,07-evaluation-degree-limit,08-basis-viewpoint-target-scope,09-discourse-flow}.md; then exit 1; fi
git diff --check
```

人工验证：

- 每课至少抽一组近义表达，不看标题只根据语境完成选择并解释理由。
- 随机抽取全部课程中至少 20 个例句，检查自然度、接续、主体和中文含义。
- 对高风险项进行 100% review，不以随机抽检替代。

## Failure Signals

- 章节仍由旧 `function_group` 或候选 ID 决定。
- 为追求候选覆盖率加入低价值、错误或无法解释的表达。
- 接续正确但例句不体现核心功能。
- 对比说明只是重复中文翻译，没有给出可用于实际判断的差异。
- 小测继续复用卡片原句或直接显示目标标签。

## Result

Completed，2026-08-22。

- 10 个目标 lesson 全部完成，旧 core、full、reference 和 drills 不再承担学习入口。
- `ことなく`、`上で`、`ままに`、`あまり`、`がち`、`っこない`、`ばかりだ`、`わけ` 系和 `次第` 系已按独立功能复核。
- 全量人工 review 和跨课新语境验证完成；修正记录见 [evidence](./evidence.md)。
