# 04 Vocab Intake：词汇接入和清洗优先级

## Objective

用社区 source votes、正式 N2 词库和现有 review 状态，确定 N2 词汇先清洗哪些，而不是直接把 1800+ 词全部写成学习页。

## Non-Goals

- 不生成新的 `shared/vocab/generated/**`。
- 不修改 `shared/vocab/data/source-votes.csv`。
- 不把 Hanabira/Bluskyo 当作官方范围。
- 不批量接受机器中文释义。

## Scope

新增或更新：

- `shared/community/data/vocab/intake-priority.csv`
- `n2/knowledge/moji-goi/04-n2-vocab-intake.md`
- [evidence.md](evidence.md) 的 04 轮证据

`intake-priority.csv` 字段固定为：

```text
expression,reading,level,study_domain,semantic_group,review_status,community_sources,priority,reason,next_action
```

## 优先级规则

| priority | 条件 |
|---|---|
| 1 | N2、阅读抽象词、动作动词、逻辑/评价/变化相关，且社区票命中。 |
| 2 | N2、学校职场服务、时间交通、性质副词，且社区票命中。 |
| 3 | N2 低频生活物品、自然物、数量词，或社区票未命中。 |

机器释义可疑、读音冲突、词性冲突的条目直接标 `next_action=manual_review`。

## Acceptance Criteria

- `intake-priority.csv` 覆盖正式 N2 词库全部条目。
- 每条都有 `priority` 和 `next_action`。
- priority 1 数量不超过 500，避免第一轮清洗爆炸。
- `n2/knowledge/moji-goi/04-n2-vocab-intake.md` 只做看板，不当背诵页。
- 看板必须解释社区票和正式词库的关系。

## Validation

```bash
python3 shared/community/scripts/fetch_community_metadata.py --check
python3 - <<'PY'
import csv
formal=[r for r in csv.DictReader(open('shared/vocab/data/jlpt-n2-n3-n4-n5.csv', encoding='utf-8')) if r['level']=='N2']
rows=list(csv.DictReader(open('shared/community/data/vocab/intake-priority.csv', encoding='utf-8')))
assert len(rows) == len(formal)
assert all(r['expression'] and r['reading'] and r['priority'] and r['next_action'] for r in rows)
assert sum(1 for r in rows if r['priority']=='1') <= 500
PY
rg -n "community_sources|manual_review|shared/community/data|shared/vocab/data" n2/knowledge/moji-goi/04-n2-vocab-intake.md
git diff --check
```

## Failure Signals

- 把社区票当成官方范围。
- 直接生成背诵页。
- priority 1 过大，无法人工清洗。
- 没有标出机器释义和读音冲突风险。

## Result

Implementation Done。

已新增 `shared/community/data/vocab/intake-priority.csv`，覆盖正式 N2 词库 1809 条，并新增 `n2/knowledge/moji-goi/04-n2-vocab-intake.md` 作为清洗看板。

结果：

| priority | 数量 |
|---|---:|
| 1 | 480 |
| 2 | 876 |
| 3 | 453 |

`priority=1` 只作为第一批人工清洗队列，不是背诵顺序。P1 被限制在阅读抽象词/动作动词两条主线内：阅读抽象 257 条，动作动词 223 条。

已发现 2 条读音冲突，标记为 `manual_review_reading_conflict`：`蒸す/ふす`、`琴/きん`。这些条目不能直接进入学习页。

剩余风险：本轮只建立清洗优先级，不确认词义、不改正式 `shared/vocab/data/**`，也不生成 `shared/vocab/generated/**`。05 轮必须先抽小批 P1 人工确认，再做学习页。
