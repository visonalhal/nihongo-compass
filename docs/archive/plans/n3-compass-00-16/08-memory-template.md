# 第 08 轮：搞笑记忆模板

## 目标

把搞笑变成记忆工具，不是装饰。幽默必须绑定读音、词义、搭配或考场陷阱。

## 实现策略

1. 新增或启用字段：
   - `mnemonic_zh`
   - `exam_signal`
   - `confusion_note`
2. 词汇小组模板改为：
   ```md
   ### 小组名
   #### 核心区别
   #### 搞笑记忆
   #### 考场信号
   #### 易混提醒
   #### 词表
   #### 小测
   ```
3. 先试点两个问题最大主题：
   - 动作动词
   - 阅读抽象词
4. 写梗的规则：
   - 短。
   - 有画面。
   - 绑定考点。
   - 不牺牲准确性。
5. 禁止把梗写进 `meaning_zh`。

## 验证策略

运行：

```bash
python3 scripts/build_vocab.py --check
python3 -m unittest tests/test_vocab_render.py tests/test_vocab_audit.py
```

人工抽检：

- 抽 20 条 `mnemonic_zh`。
- 检查每条是否能回答：它帮我记住什么。
- 检查中文释义是否仍然干净。

## 通过标准

- 学习页出现稳定的搞笑记忆区。
- 梗不污染释义。
- 梗能辅助区分词义、读音、搭配或陷阱。
- 小测能覆盖本组核心误区。

## 执行结果

- `mnemonic_zh`、`exam_signal`、`confusion_note` 已启用；记忆梗仍保存在 `data/vocab/mnemonics.csv`，考点信号保存在 `data/vocab/review-status.csv`。
- 学习页小组模板已改为：`核心区别`、`搞笑记忆`、`考场信号`、`易混提醒`、`词表`、`小测`。
- 动作动词试点已覆盖 `使う`、`押す`、`包む`、`焼く`、`直す`、`まとめる`、`協力`、`制限`、`乾く`、`続く`、`壊れる`、`怒る` 等。
- 阅读抽象词试点已覆盖 `問題`、`意味`、`文章`、`文字`、`情報`、`提案`、`結論`、`理由`、`結果`、`比較`、`制度`、`条件` 等。
- 当前有 29 条 `mnemonic_zh`；其中动作动词 16 条，阅读抽象词 12 条，学校考试 1 条。
- 已检查记忆梗没有进入 `meaning_zh`。

## 验证结果

已运行：

```bash
python3 scripts/build_vocab.py --check
python3 -m unittest tests/test_vocab_render.py tests/test_vocab_audit.py
python3 scripts/vocab_query.py word 問題
python3 scripts/vocab_query.py word 使う
python3 scripts/vocab_query.py group 语言单位 --limit 3
python3 scripts/vocab_query.py group 规则责任 --limit 3
```

抽检结论：

- `問題` 的记忆梗显示在学习层，不进入中文释义。
- `使う` 的考场信号和易混提醒能从查询 CLI 查到。
- `vocab/study/05-actions-verbs-part-2.md` 已出现新模板和组内小测。

## Checklist

- [x] 已新增或启用 `mnemonic_zh`。
- [x] 已新增或启用 `exam_signal`。
- [x] 已新增或启用 `confusion_note`。
- [x] 已改造词汇小组模板。
- [x] 已完成动作动词试点。
- [x] 已完成阅读抽象词试点。
- [x] 已人工抽检至少 20 条记忆梗。
- [x] 已运行本轮验证命令。
