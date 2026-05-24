# 第 01 轮：查询 CLI

## 目标

建立一个稳定的词汇查询入口。以后发现错误时，先查源数据和生成路径，不再靠手动翻 Markdown。

## 实现策略

1. 新增 `scripts/vocab_query.py`。
2. 第一版只读现有 CSV，不引入外部依赖。
3. 支持这些命令：
   ```bash
   python3 scripts/vocab_query.py word 散る
   python3 scripts/vocab_query.py reading ちる
   python3 scripts/vocab_query.py domain 动作动词
   python3 scripts/vocab_query.py group 动作动词 移动到达
   python3 scripts/vocab_query.py pos 动词
   ```
4. 查询结果至少输出：
   - `expression`
   - `reading`
   - `level`
   - `meaning_zh`
   - `meaning_en`
   - `pos_guess`
   - `inflection_type`
   - `study_domain`
   - `semantic_group`
   - `source`
   - 对应生成页路径候选
5. 不做复杂交互，不做 Web UI。

## 验证策略

运行：

```bash
python3 scripts/vocab_query.py word 散る
python3 scripts/vocab_query.py word 居る
python3 scripts/vocab_query.py domain 动作动词
python3 scripts/vocab_query.py group 阅读抽象词/因果/变化/评价/比较 连接转折
python3 -m unittest tests/test_build_vocab.py
python3 scripts/build_vocab.py --check
```

## 通过标准

- 能用一个命令查到单词源数据。
- 能按 domain/group/pos 批量查。
- 查询结果能帮助定位源数据和生成页。
- 不改变现有生成结果。

## 执行记录

执行日期：2026-05-24

新增文件：

- `scripts/vocab_query.py`
- `tests/test_vocab_query.py`

已实现查询模式：

- `word`
- `reading`
- `domain`
- `group`
- `pos`

查询输出包含：

- 合并 CSV 路径和行号。
- 原始 CSV 路径和行号。
- `expression`、`reading`、`level`、`meaning_zh`、`meaning_en`。
- `pos_guess`、`inflection_type`、`study_domain`、`semantic_group`。
- `source`、`needs_review`。
- 生成 Markdown 表格行候选位置。

验证结果：

```text
python3 scripts/vocab_query.py word 散る
  matches: 1
  csv: data/vocab/jlpt-n3-n4-n5.csv:1760
  raw: data/vocab/raw/open-anki-jlpt-decks/n3.csv:1494
  generated includes vocab/study/05-actions-verbs-part-1.md

python3 scripts/vocab_query.py word 居る
  matches: 1
  csv: data/vocab/jlpt-n3-n4-n5.csv:81
  raw: data/vocab/raw/open-anki-jlpt-decks/n5.csv:72

python3 scripts/vocab_query.py domain --limit 3 动作动词
  matches: 720

python3 scripts/vocab_query.py group --limit 3 阅读抽象词/因果/变化/评价/比较 连接转折
  matches: 44

python3 scripts/vocab_query.py pos --limit 3 动词
  matches: 673

python3 -m unittest tests/test_vocab_query.py
  Ran 3 tests in 0.016s
  OK

python3 -m unittest tests/test_build_vocab.py
  Ran 78 tests in 96.433s
  OK

python3 scripts/build_vocab.py --check
  passed
```

## Checklist

- [x] 已新增 `scripts/vocab_query.py`。
- [x] 已支持按词查询。
- [x] 已支持按读音查询。
- [x] 已支持按一级主题查询。
- [x] 已支持按二级小类查询。
- [x] 已支持按词性查询。
- [x] 查询输出包含源数据字段。
- [x] 查询输出包含生成页路径候选。
- [x] 已运行本轮验证命令。
