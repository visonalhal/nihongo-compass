---
doc_type: plan
status: completed
active_milestone: none
last_reviewed: 2026-08-25
---

# N2 Knowledge 重建计划

## Objective

把 `n2/knowledge/` 从来源驱动、字段驱动和覆盖率驱动的内容集合，重建成可以直接用于学习日语的课程体系。

第一目标是理解、辨析和使用日语。N2 只负责规定需要验证的语言能力，不负责决定知识目录，也不把做题流程、错题管理或数据治理塞进学习页。

## Why This Plan Exists

当前 Knowledge 不是“略显冗长”，而是内容合同错误：

- 54 份 Markdown、约 16,565 行中混入大量来源、状态、考试信号、回流和生成索引。
- 语法以 191 条候选记录和九字段模板为中心，导致错误接续、错误分组和模板化解释被批量放大。
- 词汇以 1809 词全覆盖和路由表为中心，存在错误释义、错误读音、错误词性和无真实用法的伪例句。
- 敬语把“语法错误”和“场合不够礼貌”混为一谈，且服务表达与听力表达重复。
- 练习通过数量和字段验收，但部分题目直接暴露答案，不能证明辨析或迁移能力。

因此不能在现有卡片上机械删字段。旧内容只作为候选和反例，正式学习页必须按新的内容合同重写。

## Current Status

- Plan status：Completed；2026-08-25 完成一次 post-review corrective pass。
- Active milestone：无。
- 已完成：M0–M5、22 个目标 lesson、四个当前入口、旧结构切换、全库链接、合同验证和课末小测纠偏。
- 剩余事项：独立学习者反馈属于后续使用证据，不是本计划的未完成实施项。

## Target Information Architecture

```text
n2/knowledge/
├── README.md
├── grammar/
│   ├── index.md
│   ├── 00-foundation.md
│   ├── 01-time-phase-state.md
│   ├── 02-condition-assumption.md
│   ├── 03-cause-result-purpose.md
│   ├── 04-contrast-concession.md
│   ├── 05-possibility-tendency-risk.md
│   ├── 06-obligation-prohibition-necessity.md
│   ├── 07-evaluation-degree-limit.md
│   ├── 08-basis-viewpoint-target-scope.md
│   └── 09-discourse-flow.md
├── moji-goi/
│   ├── index.md
│   ├── 01-reading-orthography.md
│   ├── 02-affixes-morphemes.md
│   ├── 03-compound-verbs.md
│   ├── 04-semantic-contrasts.md
│   ├── 05-collocations-register.md
│   ├── 06-fixed-expressions.md
│   ├── 07-mimetics.md
│   └── 08-loanwords.md
└── keigo/
    ├── index.md
    ├── 01-actor-relationship.md
    ├── 02-form-system.md
    ├── 03-speech-acts.md
    └── 04-scenario-dialogues.md
```

文件名是实施目标，不是为了保留旧链接而冻结。某个主题在 M1 试点后证明过宽或过窄时，只能通过 `decisions.md` 调整，不能在实施中悄悄漂移。

## Knowledge Content Contract

### Lesson contract

每个正文 lesson 必须：

1. 在标题后先给 `## 本课小结`，说明本课解决的语言问题。
2. 按语义或使用场景组织 2–4 个知识组，不按来源、ID、表面字形或题型堆条目。
3. 每个知识组先给判断框架，再给具体表达、词群或对话。
4. 只在确有辨析价值时使用对比表，不为满足字段而制造“易混”。
5. 以一个 `## 小测` 和一个 `## 答案` 结束；不在每张卡后重复同一种题。

### Learning-unit contract

每张语法卡、词群卡或敬语场景卡必须以这一行开头：

```text
> 小结：一句话说明它表达什么，以及最重要的使用边界。
```

正文只保留理解和使用所需的信息：

- 语法：接续、功能、自然例句、必要的语气或限制。
- 词汇：读音、核心义、常见搭配、语义对比、自然例句。
- 敬语：动作主体、对话对象、关系、表达目的、自然说法及礼貌差异。

### Forbidden noise

正式 Knowledge 页面不得包含：

- 来源 ID、CSV 路径、status、priority、review 状态或覆盖率；
- 错题回流、复测协议、完成 checklist、数据修正流程；
- 每卡重复的考试信号和模板小测；
- 罗马字标题、机器翻译残留或用英文同源词替代日语实际词义；
- `full`、`reference`、`route index`、`vocab intake` 之类的数据视图；
- 不能体现该词或语法真实用法的通用伪例句。

来源核验、候选取舍和质量证据只能进入本计划的 `evidence.md` 或 `shared/**`，不能进入学习页。

## Scope

### In scope

- 重写 `n2/knowledge/README.md` 和三个领域入口。
- 按目标信息架构重建 grammar、moji-goi、keigo 正文。
- 核验所有最终纳入学习页的接续、读音、词义、搭配、例句和语用判断。
- 在每课结尾建立不泄露答案、能检验辨析和应用的小测。
- 删除或停止生成不再属于 Knowledge 的旧页面。
- 只在防止旧内容重新生成时修改 `shared/tools/**` 的相关脚本和测试。
- 更新直接指向 Knowledge 的入口和 Markdown 链接。

### Out of scope

- 重建 `n2/exam/**` 的限时、错题或模拟系统。
- 把 1809 个 N2 候选词全部做成 Knowledge 卡片。
- 把 191 条社区语法候选全部强制纳入课程。
- 全面清洗 `shared/vocab/data/**`；只有正式课程实际使用且已确认错误的条目才进入数据修正。
- 新建学习打卡、复习间隔或 dashboard 统计系统。
- 用新的索引、reference 页或 archive 副本把旧噪音重新搬回 `n2/knowledge/`。

## Milestone Order

| Milestone | Document | Outcome | Status |
|---|---|---|---|
| M0 | [基线与内容合同](./m0-baseline-and-content-contract.md) | 固定现状、目标结构、删除边界和人工验收样本 | Completed |
| M1 | [模板与三领域试点](./m1-learning-template-and-pilots.md) | 用 grammar、moji-goi、keigo 各一个真实 lesson 验证合同 | Completed |
| M2 | [Grammar 重建](./m2-grammar-rebuild.md) | 完成按语言功能组织的语法课程 | Completed |
| M3 | [文字・語彙重建](./m3-moji-goi-rebuild.md) | 完成读音、构词、词义辨析和搭配课程 | Completed |
| M4 | [敬语重建](./m4-keigo-rebuild.md) | 完成人物关系、形式、言语行为和场景对话课程 | Completed |
| M5 | [切换与最终验收](./m5-cutover-and-validation.md) | 移除旧噪音、更新入口并完成全库验证 | Completed |

M0 完成后才能开始 M1；M1 必须经过独立于结构脚本的逐项内容 review，确认模板没有重新变成字段表，才能扩展到 M2–M4。一个时刻只允许一个 active milestone。

2026-08-25 纠偏：2026-08-22 的同一 agent 检查只能算内部内容 QA，不能当作独立学习者验证。后续 review 发现多课小测直接泄露中文功能标签，修正后才重新满足 Quiz quality；独立学习者可用性仍不在本计划的完成声明内。

## Cross-Milestone Invariants

- Knowledge 只承担日语知识，不承担来源追踪、项目状态或错题运营。
- 学习顺序由语言依赖和辨析关系决定，不由 CSV 顺序、ID 或生成脚本决定。
- “全量覆盖”不能作为内容质量的替代指标。
- 最终纳入的每一条日语内容都必须人工核验；结构检查只能辅助，不能代替语言 review。
- 旧内容在对应新 lesson 验收前不得删除；新 lesson 验收后不得保留平行旧入口。
- 对正式词库的修改必须遵守根 `AGENTS.md` 的数据和生成验证规则。
- `.obsidian/**` 不在本计划范围内。

## Plan-Level Acceptance Criteria

### Architecture

- `n2/knowledge/` 只有一个根入口和 grammar、moji-goi、keigo 三个领域。
- 所有正文都能从根入口按明确顺序到达；不存在“core/full/reference/generated”平行学习入口。
- `review-loop.md`、独立 drills、全量词表和路由索引不再位于 Knowledge。

### Learning quality

- 每个正文 lesson 都有本课小结、知识组、课末小测和答案。
- 每个 learning unit 都以 `> 小结：` 开始。
- 每个语法表达的接续、语义和例句均已人工核验。
- 每个纳入课程的词都有正确读音、中文核心义、真实搭配或对比及自然例句。
- 每个敬语场景都能回答“谁做、对谁说、为什么使用该形式”。
- “不能这样说”只用于语法或语义确实不成立的表达；礼貌度问题必须说明场景差异。

### Quiz quality

- 每课只有一组课末小测和答案，不重复 per-card quiz。
- 小测至少覆盖识别和应用；有近义组时必须包含对比判断。
- 题干不直接写出目标标签、原卡解释或完整答案句。
- 答案解释说明决定性语言线索，不复制整张卡。

### Noise gate

以下检索在正文 lesson 中必须为零：

```text
来源：
状态：
priority
考试信号：
错题回流：
回流：
hanabira-n2-
shared/community/
shared/vocab/
```

### Validation

- 所有内部 Markdown 链接存在。
- `git diff --check` 通过。
- 普通 Markdown 改动完成人工标题层级、导航和 checklist 核对。
- 如果修改 `shared/tools/**`、`shared/vocab/**` 或 `shared/community/**`，运行根 `AGENTS.md` 指定的对应测试和 `--check` 命令。
- `evidence.md` 对每个 milestone 的每条验收标准给出直接证据，不以文件数量代替内容 review。

## Master Checklist

- [x] M0 已冻结基线、内容合同、目标目录和旧文件处置表。
- [x] M1 三个试点 lesson 已完成并通过人工 review。
- [x] M2 Grammar 已按功能和辨析关系重建。
- [x] M3 文字・語彙已按读音、构词、词义和用法重建。
- [x] M4 敬语已按人物关系、言语行为和场景重建。
- [x] M5 已移除旧 Knowledge 噪音并切换所有入口。
- [x] 自动检查、人工语言 review 和课末小测 review 均有证据。
- [x] 所有开放决策已关闭或明确接受剩余风险。
- [x] 当前知识结构已回写入口文档，旧完成声明不再定义现状。

## Completion Boundary

只有当 M0–M5 全部满足显式验收标准、`evidence.md` 存在直接证据、Knowledge 中不存在平行旧入口、最终人工 review 未发现阻断性语言错误时，本计划才能标记 completed。

“页面已生成”“条目数量达标”“脚本通过”只能证明实施存在，不能单独证明 Knowledge 可学习。

本计划在 2026-08-22 完成架构切换，并在 2026-08-25 根据 post-review findings 完成纠偏。直接证据见 [evidence](./evidence.md)；[M5 内部迁移检查](./m5-learning-validation.md) 只证明内容内部可推出，不作为独立学习者验证。
