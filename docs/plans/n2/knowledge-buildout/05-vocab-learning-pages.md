# 05 Vocab Learning Pages：词汇学习页

## Objective

把 priority 1 的 N2 词汇转成可学习内容。重点是阅读抽象词、动作动词、评价变化词、职场服务词，不是按五十音堆词。

## Non-Goals

- 不覆盖全部 N2 词。
- 不手改 `shared/vocab/generated/**`。
- 不把机器释义直接当中文定稿。
- 不写孤立词表。

## Scope

更新或新增：

- `n2/knowledge/moji-goi/04-n2-vocab-intake.md`
- `n2/knowledge/moji-goi/05-abstract-functions.md`
- `n2/knowledge/moji-goi/06-action-verbs.md`
- `n2/knowledge/moji-goi/07-register-collocations.md`

词汇学习条目最少包含：

```text
来源：
读音：
核心义：
文章功能：
常见搭配：
易混：
例句：
回流：
```

## Acceptance Criteria

- 第一轮至少完成 150 个 priority 1 词。
- 每个词都有人工确认的中文核心义。
- 每个词至少绑定一个文章功能、搭配或场景。
- 每页至少包含 5 组易混词。
- 数据问题必须回写 `shared/vocab/data/manual-meanings.csv`、`review-status.csv` 或 `known-issues.csv`，不在知识页里私自修。
- 如果改了 `shared/vocab/data/**`，必须重新生成并检查正式词表。

## Validation

```bash
rg -n "来源：|读音：|核心义：|文章功能：|常见搭配：|易混：|回流：" n2/knowledge/moji-goi
python3 -m unittest shared/vocab/tests/test_build_vocab.py
python3 shared/vocab/scripts/build_vocab.py --check
git diff --check
```

如果本轮只写知识页、未改 `shared/vocab/data/**`，可以跳过词汇生成检查，但必须在 [evidence.md](evidence.md) 记录跳过原因。

## Failure Signals

- 词条只有中文释义，没有搭配和文章功能。
- 学习页和 `shared/vocab/data/**` 释义冲突。
- 可疑释义没有回到数据层修正。
- 抽象词没有和读解逻辑绑定。

## Result

MVP Validated。

已从 `shared/community/data/vocab/intake-priority.csv` 的 P1 队列中筛出 150 个词，完成第一轮学习化：

| 页面 | 数量 |
|---|---:|
| `n2/knowledge/moji-goi/05-abstract-functions.md` | 50 |
| `n2/knowledge/moji-goi/06-action-verbs.md` | 80 |
| `n2/knowledge/moji-goi/07-register-collocations.md` | 20 |

本轮没有直接相信机器释义。已把 150 个词的核心义写入 `shared/vocab/data/manual-meanings.csv`，并在 `shared/vocab/data/review-status.csv` 标记 `n2_learning_page:reviewed`、补考试信号。随后重新生成词表并通过测试。

剩余风险：这 150 个词是第一批可学习材料，不代表 P1 全部完成。动作页的搭配已经按自/他倾向修正为保守表达，但后续仍应通过真实错题继续补例句和搭配。
