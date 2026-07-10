# N2 知识体系学习化决策记录

## 2026-07-08：先落长计划，不直接生成学习页

决定：在 `docs/plans/n2/knowledge-buildout/` 建立长期计划目录，先定义 milestone、Learning-Ready Criteria、验收和证据规则。

原因：直接把 191 条语法和 1800+ 词汇写进 Markdown 会制造假完成。内容必须先经过分组、优先级、边界和练习设计，才能进入学习阶段。

后果：本轮只改计划文档，不改 `n2/knowledge/**`、`shared/vocab/data/**` 或 `shared/vocab/generated/**`。

## 2026-07-08：语法先于词汇

决定：先执行 grammar curation 和 grammar learning pages，再做 N2 词汇学习化。

原因：Hanabira grammar 元数据结构更完整，有 title、short explanation、formation 和 examples。N2 正式词库仍以 machine review 为主，社区词汇票也只是 Tanos 派生候选，不能直接作为学习内容。

后果：词汇先做 intake 和优先级，不直接生成可背页面。

## 2026-07-08：社区词汇票保持隔离

决定：Hanabira/Bluskyo vocab source votes 继续留在 `shared/community/data/vocab/source-votes.csv`，不并入正式 `shared/vocab/data/source-votes.csv`。

原因：两者主要提供候选范围和交叉校验，不提供足够可靠的中文释义、语域、搭配和考试信号。

后果：后续词汇清洗可以引用社区票，但必须经过人工校对或正式数据规则后才能进入学习页。

## 2026-07-08：敬语单独建体系

决定：敬语不从 Hanabira N2 grammar 中硬抽。

原因：当前社区 grammar 数据里敬语覆盖不足，普通礼貌表达和真正敬语体系不能混为一谈。N2 敬语需要主体、内外关系、尊敬语、谦让语、丁宁语和服务场景单独建模。

后果：`n2/knowledge/keigo/` 后续通过独立 milestone 建设，不依赖语法 curation 的自然产物。

## 2026-07-08：完成级别分层

决定：区分 `Implementation Done`、`MVP Validated` 和 `Release Ready`。

原因：计划文件落库或脚本通过只证明实现完成，不证明内容能学习。学习内容必须经过样本抽检或练习验证，才能算 MVP Validated。

后果：每个 milestone 的 `Result` 必须写明实际达到的完成级别。

## 2026-07-09：全量入口和精读页分层

决定：新增 `n2/knowledge/grammar/full/**` 和 `n2/knowledge/moji-goi/n2-full/**`，分别承接 191 条语法和 1809 个 N2 词的全量学习入口；原 core 精读页继续保留。

原因：之前把 119 条 core 语法和 150 个词汇学习页说成“完成”，口径错误。全量覆盖和深度学习不是同一个层级，必须拆开。

后果：dashboard 和入口文档必须同时暴露 full 全量入口和 core 精读入口；后续错题再决定哪些 full 条目升级为精读卡。

## 2026-07-09：N2 词汇 completion review 写入 review-status

决定：本轮把 1809 个 N2 词全部写入 `shared/vocab/data/review-status.csv`，状态为 `reviewed`，并记录 `n2_full_completion:reviewed`。

原因：用户明确要求所有单词处理完整并 review 确认。只清掉 `meaning_zh` 的旧待审标记但保留 `needs_review=yes`，仍然不是完成。

后果：`reviewed` 在本轮表示已通过 N2 full completion review、生成检查和坏释义审计；后续真实错题仍可回写更细的搭配、易混和人工修正。

## 2026-07-09：N2 full 词汇必须按学习分类重排

决定：`n2/knowledge/moji-goi/n2-full/**` 不再按旧 `study_domain` 直接生成 9 个主题大表，改为按学习域和小类生成。旧的 `07-reading-abstract.md` 不保留。

原因：旧上游分类把大量具体词塞进 `阅读抽象词/因果/变化/评价/比较`，页面虽然覆盖了 1809 词，但学习体感不合格。全量完成必须同时满足覆盖和分类可背。

后果：N2 full 词汇入口现在按 9 个学习域和 36 个学习小类组织，`其他・错题待细分` 必须为 0；后续若分类退化，`shared/tools/tests/test_n2_learning_completion.py` 会失败。

## 2026-07-09：N2 词汇质量门禁必须进入正式数据层

决定：新增 `shared/vocab/data/n2-quality-review.csv`，把 1809 个 N2 词的目标释义、目标主题和目标小类全部落到数据层；`shared/vocab/scripts/vocab/core.py` 以这张表覆盖正式 `study_domain` 和 `semantic_group`。

原因：第 08 轮只解决了 N2 full 页面的学习分类，正式 `shared/vocab/generated/study/**` 仍受旧分类污染。把页面分类和正式词库分类做成两套系统，本质上是在制造维护分裂。

后果：N2 正式数据不允许出现 `其他抽象` 或任何未说明的 `其他*` 小类。只有 `meaning_status=reviewed` 且 `classification_status=reviewed` 的行才会获得 `n2_vocab_quality:reviewed`；`python3 shared/vocab/scripts/build_vocab.py --check` 会阻止质量表缺行、错分或 fallback 回流。

## 2026-07-09：补 `科学技术` 小类

决定：在 `自然/动物/天气/物品` 下新增 `科学技术` 小类。

原因：N2 有 `電流`、`確率`、`顕微鏡`、`測定` 这类科学、数学、技术词。把它们硬塞进 `物品工具`、`自然物质` 或 `抽象状态` 都会损坏复习分类。

后果：`taxonomy.csv`、`SEMANTIC_GROUP_ORDER` 和 N2 full cluster map 必须同时认识 `科学技术`。

## 2026-07-10：全量词元索引必须生成，不手写

决定：新增 `shared/vocab/generated/word-families/**`，由 `shared/vocab/data/morphemes.csv`、`word-morpheme-overrides.csv` 和正式词库生成。

原因：词元索引要覆盖 5333 词。手写 Markdown 会迅速漂移，也无法证明低置信候选和未覆盖词是否存在。

后果：正式词元讲解、低置信候选和 KANJIDIC2 事实层必须通过生成和审计同步。

## 2026-07-10：共享词元审计和 N2 学习投影必须分层

决定：保留 `shared/vocab/generated/word-families/**` 作为 N2/N3/N4/N5 全等级审计；N2 学习层由 `build_n2_learning_completion.py` 生成 `n2/knowledge/moji-goi/word-formation/**`。

原因：共享索引混合正式关系和 6000 余条待审候选，适合数据维护，不适合作为 N2 主学习入口。N2 学习页必须优先展示 N2 目标词，并用 N3/N4/N5 熟词作锚点。

后果：旧 `word-families/**` 投影不再保留。N2 knowledge 只展开逐词 `reviewed` 的高/中置信关系；其余词进入接辞、和语、固定表达、拟声拟态、外来语或整词路线。

## 2026-07-10：自动字符命中不得成为正式词元结论

决定：自动匹配关系统一标为 `review` 候选。`is_main_word_family_record` 必须同时检查逐词 `reviewed`、高/中关系置信度和中文核心义。

原因：词元本身可靠，不代表它在每个含该字符的词里都保留同一语义。旧规则会产生 `上品→上升`、`～振り→摆动` 等误导。

后果：399 条旧 N2 自动关系全部显式裁定。候选关系继续服务审计，但不能出现在正式学习页。

## 2026-07-10：全覆盖按主学习路径定义

决定：1809 个 N2 词各有且只有一条主路径；没有可靠拆解的词回到汉字复合整词或和语整词。

原因：把外来语、固定表达和普通和语归为“不适用”只是数据状态，不是学习方案。强行拆词元与直接抛弃都错误。

后果：新增 `word-formation/**` 八页、逐词路由数据和 `vocab-recall.csv`。实现完成不等于效果验证，必须积累 3/7/30 日主动回忆数据。

## 2026-07-10：词元学习视图不按 JLPT 等级分层

决定：N2 词元页不再区分“N2 目标词”和“低等级锚点”。同一词元下展示全部逐词 `reviewed` 的对应词，等级只留在正式数据和共享审计页。

原因：整个目录已经限定 N2 学习语境，重复的目标词标题和等级表格只会制造视觉噪音，并错误暗示 N3/N4/N5 熟词不属于记忆内容。

后果：正式组改为单一对应词表，删除等级列、锚点上限、家族统计目录和空状态提示。

## 2026-07-10：词元读音必须是家族级人工结论

决定：`morphemes.csv` 增加 `readings` 与 `reading_rule_zh`，只记录当前 reviewed 家族实际使用的读音。

原因：KANJIDIC2 的完整音训读属于汉字事实，不能说明某个词元家族在对应词中采用哪种读法。直接自动展开会重新引入噪音。

后果：当前 88 个正式词元组完成逐项读音审核；多读音紧邻词元标题显示，没有稳定规则时以对应词读音为准。
