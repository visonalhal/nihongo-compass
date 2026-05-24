# 第 04 轮：多源证据

## 目标

不要迷信单一网上词表。JLPT 不公布完整词汇表，所以本项目必须使用多源候选和词典事实。

## 实现策略

1. 定义来源等级：
   - A：JLPT 官方样题、官方练习册。
   - B：JMdict、KANJIDIC2、NINJAL BCCWJ。
   - C：Tanos、JLPT Sensei、Bunpro、JLPT Mastery。
   - D：机器翻译、旧 overrides。
2. 新增 `data/vocab/source-votes.csv`。
3. 字段建议：
   ```csv
   expression,reading,source,source_level,source_kind,confidence,note
   ```
4. 当前 open-anki/Tanos 数据保留为候选源，不当作最终事实源。
5. 设计 JMdict 接入策略：
   - 第一阶段可先手动导入小样本。
   - 后续再做自动同步。
6. 设计频率源接入策略：
   - BCCWJ 只用于优先级，不用于判断 JLPT 等级。

## 验证策略

运行：

```bash
python3 scripts/vocab_query.py word 散る
python3 scripts/vocab_query.py word 検査
python3 scripts/build_vocab.py --check
```

人工检查：

- 单词能显示候选来源。
- 单词能显示词典事实来源或待补状态。
- 频率信息不会被误写成 JLPT 等级。

## 通过标准

- 每个来源的信任等级清楚。
- 候选 JLPT 等级和词典事实分离。
- 多源冲突能被标记。

## 执行记录

执行日期：2026-05-24

新增文件：

- `data/vocab/source-votes.csv`

已实现：

- 在 `data/vocab/README.md` 写入来源等级 A/B/C/D。
- `source-votes.csv` 记录 `expression`、`reading`、`source`、`source_level`、`source_kind`、`confidence`、`note`。
- `scripts/vocab_query.py word <词>` 会显示 `source_votes`。
- `scripts/build_vocab.py --check` 会校验：
  - `source_level` 必须是 `A/B/C/D`。
  - `source_kind` 必须是已定义类型。
  - `confidence` 必须在 `0..1`。
  - 全量检查时 source vote 必须能匹配主词库词条。
- 当前 `open-anki-jlpt-decks` 标为 C 级 `jlpt_candidate`，只当候选范围。
- 当前 `manual-meanings` 标为 B 级 `dict_fact`，表示人工确认的词典事实占位；后续自动接入 JMdict 后替换为真实 JMdict 来源。

来源边界确认：

- JLPT 官方 FAQ 明确不公开包含词汇、汉字、语法项目的完整出题基准。
- JMdict 用于词典事实。
- KANJIDIC2 用于汉字事实。
- NINJAL BCCWJ 用于频率和优先级，不用于判断 JLPT 等级。

参考来源：

- [JLPT FAQ](https://www.jlpt.jp/e/faq/)
- [JMdict](https://www.jmdict.org/jmdict/jmdictart.html)
- [KANJIDIC2](https://www.edrdg.org/kanjidic/kanjd2index_legacy.html)
- [NINJAL BCCWJ](https://clrd.ninjal.ac.jp/en/document.html)

验证结果：

```text
python3 scripts/vocab_query.py word 散る
  source_votes includes:
  - open-anki-jlpt-decks [C/jlpt_candidate]
  - manual-meanings [B/dict_fact]

python3 scripts/vocab_query.py word 検査
  source_votes includes:
  - open-anki-jlpt-decks [C/jlpt_candidate]
  - manual-meanings [B/dict_fact]

python3 scripts/build_vocab.py --check
  passed

python3 -m unittest tests/test_vocab_query.py
  Ran 4 tests in 0.018s
  OK

python3 -m unittest tests/test_build_vocab.py
  Ran 83 tests in 108.955s
  OK
```

## Checklist

- [x] 已定义来源等级。
- [x] 已新增或规划 `source-votes.csv`。
- [x] 已明确 open-anki/Tanos 只是候选源。
- [x] 已明确 JMdict 用于词典事实。
- [x] 已明确 KANJIDIC2 用于汉字事实。
- [x] 已明确 BCCWJ 用于频率优先级。
- [x] 已运行本轮验证命令。
