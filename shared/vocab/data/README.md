# JLPT N2/N3/N4/N5 本地词库

数据源：open-anki-jlpt-decks，MIT License。
固定来源 commit：`1ad66734417aca9dbcca6b2d5ee440cb13ab3ba0`。

JLPT 官方不公布新版考试的词汇清单，本目录只作为备考词库，不是官方范围。

## 文件

- `raw/open-anki-jlpt-decks/n2.csv`、`n3.csv`、`n4.csv`、`n5.csv`：原始 CSV。
- `manual-meanings.csv`：人工确认的中文释义覆盖表，只放人工校对或例外修正。
- `review-status.csv`：人工校对状态、错误标签和考试识别信号。
- `n2-quality-review.csv`：N2 全量词汇释义和分类审查表，覆盖正式 `study_domain` / `semantic_group`。
- `mnemonics.csv`：记忆梗和易混说明，不进入 `meaning_zh`。
- `known-issues.csv`：已知错误和防回归期望。
- `source-votes.csv`：候选来源、词典事实来源、频率来源的分层证据。
- `taxonomy.csv`：一级主题、二级小类、学习理由和考试信号。
- `morphemes.csv`：词元学习层字段；保存人工审核的家族读音、中文核心义和考试识别信号。
- `word-morpheme-overrides.csv`：逐词裁定词元关系；只有 `reviewed` 的高/中置信关系可进入正式学习页。
- `formation-families.csv`：N2 构词学习家族的模式、考试信号和固定学习动作。
- `word-formation-overrides.csv`：N2 逐词主路径覆盖；负责固定表达、拟声拟态、和语家族及例外。
- `external/edrdg/kanjidic2-used-kanji.csv`：本地词库实际用到的 KANJIDIC2 汉字事实子集。
- `verb-transitivity.csv`：动作动词的自他标记和当前词库内自他动词对。
- `zh-overrides.csv`：旧版全量释义快照，保留兼容；新人工修正优先写入 `manual-meanings.csv`。
- `jlpt-n2-n3-n4-n5.csv`：合并、去重、分类、可信状态展开后的本地词库。
- `../generated/index.md`：Markdown 词表总入口。
- `../generated/study/`：融合 N2/N3/N4/N5 后按主题拆分的主背诵页。
- `../generated/all.md`：合并后的全量 Markdown 总表。
- `../generated/reference/`：按词性和活用类型分组的查表页。
- `../generated/review/`：专项复盘页。
- `../generated/word-families/`：按词元生成的全量横向复习索引。
- Markdown 学习页只展示中文释义；英文源释义只留在 CSV 内部用于校对。
- `python3 shared/vocab/scripts/build_vocab.py --check` 会运行全局质量审计：释义污染、误分类、词族排序和 study 小节结构都会失败。

## 统计

- 合并去重后：5333 词。
- N5: 718 词。
- N4: 666 词。
- N3: 2140 词。
- N2: 1809 词。

## 主题分布

| 主题 | 数量 |
|---|---|
| 生活/身体/家庭/住所 | 281 |
| 人际/沟通/情绪/态度 | 448 |
| 学校/考试/公司/职场/服务 | 360 |
| 时间/数字/交通/购物/餐饮 | 597 |
| 动作动词 | 952 |
| 性质/状态/形容词/副词 | 450 |
| 阅读抽象词/因果/变化/评价/比较 | 1219 |
| 自然/动物/天气/物品 | 789 |
| 方位/数量/助数词 | 237 |

## 字段说明

| 字段 | 含义 |
|---|---|
| `level` | 去重后的最低等级，N5 优先于 N4，N4 优先于 N3，N3 优先于 N2。 |
| `seen_in_levels` | 原始来源里出现过的等级。 |
| `candidate_levels` | 来源层字段；保留所有候选等级，当前等同 `seen_in_levels`。 |
| `source` | 去重后采用的主来源。 |
| `source_refs` | 来源层字段；所有命中的原始来源引用。 |
| `meaning_en` | 兼容字段；原始英文释义。 |
| `dict_gloss` | 词典事实层字段；原始英文释义的模型内名称。 |
| `meaning_zh` | 中文学习层字段；只放可背的中文释义，不放记忆梗。人工覆盖优先级高于旧快照。 |
| `exam_signal` | 中文学习层字段；考试识别信号、常见搭配或题型提醒。 |
| `pos_guess` | 兼容字段；规则推断的词性。 |
| `pos` | 词典事实层字段；当前等同 `pos_guess`。 |
| `inflection_type` | 动词、形容词、副词等的细分类型。 |
| `transitivity` | 动作动词自他标记：`自動`、`他動`、`自他`。 |
| `transitivity_pair_id` | 当前词库内自他动词对的稳定分组 ID。 |
| `transitivity_pair_group` | 自他动词对在 study 页归入的小类。 |
| `study_domain` | 主背诵路径使用的统一主题。 |
| `semantic_group` | study 页面内使用的二级语义小类。 |
| `scene` | 保留的旧场景参考字段，不再作为 Markdown 主结构。 |
| `mnemonic_zh` | 记忆层字段；搞笑记忆梗，只服务记忆，不替代释义。 |
| `confusion_note` | 记忆层字段；易混、搭配、自他动词等提醒。 |
| `review_status` | 质量层字段；`raw`、`machine`、`suspect`、`reviewed`。 |
| `issue_tags` | 质量层字段；来自 `known-issues.csv` 或 `review-status.csv` 的错误标签。 |
| `needs_review` | 兼容字段；由 `review_status` 派生，`reviewed` 为 `no`，其他为 `yes`。 |
| `morpheme_id` | 词元层稳定 ID；前缀、后缀、汉字语素和动作核心分开命名。 |
| `readings` | 当前词元家族实际使用的人工审核读音；多读音用 `|` 分隔。 |
| `reading_rule_zh` | 多读音、连浊、促音或随词变化的中文提示。 |
| `core_meaning_zh` | 词元中文核心义；只写人工可讲解的学习义，不用机器翻译补。 |
| `formation_note` | 词和词元的构词说明；覆盖自动抽取时写入 `word-morpheme-overrides.csv`。 |
| `primary_route` | N2 词的唯一主学习路径；与词元关系状态分开。 |
| `family_id` | 可选学习家族；固定表达、拟声拟态、和语和接辞使用。 |

## 来源等级

| 等级 | 来源 | 用途边界 |
|---|---|---|
| A | [JLPT 官方 FAQ / 样题 / 官方问题集](https://www.jlpt.jp/e/faq/) | 只证明官方材料出现过，不代表完整词表。 |
| B | [JMdict](https://www.jmdict.org/jmdict/jmdictart.html)、[KANJIDIC2](https://www.edrdg.org/kanjidic/kanjd2index_legacy.html)、[NINJAL BCCWJ](https://clrd.ninjal.ac.jp/en/document.html) | 词典事实、汉字事实、频率优先级。BCCWJ 不判断 JLPT 等级。 |
| C | Tanos、JLPT Sensei、Bunpro、JLPT Mastery、open-anki 派生词表 | 候选范围，只能提示可能考，不是最终事实。 |
| D | 机器翻译、旧版全量 `zh-overrides.csv` | 只能当待校对材料。 |

## 可信状态

| 状态 | 含义 |
|---|---|
| `raw` | 只有原始来源或中文释义缺失，还不能直接背。 |
| `machine` | 规则或机器生成的中文释义，能用但未人工确认。 |
| `suspect` | 审计认为可疑，或仍有开放 issue。 |
| `reviewed` | 人工确认过，可作为学习材料。 |

## 字段边界

- `meaning_zh` 只回答“这个词是什么意思”。
- `mnemonic_zh` 只回答“怎么用荒唐但有效的方式记住它”。
- `confusion_note` 记录易混词、搭配、接续和自他动词边界。
- `morphemes.csv` 只回答“这个词元在学习上怎么帮助判断”，不替代词义。
- `readings` 描述当前已审核家族的实际读法，不等于 KANJIDIC2 的全部音训读。
- 自动字符命中一律是 `candidate`；只有 `word-morpheme-overrides.csv` 的逐词 `reviewed` 关系才能进入正式词元页。
- `word-formation-overrides.csv` 只决定主学习路径，不会把候选词元升级为正式关系。
- KANJIDIC2 子集只作为汉字事实来源；中文词元解释必须人工写入 `morphemes.csv`。
- KanjiVG 可用于后续部件/字形记忆；本轮不导入，避免把词元索引做成部首字典。
- 新人工释义写入 `manual-meanings.csv`，不要再把 `zh-overrides.csv` 当人工主表。
- N2 全量质量审查写入 `n2-quality-review.csv`；只有 `meaning_status=reviewed` 且 `classification_status=reviewed` 的 N2 行才会被标记为 `n2_vocab_quality:reviewed`。
