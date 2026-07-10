# 12 词元读音与学习视图降噪

## Goal

让 N2 词元学习页只呈现词元、实际读音、语义方向和全部已审核对应词。JLPT 等级属于数据与审计信息，不再参与学习页的视觉分组。

## Data Contract

- `morphemes.csv` 新增 `readings` 和 `reading_rule_zh`。
- `readings` 只记录当前 reviewed 家族实际使用的人工审核读音，多读音以 `|` 分隔。
- KANJIDIC2 只提供候选音训读，不能自动成为学习页结论。
- 当前 88 个含 N2 目标词的正式词元组全部完成读音审核。

## Generated Contract

- `word-formation/01-03` 每组使用单一对应词表，合并 N2/N3/N4/N5 reviewed 关系。
- 删除目标词/锚点分区、等级列、家族统计目录和空锚点提示。
- 词元标题下紧邻显示读音、可选读音提示、方向和考试信号。
- `01-08` 子页标题不重复 `N2`；根索引继续保留 N2 上下文。
- 共享词元审计页同步读音和方向，但继续保留等级、来源和置信度。

## Result

Implementation Done。

本轮只改变词元读音数据和学习视图，不改变 1809 词主路径、399 条旧候选裁定、关系门禁或 3/7/30 日回忆协议。

验收命令：

```bash
python3 -m unittest discover shared/tools/tests
python3 shared/tools/scripts/build_n2_learning_completion.py --check
python3 -m unittest discover shared/vocab/tests
python3 shared/vocab/scripts/build_vocab.py --check
git diff --check -- . ':(exclude).obsidian/**'
```
