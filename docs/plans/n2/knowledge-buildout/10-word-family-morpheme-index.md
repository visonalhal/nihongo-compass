# 10 全量词元索引

## Goal

为 N2/N3/N4/N5 全量词库建立可复现的词元学习索引。它解决的是横向记忆问题：同一个接头、接尾、汉字语素或动作核心如何在不同词里反复出现。

## Scope

- 正式数据层新增 `shared/vocab/data/morphemes.csv` 和 `shared/vocab/data/word-morpheme-overrides.csv`。
- 外部事实层新增 `shared/vocab/data/external/edrdg/kanjidic2-used-kanji.csv`，只保留本地词库实际用到的 KANJIDIC2 汉字子集。
- 生成页新增 `shared/vocab/generated/word-families/**`。
- N2 知识入口只链接生成页，不手写全量词元表。

## Rules

- 词义仍以 `meaning_zh` 和人工覆盖为准，不能用词元硬拼词义。
- KANJIDIC2 只提供汉字事实；中文核心义必须写进 `morphemes.csv`。
- 低置信和缺中文核心义的候选只进 `05-low-confidence-review.md`，不进入正式讲解页。
- 现有 `shared/vocab/generated/review/high-frequency-compound-roots.md` 是人工复盘页，继续保留，不并入生成清理。
- KanjiVG 不进入 v1；部件/字形记忆后续单独做。

## Result

Implementation Done。

产物：

- `shared/vocab/generated/word-families/index.md`
- `shared/vocab/generated/word-families/01-prefix-suffix.md`
- `shared/vocab/generated/word-families/02-core-kanji-morphemes.md`
- `shared/vocab/generated/word-families/03-action-change-roots.md`
- `shared/vocab/generated/word-families/04-expanded-kanji-morphemes.md`
- `shared/vocab/generated/word-families/05-low-confidence-review.md`

验收：

```bash
python3 -m unittest discover shared/vocab/tests
python3 shared/vocab/scripts/build_vocab.py --check
python3 -m unittest discover shared/tools/tests
python3 shared/tools/scripts/build_n2_learning_completion.py --check
```
