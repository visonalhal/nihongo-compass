# 第 16 轮：动作动词页普通名词巡检

## 目标

修复 `vocab/study/05-actions-verbs-*` 中混入大量普通 `名词` 的问题。

结论先写清楚：这些词大多不是应该删除的普通名词，而是 `確認`、`解決`、`努力`、`決定` 这类可以接 `する` 的动作性名词。当前问题是分类系统把它们放进 `动作动词` 域，却仍标成普通 `名词`，导致学习页看起来像动词页混了名词。

## 根因

生成链路现在是：

1. `guess_pos()` 根据英文释义和读音推断词性。
2. `ACTION_EXPRESSION_NOUNS` 把动作性名词送进 `动作动词` 域。
3. 但 `guess_pos()` 没有同步把这些动作性名词标成 `する名词`。
4. 渲染结果中这些词显示为 `词性=名词`、`类型=-`。

当前复现数据：

```text
动作动词 total: 719
动词: 660
する名词: 3
名词: 56
```

这些 `名词` 集中在：

- 感知认知：`分析`、`検討`、`確認`、`理解`、`調査` 等。
- 制作工作：`保存`、`修正`、`修理`、`計算`、`記入` 等。
- 规则责任：`決定`、`制限`、`維持`、`保護` 等。
- 应对解决：`予防`、`処理`、`努力`、`解決`、`克服` 等。
- 协作参加：`約束`、`協力`、`貢献`、`辞退` 等。

## 实现策略

1. 在 `guess_pos()` 中把 `ACTION_EXPRESSION_NOUNS` 识别为 `する名词`。
2. 保留 `FORCED_VERB_EXPRESSIONS` 的优先级，避免 `居る`、`始まる` 这类真动词被误标。
3. `classify_inflection_type()` 已经支持 `する名词`，不需要重写渲染层。
4. 在审计层新增硬门禁：`study_domain == 动作动词` 时，`pos_guess` 只能是 `动词` 或 `する名词`。
5. 补测试，防止以后普通名词再次进入 05 动词页。
6. 重新生成词表，不手改 `vocab/study/05-*`。

## 完成门禁

必须全部满足：

- `data/vocab/jlpt-n3-n4-n5.csv` 中 `study_domain=动作动词` 的 `pos_guess=名词` 数量为 0。
- `vocab/study/05-actions-verbs-part-*.md` 中不再出现表格行 `| ... | 名词 | - |`。
- `する名词` 可以保留在 05 动作动词页，因为它们是考试中需要按动作搭配记的词。
- `python3 scripts/build_vocab.py --check` 通过。
- `python3 -m unittest` 通过。
- `git diff --check` 通过。

## 验证命令

```bash
python3 - <<'PY'
import csv
rows=list(csv.DictReader(open('data/vocab/jlpt-n3-n4-n5.csv', encoding='utf-8')))
bad=[r for r in rows if r['study_domain']=='动作动词' and r['pos_guess']=='名词']
print(len(bad))
PY
```

```bash
rg -n '^\| .* \| .* \| .* \| 名词 \| - \|' vocab/study/05-actions-verbs-part-*.md
```

```bash
python3 scripts/build_vocab.py --check
python3 -m unittest
git diff --check
```

## Checklist

- [x] 已复现 05 动词页普通名词混入。
- [x] 已确认根因是动作性名词只进动作域但未标 `する名词`。
- [x] 已修正 `guess_pos()`。
- [x] 已新增动作域词性审计门禁。
- [x] 已补单元测试。
- [x] 已重新生成词表。
- [x] 已确认动作域普通 `名词` 数量为 0。
- [x] 已确认 05 动词页无普通 `名词` 表格行。
- [x] 已跑 `build_vocab.py --check`。
- [x] 已跑全量 `unittest`。
- [x] 已提交并 push。
