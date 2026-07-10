# 11 N2 全量构词与科学记忆路径

## Goal

为正式词库中的 1809 个 N2 词各分配一条主学习路径。全覆盖指每词都有可执行的学习动作，不表示每词都能可靠拆成词元。

## Data Contracts

- `formation-families.csv` 保存接辞、和语、固定表达和拟声拟态家族的核心模式、考试信号和学习动作。
- `word-formation-overrides.csv` 保存逐词主路径覆盖；固定表达、拟声拟态、和语家族及无汉字平假名词必须人工审核。
- `word-morpheme-overrides.csv` 只裁定词元关系。主学习路径和关系状态相互独立。
- `n2/progress/vocab-recall.csv` 记录 3、7、30 日主动回忆结果。

## Route Contract

主路径固定为：`affix_pattern`、`verified_morpheme`、`wago_family`、`fixed_expression`、`mimetic`、`loanword`、`kanji_compound`、`wago_whole`、`symbol`。

优先级固定为：人工覆盖、符号、波浪线格式、片假名外来语、已审核词元、纯汉字复合整词、和语整词。每词恰好一条主路径；词元、语义主题和搭配可作为辅助路径。

## Relation Gate

- 自动字符命中统一降为 `review` 候选。
- 正式词元关系必须逐词标为 `reviewed`，且关系置信度为高或中，并有中文核心义。
- 旧基线 399 条 N2 自动关系全部在覆盖表中明确 `reviewed` 或 `excluded`。
- `上品→action:上`、`下品→action:下`、`～振り→action:振`、`御中→suffix:中` 已排除。
- `見上げる→action:上`、`売り切れる→action:切`、`不満→prefix:不` 已保留。
- 正式词元关系全部要求逐词审核；学习页的等级分区和锚点上限已由 milestone 12 取消。

## Generated Directory

`build_n2_learning_completion.py` 生成并检查：

- `word-formation/index.md`
- `01-affix-patterns.md`
- `02-kanji-morpheme-families.md`
- `03-compound-verbs-wago.md`
- `04-fixed-expressions.md`
- `05-mimetics-reduplication.md`
- `06-loanwords.md`
- `07-whole-word-routes.md`
- `08-route-index.md`

旧 `word-families/**` 不保留兼容副本。`08-route-index.md` 必须让 1809 个词各出现一次，不允许 `unclassified` 或“不适用”。

## Learning Validation

- 初学时短暂集中观察同族词，测试时交错不同家族。
- 所有路径都进入主动回忆和 3、7、30 日复测。
- 某路径至少有 20 次 30 日测试后才报告描述性回忆率。
- 30 日正确率低于 70%，或同一词连续两次失败，回退整词、读音和搭配路线。
- 词元路线额外记录 `family_inference`；方向正确率低于 70% 时重写家族定义或撤销关系。

## Result

Implementation Done。

当前实现覆盖 1809 个 N2 词，已完成 172 个无汉字平假名词的人工主路径审核、121 个片假名外来语规则路由和 399 条旧 N2 自动词元关系裁定。学习效果仍待真实 3/7/30 日记录验证。

验收命令：

```bash
python3 -m unittest discover shared/tools/tests
python3 shared/tools/scripts/build_n2_learning_completion.py --check
python3 -m unittest discover shared/vocab/tests
python3 shared/vocab/scripts/build_vocab.py --check
git diff --check -- . ':(exclude).obsidian/**'
```
