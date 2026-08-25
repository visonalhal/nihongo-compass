# 第 00 轮：基线冻结

## 目标

冻结当前项目状态，记录技术和内容问题的基线。不要在这一轮修复问题。

## 实现策略

1. 确认工作区状态：
   ```bash
   git status --short --branch
   ```
2. 记录当前规模：
   ```bash
   du -sh . data data/vocab vocab scripts tests
   find data/vocab vocab scripts tests -type f -maxdepth 4 -print0 | xargs -0 wc -l | sort -nr | head -30
   ```
3. 记录验证耗时：
   ```bash
   time python3 scripts/build_vocab.py --check
   time python3 -m unittest tests/test_build_vocab.py
   ```
4. 记录最大函数和最大测试：
   ```bash
   python3 - <<'PY'
   import ast, pathlib
   for p in [pathlib.Path("scripts/build_vocab.py"), pathlib.Path("tests/test_build_vocab.py")]:
       tree = ast.parse(p.read_text())
       funcs = [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)]
       print(p, "lines", len(p.read_text().splitlines()), "funcs", len(funcs))
       for n in sorted(funcs, key=lambda x: (x.end_lineno or x.lineno) - x.lineno, reverse=True)[:10]:
           print(n.name, n.lineno, (n.end_lineno or n.lineno) - n.lineno + 1)
   PY
   ```
5. 建立已知问题样本清单，至少包括：
   - `居る` 词性错误。
   - `散る` 释义错误。
   - `映る` 释义错误。
   - `沿う` 释义可疑。
   - `検査` 分类错误。
   - `vocab/study/README.md` 表头重复。

## 验证策略

- 本轮只验证基线命令能运行。
- 不要求测试变绿，因为这一轮不改逻辑。

## 通过标准

- 有清晰的工作区状态记录。
- 有脚本和测试耗时记录。
- 有已知坏样本列表。
- 没有修改生成逻辑和学习内容。

## 执行记录

执行日期：2026-05-24

工作区状态：

```text
## main...origin/main
?? docs/
```

规模记录：

```text
22M .
1.1M data
1.1M data/vocab
1.3M vocab
280K scripts
352K tests
```

最大文件和数据规模：

```text
47423 total
9346 scripts/build_vocab.py
4895 tests/test_build_vocab.py
4678 data/vocab/translation-cache.csv
3626 vocab/by-pos/index.md
3530 vocab/all.md
3525 data/vocab/zh-overrides.csv
3525 data/vocab/jlpt-n3-n4-n5.csv
2464 vocab/by-pos/nouns-expressions.md
2141 data/vocab/raw/open-anki-jlpt-decks/n3.csv
757 vocab/by-pos/verbs.md
```

最大函数和测试：

```text
scripts/build_vocab.py lines 9346 funcs 86
classify_semantic_group 6232 805
classify_study_domain 5714 516
is_suspicious_zh 5369 86
write_index 9193 78
memory_sort_key 8190 67

tests/test_build_vocab.py lines 4895 funcs 83
test_high_risk_machine_translations_are_overridden 341 210
test_residual_fallback_samples_are_rerouted_and_cleaned 1273 184
test_machine_translation_pollution_round_fourteen_is_overridden 2454 164
test_action_and_quality_literal_pollution_round_sixteen_is_overridden 2738 157
test_machine_translation_pollution_batch_is_overridden 1122 150
```

验证耗时：

```text
python3 scripts/build_vocab.py --check  4.60s user 0.05s system 99% cpu 4.687 total
python3 -m unittest tests/test_build_vocab.py  94.42s user 0.70s system 99% cpu 1:35.37 total
```

已知坏样本：

- `居る`：词性被标为名词，实际应按存在动词处理。
- `散る`：当前中文释义含“跌倒”，对 `to fall, to scatter (e.g., blossoms)` 不准确。
- `映る`：当前中文释义“予以反映；出来”不适合学习记忆。
- `沿う`：当前中文释义“一起跑；跟随”可疑，需按“沿着、遵循、符合”等义项校验。
- `検査`：当前归入 `动作动词 / 感知认知` 可疑，更适合作为检查/检验类名词处理。
- `vocab/study/README.md`：当前表格头重复。

## Checklist

- [x] 已运行 `git status --short --branch`。
- [x] 已记录仓库、数据、脚本、测试规模。
- [x] 已记录 `build_vocab.py --check` 耗时。
- [x] 已记录 `unittest` 耗时。
- [x] 已列出第一批已知坏样本。
- [x] 未修改词汇数据、生成脚本、生成产物。
