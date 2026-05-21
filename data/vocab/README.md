# JLPT N3/N4/N5 本地词库

数据源：open-anki-jlpt-decks，MIT License。
固定来源 commit：`1ad66734417aca9dbcca6b2d5ee440cb13ab3ba0`。

JLPT 官方不公布新版考试的词汇清单，本目录只作为备考词库，不是官方范围。

## 文件

- `raw/open-anki-jlpt-decks/n3.csv`、`n4.csv`、`n5.csv`：原始 CSV。
- `zh-overrides.csv`：表达式级中文释义覆盖表，键为 `expression + reading`。
- `jlpt-n3-n4-n5.csv`：合并、去重、分类后的本地词库。
- `../../vocab/index.md`：Markdown 词表总入口。
- `../../vocab/study/`：融合 N3/N4/N5 后按主题拆分的主背诵页。
- `../../vocab/all.md`：合并后的全量 Markdown 总表。
- `../../vocab/by-pos/`：按词性和活用类型分组的查表页。
- `../../vocab/review/`：专项复盘页。
- Markdown 学习页只展示中文释义；英文源释义只留在 CSV 内部用于校对。
- `python3 scripts/build_vocab.py --check` 会运行全局质量审计：释义污染、误分类、词族排序和 study 小节结构都会失败。

## 统计

- 合并去重后：3524 词。
- N5: 718 词。
- N4: 666 词。
- N3: 2140 词。

## 主题分布

| 主题 | 数量 |
|---|---|
| 生活/身体/家庭/住所 | 122 |
| 人际/沟通/情绪/态度 | 141 |
| 学校/考试/公司/职场/服务 | 162 |
| 时间/数字/交通/购物/餐饮 | 318 |
| 动作动词 | 657 |
| 性质/状态/形容词/副词 | 177 |
| 阅读抽象词/因果/变化/评价/比较 | 1721 |
| 自然/动物/天气/物品 | 104 |
| 方位/数量/助数词 | 122 |

## 字段说明

| 字段 | 含义 |
|---|---|
| `level` | 去重后的最低等级，N5 优先于 N4，N4 优先于 N3。 |
| `seen_in_levels` | 原始来源里出现过的等级。 |
| `meaning_en` | 原始英文释义。 |
| `meaning_zh` | 中文释义；表达式级覆盖表优先，可疑项显示为 `待补中文`。 |
| `pos_guess` | 规则推断的词性。 |
| `inflection_type` | 动词、形容词、副词等的细分类型。 |
| `study_domain` | 主背诵路径使用的统一主题。 |
| `semantic_group` | study 页面内使用的二级语义小类。 |
| `scene` | 保留的旧场景参考字段，不再作为 Markdown 主结构。 |
| `needs_review` | 中文释义和分类是否需要校对；当前默认 `yes`。 |
