# 09 N2 词汇释义与归类正确性门禁

## Goal

把 N2 1809 个词从“页面已覆盖”推进到“正式数据层已审查”。本轮不接受只在 `n2/knowledge/moji-goi/n2-full/**` 里重新排版；正式 `shared/vocab/data/jlpt-n2-n3-n4-n5.csv`、`shared/vocab/generated/study/**` 和 N2 full 页面必须使用同一套目标分类。

## Problem

第 08 轮解决了全量入口，但没有解决正式词库的上游分类污染。基线里 N2 有 885 个词落在 `其他抽象`，另有多个 `其他*` 兜底组。结果是：全量 N2 页面看起来已经重排，但正式 study 路径仍会把 `うどん`、`やかん`、`薬局` 这类具体词塞进抽象阅读词。

## Changes

- 新增 `shared/vocab/data/n2-quality-review.csv`，1809 个 N2 词全部入表。
- `shared/vocab/scripts/vocab/core.py` 读取审查表，用 `target_study_domain` / `target_semantic_group` 覆盖正式数据分类。
- `target_meaning_zh` 覆盖正式中文释义；`meaning_status` 和 `classification_status` 都为 `reviewed` 时才写入 `n2_vocab_quality:reviewed`。
- 新增 `科学技术` 小类，承接 `電流`、`確率`、`顕微鏡` 等科学、数学、技术词。
- `shared/vocab/generated/study/**` 和 `n2/knowledge/moji-goi/n2-full/**` 重新生成，统一使用正式数据层分类。

## Acceptance

- `shared/vocab/data/n2-quality-review.csv` 正好 1809 行。
- N2 正式数据中没有 `其他抽象`，也没有任何 `其他*` 小类。
- 样本词目标分类固定：
  - `うどん` -> `饮食餐厅`
  - `やかん` -> `容器包装`
  - `スリッパ` -> `衣物穿戴`
  - `伯父さん` -> `家族称谓`
  - `薬局` -> `医疗健康`
  - `用語` -> `语言文本`
  - `電流` -> `科学技术`
- `shared/vocab/generated/study/index.md` 不再出现 `其他抽象: 885`。

## Verification

```bash
python3 shared/vocab/scripts/build_vocab.py --check
python3 shared/tools/scripts/build_n2_learning_completion.py --check
python3 -m unittest shared/vocab/tests/test_build_vocab.py shared/vocab/tests/test_vocab_query.py shared/tools/tests/test_n2_learning_completion.py
git diff --check
```

## Result

Status：Implementation Done。

本轮完成了数据层门禁、正式词库覆盖、生成页同步和回归测试。`reviewed` 仍不是 JLPT 官方保证；它在本仓库内表示该词已通过结构化释义和分类审查，并有测试阻止 fallback 分类回流。
