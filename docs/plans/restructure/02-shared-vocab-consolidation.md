# 02 Shared Vocab Consolidation

## Objective

把词汇系统收敛到 `shared/vocab/`，降低根目录噪音，同时保持词库生成、查询和测试可运行。

目标结构：

```text
shared/vocab/
  data/
  generated/
  scripts/
  tests/
```

目标移动：

| 当前路径 | 目标路径 |
|---|---|
| `data/vocab/**` | `shared/vocab/data/**` |
| `vocab/**` | `shared/vocab/generated/**` |
| `scripts/build_vocab.py` | `shared/vocab/scripts/build_vocab.py` |
| `scripts/vocab/**` | `shared/vocab/scripts/vocab/**` |
| `scripts/vocab_query.py` | `shared/vocab/scripts/vocab_query.py` |
| `tests/test_build_vocab.py` | `shared/vocab/tests/test_build_vocab.py` |
| `tests/test_vocab_*.py` | `shared/vocab/tests/test_vocab_*.py` |

## Non-goals

- 不迁移 `data/community/**`。
- 不迁移 N2 completion 脚本。
- 不保留根目录 `scripts/` 或 `tests/` wrapper。
- 不改变词汇 CSV schema、分类规则或生成内容质量。

## Scope

- 调整词汇脚本内的 `ROOT`、`DATA_DIR`、`VOCAB_DIR` 等路径常量。
- 调整词汇测试读取路径和断言中的生成路径。
- 调整 `shared/vocab/data/README.md` 中的相对路径说明。
- 调整活跃文档中所有词汇数据、生成产物和命令路径。

## Acceptance

- 根目录不再有 `data/vocab/`、`vocab/`、`scripts/build_vocab.py`、`scripts/vocab/`、`scripts/vocab_query.py`。
- 根目录不再保留词汇测试 wrapper。
- `python3 shared/vocab/scripts/build_vocab.py --check` 通过。
- `python3 -m unittest discover shared/vocab/tests` 通过。
- 生成产物只写入 `shared/vocab/generated/**`。
- 查询工具返回的新路径指向 `shared/vocab/generated/**`。

## Validation

```bash
git status --short
python3 shared/vocab/scripts/build_vocab.py --check
python3 -m unittest discover shared/vocab/tests
test ! -e data/vocab
test ! -e vocab
test ! -e scripts/build_vocab.py
test ! -e scripts/vocab
test ! -e scripts/vocab_query.py
rg -n "data/vocab|vocab/|scripts/build_vocab.py|scripts/vocab|scripts/vocab_query.py" README.md AGENTS.md n2 n3 shared docs/plans -g '*.md'
```

`rg` 输出允许存在于 `docs/plans/history/**`、`docs/plans/restructure/**` 和 `evidence.md` 的历史记录中。

## Failure signals

- 生成脚本为了兼容旧路径同时写入 `vocab/**` 和 `shared/vocab/generated/**`。
- 词汇测试必须从仓库根目录特定位置运行才通过。
- 根目录留下 wrapper，导致旧命令继续成为事实入口。
- 文档说生成产物不能手改，但路径仍指向旧 `vocab/**`。

## Result

Status：Implementation Done。

已完成词汇系统收敛：

- 词汇源数据迁入 `shared/vocab/data/**`。
- 词汇生成产物迁入 `shared/vocab/generated/**`。
- 词汇脚本迁入 `shared/vocab/scripts/**`。
- 词汇测试迁入 `shared/vocab/tests/**`。
- 根目录不保留旧 `scripts/`、`tests/` wrapper。
- `python3 shared/vocab/scripts/build_vocab.py --check` 和 `python3 -m unittest discover shared/vocab/tests` 均已通过。
