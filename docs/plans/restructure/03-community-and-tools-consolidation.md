# 03 Community And Tools Consolidation

## Objective

把社区来源数据和跨域生成工具收敛到 `shared/`，避免把 grammar/vocab 混合来源硬塞进 `shared/vocab/`。

目标结构：

```text
shared/community/
  data/
  scripts/
  tests/

shared/tools/
  scripts/
  tests/
```

目标移动：

| 当前路径 | 目标路径 |
|---|---|
| `data/community/**` | `shared/community/data/**` |
| `scripts/fetch_community_metadata.py` | `shared/community/scripts/fetch_community_metadata.py` |
| `tests/test_community_metadata.py` | `shared/community/tests/test_community_metadata.py` |
| `scripts/build_n2_learning_completion.py` | `shared/tools/scripts/build_n2_learning_completion.py` |
| `tests/test_n2_learning_completion.py` | `shared/tools/tests/test_n2_learning_completion.py` |

## Non-goals

- 不把社区 vocab source votes 并入正式词库 source votes。
- 不重新抓取社区数据。
- 不生成新的 N2 学习页。
- 不把 N2 completion 工具归入 `shared/vocab/`，因为它同时触碰 grammar、vocab 和 N2 学习页。

## Scope

- 调整社区抓取脚本的输入输出路径。
- 调整 N2 completion 脚本读取社区 grammar、正式 vocab 数据以及写入 `n2/**` 的路径。
- 调整对应测试路径。
- 调整文档中社区数据、completion 工具和验证命令引用。

## Acceptance

- 根目录不再有 `data/community/`。
- 根目录 `scripts/` 中不再有社区抓取脚本或 N2 completion 脚本。
- 根目录 `tests/` 中不再有社区数据测试或 N2 completion 测试。
- `python3 -m unittest discover shared/community/tests` 通过。
- `python3 -m unittest discover shared/tools/tests` 通过。
- 社区数据和正式词库边界在文档中仍清楚：社区来源是候选和元数据，正式词库在 `shared/vocab/data/**`。

## Validation

```bash
git status --short
python3 -m unittest discover shared/community/tests
python3 -m unittest discover shared/tools/tests
test ! -e data/community
test ! -e scripts/fetch_community_metadata.py
test ! -e scripts/build_n2_learning_completion.py
test ! -e tests/test_community_metadata.py
test ! -e tests/test_n2_learning_completion.py
rg -n "data/community|fetch_community_metadata.py|build_n2_learning_completion.py|test_community_metadata.py|test_n2_learning_completion.py" README.md AGENTS.md n2 n3 shared docs/plans -g '*.md'
```

`rg` 输出允许存在于 `docs/plans/history/**`、`docs/plans/restructure/**` 和 `evidence.md` 的历史记录中。

## Failure signals

- `shared/vocab/` 变成所有共享物的垃圾桶。
- 社区 grammar 数据被放进词汇系统，边界再次混乱。
- N2 completion 脚本仍写入旧 `knowledge/**` 路径。
- 测试通过但只验证文件存在，不验证关键路径迁移。

## Result

Status：Implementation Done。

已完成社区与跨域工具收敛：

- 社区元数据迁入 `shared/community/data/**`。
- 社区抓取脚本迁入 `shared/community/scripts/**`。
- 社区测试迁入 `shared/community/tests/**`。
- N2 learning completion 工具迁入 `shared/tools/scripts/**`。
- N2 learning completion 测试迁入 `shared/tools/tests/**`。
- `python3 -m unittest discover shared/community/tests`、`python3 -m unittest discover shared/tools/tests` 和 `python3 shared/tools/scripts/build_n2_learning_completion.py --check` 均已通过。
