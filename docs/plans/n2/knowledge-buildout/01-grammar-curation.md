# 01 Grammar Curation：语法分组和取舍

## Objective

把 Hanabira N2 grammar 的 191 条元数据转成可执行的 curation 表，明确每条语法属于哪个功能组、进入哪个学习页、优先级如何、是否进入 core 学习内容。

## Non-Goals

- 不写正式学习页。
- 不翻译全部语法解释。
- 不生成练习题。
- 不修改 `n2/knowledge/grammar/**`。

## Scope

新增或更新：

- `shared/community/data/grammar/curation.csv`
- 本计划文档的 `Result`
- [evidence.md](evidence.md) 的 01 轮证据

curation 表字段固定为：

```text
grammar_id,pattern,function_group,sub_group,target_file,priority,exam_signal_zh,confusion_group,include_status
```

允许值：

- `priority`：`1`、`2`、`3`
- `include_status`：`core`、`reference`、`defer`、`skip`

## 分组规则

| function_group | 目标文件 |
|---|---|
| structure_forms | `n2/knowledge/grammar/01-structure-forms.md` |
| logic_connectors | `n2/knowledge/grammar/02-logic-connectors.md` |
| evaluation_limit | `n2/knowledge/grammar/03-evaluation-limit.md` |
| discourse_connectors | `n2/knowledge/grammar/04-discourse-connectors.md` |
| formal_written | `n2/knowledge/grammar/05-formal-written-register.md` |
| reference_index | `n2/knowledge/grammar/06-pattern-index.md` |

`core` 只给真正影响文法选择、语序和读解长句的项目。连接词、话题转换、总结表达可以进入 `reference`，除非它们在阅读判断中高频影响答案。

## Acceptance Criteria

- `curation.csv` 有 191 条数据行，和 `shared/community/data/grammar/normalized.csv` 一一对应。
- 每条都有非空 `grammar_id`、`pattern`、`function_group`、`target_file`、`priority`、`include_status`。
- 至少 60 条进入 `core`，但不超过 120 条，避免把全部都当核心。
- 每个 `function_group` 至少有 5 条。
- 每个 `core` 条目必须有中文 `exam_signal_zh`。
- 每个 `confusion_group` 非空时至少包含 2 条相关语法。

## Validation

```bash
python3 shared/community/scripts/fetch_community_metadata.py --check
python3 - <<'PY'
import csv
rows=list(csv.DictReader(open('shared/community/data/grammar/curation.csv', encoding='utf-8')))
assert len(rows) == 191
allowed_status={'core','reference','defer','skip'}
allowed_priority={'1','2','3'}
assert all(r['grammar_id'] and r['pattern'] and r['function_group'] for r in rows)
assert all(r['target_file'] and r['priority'] and r['include_status'] for r in rows)
assert set(r['include_status'] for r in rows) <= allowed_status
assert set(r['priority'] for r in rows) <= allowed_priority
core=[r for r in rows if r['include_status']=='core']
assert 60 <= len(core) <= 120
assert all(r['exam_signal_zh'] for r in core)
PY
git diff --check
```

## Failure Signals

- 191 条全部进入 `core`。
- 只有英文 meaning，没有中文考试信号。
- `target_file` 指向不存在或不计划创建的知识页。
- 分组只按字面关键词，不考虑考试判断功能。

## Result

Implementation Done。

已创建 `shared/community/data/grammar/curation.csv`，把 Hanabira N2 grammar 的 191 条 normalized 元数据全部映射到知识体系目标页、功能组、子类、优先级和 include status。

分布：

| 项 | 数量 |
|---|---:|
| 总条目 | 191 |
| core | 119 |
| reference | 63 |
| defer | 9 |

功能组分布：

| function_group | 数量 |
|---|---:|
| evaluation_limit | 56 |
| formal_written | 40 |
| logic_connectors | 34 |
| discourse_connectors | 28 |
| structure_forms | 24 |
| reference_index | 9 |

core 功能组分布：

| function_group | core 数量 |
|---|---:|
| evaluation_limit | 42 |
| logic_connectors | 28 |
| structure_forms | 21 |
| formal_written | 18 |
| discourse_connectors | 10 |

验证已通过：

```bash
python3 shared/community/scripts/fetch_community_metadata.py --check
# community metadata check passed

python3 - <<'PY'
import csv
rows=list(csv.DictReader(open('shared/community/data/grammar/curation.csv', encoding='utf-8')))
assert len(rows) == 191
allowed_status={'core','reference','defer','skip'}
allowed_priority={'1','2','3'}
assert all(r['grammar_id'] and r['pattern'] and r['function_group'] for r in rows)
assert all(r['target_file'] and r['priority'] and r['include_status'] for r in rows)
assert set(r['include_status'] for r in rows) <= allowed_status
assert set(r['priority'] for r in rows) <= allowed_priority
core=[r for r in rows if r['include_status']=='core']
assert 60 <= len(core) <= 120
assert all(r['exam_signal_zh'] for r in core)
PY
# OK
```

完成边界：本轮只完成语法 curation，不生成学习页、不翻译全部语法、不生成练习题、不修改 `n2/knowledge/grammar/**`。
