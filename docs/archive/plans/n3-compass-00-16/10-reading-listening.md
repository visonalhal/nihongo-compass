# 第 10 轮：阅读听力场景

## 目标

把词汇和语法拉回 N3 题型。学习材料必须服务阅读定位和听力判断。

## 实现策略

1. 增强 `07-reading.md`：
   - 指示词回收。
   - 接续词逻辑。
   - 作者态度。
   - 通知题条件。
   - 原因结果定位。
2. 增强 `08-listening.md`：
   - 最终决定。
   - 数字修正。
   - 委婉拒绝。
   - 顺序动作。
   - 场景词触发。
3. 让词汇页的 `exam_signal` 关联阅读和听力。
4. 让错题能回流到词汇、语法、阅读、听力任一层。

## 验证策略

人工抽检：

- 阅读抽 5 个训练点，确认能定位答案。
- 听力抽 5 个训练点，确认能判断最终决定。
- 词汇抽 20 个 `exam_signal`，确认能连接到题型。

文档检查：

```bash
rg -n "最终决定|数字修正|委婉拒绝|指示词|接续词|作者态度|exam_signal|考场信号" 07-reading.md 08-listening.md vocab/study
```

## 通过标准

- 阅读章节有可操作训练，不只是方法论。
- 听力章节有场景触发和陷阱识别。
- 词汇学习页能提示阅读/听力用途。

## 执行结果

- `07-reading.md` 新增阅读题型训练卡：
  - 指示词回收
  - 接续词逻辑
  - 作者态度
  - 通知题条件
  - 原因结果定位
- `08-listening.md` 新增听力题型训练卡：
  - 最终决定
  - 数字修正
  - 委婉拒绝
  - 顺序动作
  - 场景词触发
- `10-practice.md` 新增错题回流规则，错题能回流到 `vocab/study`、`05`、`07`、`08`、`09`。
- `data/vocab/review-status.csv` 新增或修正阅读/听力相关 `exam_signal`，重新生成词表后进入 `vocab/study/**`。

## 抽检记录

阅读训练点：

| 训练点 | 文件位置 | 结论 |
|---|---|---|
| 指示词回收 | `07-reading.md` | 要求把 `これ/それ/その/そう` 替换成前文完整事件 |
| 接续词逻辑 | `07-reading.md` | 明确转折、让步、总结、举例的答案方向 |
| 作者态度 | `07-reading.md` | 明确 `大切/必要/問題/残念/べき` 的态度信号 |
| 通知题条件 | `07-reading.md` | 明确 `場合/までに/だけ/変更` 的限制作用 |
| 原因结果定位 | `07-reading.md` | 明确从题干结果回找原因，从结果词后找结论 |

听力训练点：

| 训练点 | 文件位置 | 结论 |
|---|---|---|
| 最终决定 | `08-listening.md` | `じゃあ/では/それなら/やっぱり` 后的内容优先 |
| 数字修正 | `08-listening.md` | `ではなく` 后项、`から/に` 的新目标优先 |
| 委婉拒绝 | `08-listening.md` | `ちょっと/難しい/また今度` 不按字面接受 |
| 顺序动作 | `08-listening.md` | 问第一步时只取 `まず/先に` 后项 |
| 场景词触发 | `08-listening.md` | 学校、公司、餐厅购物、医院服务场景各有触发词 |

词汇 `exam_signal` 抽检：

| 指标 | 结果 |
|---|---|
| 有 `exam_signal` 的词条 | 44 |
| 明确连接阅读/听力题型的词条 | 24 |
| 抽检样例 | `授業`、`問題`、`意味`、`文章`、`連絡`、`会議`、`受付`、`予約`、`交換`、`まとめる`、`確認`、`課題`、`会計`、`注文`、`診察`、`制度`、`変更`、`情報`、`提案`、`文字` |

## 验证记录

```bash
python3 scripts/build_vocab.py
```

结果：`built 3524 vocabulary entries`。

```bash
python3 scripts/build_vocab.py --check
```

结果：通过。

```bash
python3 -m unittest tests/test_build_vocab.py
```

结果：`Ran 83 tests in 111.400s OK`。

```bash
python3 - <<'PY'
import csv
from pathlib import Path
rows = list(csv.DictReader(Path('data/vocab/jlpt-n3-n4-n5.csv').open(encoding='utf-8')))
with_signal = [r for r in rows if r.get('exam_signal')]
linked = [r for r in with_signal if '听力' in r['exam_signal'] or '阅读' in r['exam_signal']]
print('exam_signal total:', len(with_signal))
print('reading/listening linked:', len(linked))
raise SystemExit(1 if len(linked) < 20 else 0)
PY
```

结果：`exam_signal total: 44`，`reading/listening linked: 24`。

```bash
rg -n "最终决定|数字修正|委婉拒绝|指示词|接续词|作者态度|exam_signal|考场信号" 07-reading.md 08-listening.md vocab/study
```

结果：通过，有匹配。

```bash
python3 scripts/vocab_query.py word 禁煙
python3 scripts/vocab_query.py word 結論
```

结果：`禁煙` 显示听力座位条件信号，`結論` 显示阅读结论定位信号。

```bash
git diff --check
```

结果：通过。

## Checklist

- [x] 已增强阅读指示词训练。
- [x] 已增强阅读接续词训练。
- [x] 已增强作者态度训练。
- [x] 已增强听力最终决定训练。
- [x] 已增强听力数字修正训练。
- [x] 已增强委婉拒绝训练。
- [x] 词汇考场信号能回连阅读/听力。
- [x] 已完成本轮人工抽检。
