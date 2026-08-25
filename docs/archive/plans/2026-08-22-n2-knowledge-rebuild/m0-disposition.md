# M0 Knowledge 文档处置表

本表覆盖 2026-08-22 基线中的全部 54 份 `n2/knowledge/**/*.md`。`replace` 表示只提取经重新核验后仍有学习价值的内容，不继承旧模板或完成状态。

## Root

| Current document | Disposition | Target | Reason |
|---|---|---|---|
| `n2/knowledge/README.md` | retain-and-rewrite | 同路径 | 改为三领域学习入口，不保留回流和完成标准。 |
| `n2/knowledge/review-loop.md` | remove-after-cutover | none | 属于学习运营，不是日语知识。 |

## Grammar

| Current document | Disposition | Target | Reason |
|---|---|---|---|
| `grammar/index.md` | retain-and-rewrite | 同路径 | 只保留目标、先修关系和课程顺序。 |
| `grammar/n3-bridge.md` | replace | `grammar/00-foundation.md` | 保留接续地基与句子切分，删除 checklist 和失败信号。 |
| `grammar/01-structure-forms.md` | replace | `grammar/00-09` 对应 lesson | 旧分组过宽且接续错误，按语言功能重写。 |
| `grammar/02-logic-connectors.md` | replace | `grammar/02-04` | 拆分条件、因果、让步。 |
| `grammar/03-evaluation-limit.md` | replace | `grammar/05-07` | 拆分可能、义务、评价与限定。 |
| `grammar/04-discourse-connectors.md` | replace | `grammar/09-discourse-flow.md` | 按篇章功能重建真实对比。 |
| `grammar/05-formal-written-register.md` | replace | `grammar/03`、`08`、`09` | “书面语”不是单一语言功能。 |
| `grammar/06-pattern-index.md` | remove-after-cutover | none | 候选去向和状态索引不属于 Knowledge。 |
| `grammar/drills/index.md` | remove-after-cutover | none | 独立题库退出 Knowledge。 |
| `grammar/drills/choice.md` | remove-after-cutover | 各 lesson 课末小测 | 旧题泄露目标且解析模板化。 |
| `grammar/drills/confusions.md` | remove-after-cutover | 各 lesson 课末小测 | 有效辨析重写后并入对应课程。 |
| `grammar/drills/long-sentence.md` | remove-after-cutover | `00-foundation.md`、`09-discourse-flow.md` 小测 | 旧题不是长句且选项无诊断价值。 |
| `grammar/drills/word-order.md` | remove-after-cutover | 各 lesson 课末小测 | 有效语序任务重写后并入课程。 |
| `grammar/full/index.md` | remove-after-cutover | none | 全量生成入口不属于 Knowledge。 |
| `grammar/full/01-discourse-connectors.md` | remove-after-cutover | none | 只作候选核验，不继承内容。 |
| `grammar/full/02-formal-written.md` | remove-after-cutover | none | 同上。 |
| `grammar/full/03-logic-connectors.md` | remove-after-cutover | none | 同上。 |
| `grammar/full/04-evaluation-limit.md` | remove-after-cutover | none | 同上。 |
| `grammar/full/05-structure-forms.md` | remove-after-cutover | none | 同上。 |
| `grammar/full/06-reference-index.md` | remove-after-cutover | none | reference/defer 状态不属于 Knowledge。 |

## Keigo

| Current document | Disposition | Target | Reason |
|---|---|---|---|
| `keigo/index.md` | retain-and-rewrite | 同路径 | 只保留依赖关系和课程顺序。 |
| `keigo/01-subject-map.md` | replace | `keigo/01-actor-relationship.md` | 保留主体与内外关系，重写成决策模型。 |
| `keigo/02-service-templates.md` | replace | `keigo/03-speech-acts.md`、`04-scenario-dialogues.md` | 从孤立模板改成言语行为和完整对话。 |
| `keigo/03-respect-humble-forms.md` | replace | `keigo/02-form-system.md` | 保留可靠形式，修正绝对化判断。 |
| `keigo/04-workplace-listening.md` | replace | `keigo/04-scenario-dialogues.md` | 删除听力策略，保留场景语用。 |

## Moji-goi Core

| Current document | Disposition | Target | Reason |
|---|---|---|---|
| `moji-goi/index.md` | retain-and-rewrite | 同路径 | 只保留能力目标和课程顺序。 |
| `moji-goi/01-kanji-reading.md` | replace | `moji-goi/01-reading-orthography.md` | 保留可靠读音知识，删除过度泛化规律。 |
| `moji-goi/02-word-formation.md` | replace | `moji-goi/02-affixes-morphemes.md`、`03-compound-verbs.md` | 将构词概览拆成可迁移知识。 |
| `moji-goi/03-abstract-words.md` | replace | `moji-goi/04-semantic-contrasts.md` | 从阅读策略改成真实近义词群。 |
| `moji-goi/04-n2-vocab-intake.md` | remove-after-cutover | none | 数据接入和 priority 队列不属于 Knowledge。 |
| `moji-goi/05-abstract-functions.md` | replace | `moji-goi/04-semantic-contrasts.md` | 旧分类和例句不可用，只重新核验候选词。 |
| `moji-goi/06-action-verbs.md` | replace | `moji-goi/03-05` | 按复合动词、语义和搭配重新归组。 |
| `moji-goi/07-register-collocations.md` | replace | `moji-goi/05-collocations-register.md`、`06-fixed-expressions.md` | 删除错误分类，保留真实语域关系。 |

## Moji-goi Full Tables

| Current document | Disposition | Target | Reason |
|---|---|---|---|
| `moji-goi/n2-full/index.md` | remove-after-cutover | none | 全量词表入口不属于 Knowledge。 |
| `moji-goi/n2-full/01-people-communication-keigo.md` | remove-after-cutover | none | 继续由正式词库承担查表。 |
| `moji-goi/n2-full/02-life-body-items.md` | remove-after-cutover | none | 同上。 |
| `moji-goi/n2-full/03-time-space-quantity.md` | remove-after-cutover | none | 同上。 |
| `moji-goi/n2-full/04-school-work-money.md` | remove-after-cutover | none | 同上。 |
| `moji-goi/n2-full/05-text-media-language.md` | remove-after-cutover | none | 同上。 |
| `moji-goi/n2-full/06-society-nature-science.md` | remove-after-cutover | none | 同上。 |
| `moji-goi/n2-full/07-abstract-logic-evaluation.md` | remove-after-cutover | none | 同上。 |
| `moji-goi/n2-full/08-action-verbs.md` | remove-after-cutover | none | 同上。 |
| `moji-goi/n2-full/09-qualities-adverbs.md` | remove-after-cutover | none | 同上。 |

## Word Formation

| Current document | Disposition | Target | Reason |
|---|---|---|---|
| `moji-goi/word-formation/index.md` | remove-after-cutover | `moji-goi/index.md` | 不保留第二级数据入口。 |
| `word-formation/01-affix-patterns.md` | replace | `moji-goi/02-affixes-morphemes.md` | 重新核验接辞意义和例词。 |
| `word-formation/02-kanji-morpheme-families.md` | replace | `moji-goi/02-affixes-morphemes.md` | 只保留稳定语义贡献。 |
| `word-formation/03-compound-verbs-wago.md` | replace | `moji-goi/03-compound-verbs.md` | 不按共享字形制造假关系。 |
| `word-formation/04-fixed-expressions.md` | replace | `moji-goi/06-fixed-expressions.md` | 按实际场景和语气重组。 |
| `word-formation/05-mimetics-reduplication.md` | replace | `moji-goi/07-mimetics.md` | 重写词义、感官维度和例句。 |
| `word-formation/06-loanwords.md` | replace | `moji-goi/08-loanwords.md` | 按日语实际义重写。 |
| `word-formation/07-whole-word-routes.md` | remove-after-cutover | none | 全量路由表不属于 Knowledge。 |
| `word-formation/08-route-index.md` | remove-after-cutover | none | 1809 行元数据索引不属于 Knowledge。 |

## Count Check

| Disposition | Count |
|---|---:|
| retain-and-rewrite | 4 |
| replace | 22 |
| remove-after-cutover | 28 |
| total | 54 |
