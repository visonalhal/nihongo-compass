# 词汇系统总览

[返回首页](../README.md) · [文字・語彙 8 课精讲](../moji-goi/index.md)

> [!abstract] 两套词表，各司其职
> 1. **[N2 专项核心词表](n2/index.md)**：日常主背！按提分优先级排 5 册，零机翻、全假名搭配。
> 2. **[N5–N3 完整基础词表](foundation/index.md)**：查漏补缺！清晰按级别分册，不再混排。

## 目录结构

| 入口 | 词数 | 用途 |
|---|---:|---|
| [N2 专项核心词表](n2/index.md) | 275 | N2 主背词表（5 册：阅读抽象 → 核心动词 → 副词形容词 → 职场社会 → 生活自然） |
| [N5–N3 完整基础词表](foundation/index.md) | 3523 | 完整 N2 之前词表（N5: 718 / N4: 666 / N3: 2139） |

## 维护方式

- 源数据位于 `vocab/data/n2-core.csv` 与 `vocab/data/foundation-n5-n3.csv`。
- 修改源数据后运行 `python3 scripts/build_vocab.py` 重新生成页面，运行 `python3 scripts/build_vocab.py --check` 校验同步。
