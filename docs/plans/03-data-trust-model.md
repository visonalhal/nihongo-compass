# 第 03 轮：数据可信模型

## 目标

把词义、来源、校对状态、记忆梗拆开。当前系统的问题是字段职责混乱，不是单纯数据少。

## 实现策略

1. 在 `data/vocab/README.md` 定义新数据模型。
2. 字段分层：
   - 来源层：`candidate_levels`、`source_refs`
   - 词典事实层：`dict_gloss`、`pos`、`inflection_type`
   - 中文学习层：`meaning_zh`、`exam_signal`
   - 记忆层：`mnemonic_zh`、`confusion_note`
   - 质量层：`review_status`、`issue_tags`
3. 重新定义 `review_status`：
   - `raw`：只来自原始源。
   - `machine`：机器翻译或规则生成。
   - `suspect`：审计认为可疑。
   - `reviewed`：人工确认。
4. 重新定义 `zh-overrides.csv`：
   - 不再是全量主表。
   - 只保留人工覆盖或例外修正。
5. 新增或规划：
   - `data/vocab/manual-meanings.csv`
   - `data/vocab/mnemonics.csv`
   - `data/vocab/review-status.csv`

## 验证策略

运行：

```bash
python3 scripts/build_vocab.py --check
python3 -m unittest tests/test_build_vocab.py
```

人工检查：

- 任取 5 个词，确认能说清来源、释义、校对状态和记忆字段。
- 确认 `mnemonic_zh` 没有进入 `meaning_zh`。

## 通过标准

- 字段职责写入文档。
- `review_status` 不再是全量假状态。
- `zh-overrides.csv` 的职责被收窄。
- 搞笑记忆和中文释义分离。

## 执行记录

执行日期：2026-05-24

新增文件：

- `data/vocab/manual-meanings.csv`
- `data/vocab/review-status.csv`
- `data/vocab/mnemonics.csv`

已实现：

- `data/vocab/README.md` 由生成脚本写入新数据模型说明。
- 合并 CSV 新增来源层字段：`candidate_levels`、`source_refs`。
- 合并 CSV 新增词典事实层字段：`dict_gloss`、`pos`。
- 合并 CSV 新增中文学习层字段：`exam_signal`。
- 合并 CSV 新增记忆层字段：`mnemonic_zh`、`confusion_note`。
- 合并 CSV 新增质量层字段：`review_status`、`issue_tags`。
- `needs_review` 改为由 `review_status` 派生：`reviewed -> no`，其他状态为 `yes`。
- `scripts/vocab_query.py` 已展示新字段，查询单词时能看到来源、释义、记忆和质量状态。
- `manual-meanings.csv` 优先级高于旧 `zh-overrides.csv`。
- `mnemonic_zh` 没有进入 `meaning_zh`。

人工抽查 5 个词：

- `居る/いる`
- `散る/ちる`
- `映る/うつる`
- `沿う/そう`
- `検査/けんさ`

抽查结果：

- 5 个词都能查到 `source_refs`、`dict_gloss`、`meaning_zh`、`exam_signal`、`mnemonic_zh`、`confusion_note`、`review_status`、`issue_tags`。
- 5 个词均为 `review_status=reviewed`、`needs_review=no`。
- 记忆梗只出现在 `mnemonic_zh`，没有污染 `meaning_zh`。

验证结果：

```text
python3 scripts/build_vocab.py --check
  passed

python3 -m unittest tests/test_vocab_query.py
  Ran 4 tests in 0.020s
  OK

python3 -m unittest tests/test_build_vocab.py
  Ran 82 tests in 110.065s
  OK
```

## Checklist

- [x] 已更新 `data/vocab/README.md` 字段说明。
- [x] 已定义 `review_status` 枚举。
- [x] 已定义 `issue_tags` 用法。
- [x] 已定义 `mnemonic_zh` 和 `meaning_zh` 边界。
- [x] 已明确 `zh-overrides.csv` 新职责。
- [x] 已规划人工释义和记忆数据文件。
- [x] 已运行本轮验证命令。
