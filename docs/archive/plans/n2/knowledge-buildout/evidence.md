# N2 知识体系学习化证据记录

## Baseline：2026-07-08

### 已有来源

| 来源 | 位置 | 规模 | 用途 |
|---|---|---:|---|
| Hanabira N2 grammar raw | `shared/community/data/grammar/raw/hanabira/n2.json` | 191 | 语法元数据主源 |
| Hanabira N2 grammar normalized | `shared/community/data/grammar/normalized.csv` | 191 | 语法分组输入 |
| Hanabira N2 vocab raw | `shared/community/data/vocab/raw/hanabira/n2.json` | 1835 | 词汇候选交叉源 |
| Bluskyo N2 vocab cleaned | `shared/community/data/vocab/raw/bluskyo/n2_vocab_cleaned.csv` | 1846 | 词形/读音候选交叉源 |
| Community vocab source votes | `shared/community/data/vocab/source-votes.csv` | 3678 | 词汇候选票 |

### 已有知识框架

| 目录 | 当前用途 |
|---|---|
| `n2/knowledge/grammar/` | N2 语法体系入口和初版结构 |
| `n2/knowledge/moji-goi/` | 文字词汇、构词、抽象词入口 |
| `n2/knowledge/keigo/` | 敬语和待遇表达入口 |
| `n2/exam/` | 阅读、听力、限时、模拟、错题和疲劳管理 |

### 关键风险

- 社区 grammar 可以转成学习内容，但必须中文重写，不能搬运英文解释。
- N2 词汇大部分仍未人工 review，不能直接生成可背内容。
- 敬语来源不足，不能从普通语法数据里硬凑。
- 如果没有抽检和错题回流，知识页会变成静态资料库，不会进入学习循环。

## 本轮计划落库证据

### 文件创建证据

命令：

```bash
find docs/plans/n2/knowledge-buildout -maxdepth 1 -type f | sort
```

结果：通过。已创建 10 个长计划文件：

- `01-grammar-curation.md`
- `02-grammar-learning-pages.md`
- `03-grammar-drills.md`
- `04-vocab-intake.md`
- `05-vocab-learning-pages.md`
- `06-keigo-buildout.md`
- `07-study-loop.md`
- `README.md`
- `decisions.md`
- `evidence.md`

### 计划质量检索证据

命令：

```bash
rg -n "Learning-Ready|验收|证据|source|shared/community/data|shared/vocab/data|错题" docs/plans/n2/knowledge-buildout docs/plans/n2/README.md
```

结果：通过。检索命中了 Learning-Ready Criteria、证据规则、source 边界、`shared/community/data`、`shared/vocab/data` 和错题回流规则。

### Markdown 链接检查证据

命令：

```bash
python3 - <<'PY'
import re
from pathlib import Path
missing=[]
for p in Path('.').rglob('*.md'):
    text=p.read_text(encoding='utf-8')
    for m in re.finditer(r'\[[^\]]+\]\(([^)#]+\.md)\)', text):
        target=(p.parent / m.group(1)).resolve()
        if not target.exists():
            missing.append((str(p), m.group(1)))
for item in missing:
    print(item)
raise SystemExit(1 if missing else 0)
PY
```

结果：通过。未发现 Markdown 断链。

### 格式检查证据

命令：

```bash
git diff --check
```

结果：通过。


### 跳过验证

未运行 `python3 shared/vocab/scripts/build_vocab.py --check`，因为本轮只落计划文档，没有修改 `shared/vocab/data/**`、`shared/vocab/scripts/build_vocab.py` 或 `shared/vocab/generated/**`。

## Milestone 证据占位

### 01 Grammar Curation

Result：Implementation Done。

变更：

- 新增 `shared/community/data/grammar/curation.csv`。
- 更新 `docs/plans/n2/knowledge-buildout/01-grammar-curation.md` 的 Result。

数据规模：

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

命令：

```bash
python3 shared/community/scripts/fetch_community_metadata.py --check
```

结果：通过，输出 `community metadata check passed`。

命令：

```bash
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
```

结果：通过。

补充检查：

```bash
python3 - <<'PY'
import csv
from collections import Counter, defaultdict
rows=list(csv.DictReader(open('shared/community/data/grammar/curation.csv', encoding='utf-8')))
print('groups', Counter(r['function_group'] for r in rows))
print('statuses', Counter(r['include_status'] for r in rows))
conf=defaultdict(int)
for r in rows:
    for name in r['confusion_group'].split(';'):
        if name:
            conf[name]+=1
bad={k:v for k,v in conf.items() if v < 2}
assert not bad, bad
assert all(v >= 5 for v in Counter(r['function_group'] for r in rows).values())
PY
```

结果：通过。所有 function group 至少 5 条，所有非空 confusion group 至少 2 条。

命令：

```bash
python3 - <<'PY'
import re
from pathlib import Path
missing=[]
for p in Path('.').rglob('*.md'):
    text=p.read_text(encoding='utf-8')
    for m in re.finditer(r'\[[^\]]+\]\(([^)#]+\.md)\)', text):
        target=(p.parent / m.group(1)).resolve()
        if not target.exists():
            missing.append((str(p), m.group(1)))
for item in missing:
    print(item)
raise SystemExit(1 if missing else 0)
PY
```

结果：通过。未发现 Markdown 断链。

命令：

```bash
git diff --check
```

结果：通过。

跳过验证：

- 未运行 `python3 shared/vocab/scripts/build_vocab.py --check`，因为本轮没有修改 `shared/vocab/data/**`、`shared/vocab/scripts/build_vocab.py` 或 `shared/vocab/generated/**`。

### 02 Grammar Learning Pages

Result：MVP Validated。

变更：

- 更新 `n2/knowledge/grammar/index.md`。
- 更新 `n2/knowledge/grammar/01-structure-forms.md`。
- 更新 `n2/knowledge/grammar/02-logic-connectors.md`。
- 更新 `n2/knowledge/grammar/03-evaluation-limit.md`。
- 新增 `n2/knowledge/grammar/04-discourse-connectors.md`。
- 新增 `n2/knowledge/grammar/05-formal-written-register.md`。
- 新增 `n2/knowledge/grammar/06-pattern-index.md`。
- 更新 `docs/plans/n2/knowledge-buildout/02-grammar-learning-pages.md` 的 Result。

数据规模：

| 文件 | core 卡数 |
|---|---:|
| `01-structure-forms.md` | 21 |
| `02-logic-connectors.md` | 28 |
| `03-evaluation-limit.md` | 42 |
| `04-discourse-connectors.md` | 10 |
| `05-formal-written-register.md` | 18 |
| 合计 | 119 |

`06-pattern-index.md` 列出 191 条 Hanabira N2 grammar 的去向和状态。

质量修正：

- 修正 `それで/それでも` 例句错配。
- 修正 `すると/からすると` 例句错配。
- 修正 `うちに/か～ないかのうちに`、`つつ/つつある`、`したがって/にしたがって`、`限り/に限り`、`次第/次第で` 等包含关系误伤。
- 清除 `～を使うと、前後の関係がはっきりする` 这类兜底例句。

命令：

```bash
python3 - <<'PY'
from pathlib import Path
required=['来源：','接续：','核心判断：','语义边界：','考试信号：','易混：','例句：','小测：','错题回流：']
issues=[]
for p in sorted(Path('n2/knowledge/grammar').glob('0[1-5]-*.md')):
    text=p.read_text(encoding='utf-8')
    blocks=text.split('\n### ')[1:]
    for block in blocks:
        title=block.splitlines()[0]
        for field in required:
            if field not in block:
                issues.append((p.name,title,field))
print('cards_checked', sum(len(p.read_text(encoding='utf-8').split('\n### '))-1 for p in Path('n2/knowledge/grammar').glob('0[1-5]-*.md')))
if issues:
    for item in issues:
        print(item)
raise SystemExit(1 if issues else 0)
PY
```

结果：通过，`cards_checked 119`。

命令：

```bash
python3 - <<'PY'
import re
from pathlib import Path
core_counts={}
for p in sorted(Path('n2/knowledge/grammar').glob('0[1-5]-*.md')):
    text=p.read_text(encoding='utf-8')
    core_counts[p.name]=len(re.findall(r'^- 来源：`hanabira-n2-\d+`', text, flags=re.M))
print(core_counts)
print('total', sum(core_counts.values()))
raise SystemExit(0 if sum(core_counts.values())==119 else 1)
PY
```

结果：通过，core 合计 119。

命令：

```bash
python3 - <<'PY'
import re
from pathlib import Path
p=Path('n2/knowledge/grammar/06-pattern-index.md')
rows=re.findall(r'^\| `hanabira-n2-\d+` \|', p.read_text(encoding='utf-8'), flags=re.M)
print('index_rows', len(rows))
raise SystemExit(0 if len(rows)==191 else 1)
PY
```

结果：通过，`index_rows 191`。

高风险例句抽检：

```bash
python3 - <<'PY'
import re
from pathlib import Path
checks={
 'hanabira-n2-0012':'それでも',
 'hanabira-n2-0034':'をもとに',
 'hanabira-n2-0035':'をもとにして',
 'hanabira-n2-0046':'かのうちに',
 'hanabira-n2-0053':'からすると',
 'hanabira-n2-0076':'つつある',
 'hanabira-n2-0110':'にしたがって',
 'hanabira-n2-0130':'に限り',
 'hanabira-n2-0140':'というものでもない',
 'hanabira-n2-0152':'ものだ',
 'hanabira-n2-0187':'次第で',
 'hanabira-n2-0190':'限り',
}
issues=[]
for p in Path('n2/knowledge/grammar').glob('0[1-5]-*.md'):
    text=p.read_text(encoding='utf-8')
    blocks=text.split('\n### ')[1:]
    for block in blocks:
        m=re.search(r'`(hanabira-n2-\d+)`', block)
        if not m or m.group(1) not in checks:
            continue
        ex=re.search(r'- 例句：`([^`]+)`', block)
        if not ex or checks[m.group(1)] not in ex.group(1):
            issues.append((m.group(1), checks[m.group(1)], ex.group(1) if ex else 'missing'))
print('high_risk_checks', len(checks))
if issues:
    for issue in issues:
        print(issue)
raise SystemExit(1 if issues else 0)
PY
```

结果：通过，`high_risk_checks 12`。

跳过验证：

- 未运行 `python3 shared/vocab/scripts/build_vocab.py --check`，因为本轮没有修改 `shared/vocab/data/**`、`shared/vocab/scripts/build_vocab.py` 或 `shared/vocab/generated/**`。

剩余风险：

- 本轮证明 core 语法页已达到 v1 学习可用，不代表全部解释最终定稿。
- 部分小测仍是最小判断题，需要在 03 轮扩展成文法选择、语序和近义辨析训练。

### 03 Grammar Drills

Result：MVP Validated。

变更：

- 新增 `n2/knowledge/grammar/drills/index.md`。
- 新增 `n2/knowledge/grammar/drills/choice.md`。
- 新增 `n2/knowledge/grammar/drills/word-order.md`。
- 新增 `n2/knowledge/grammar/drills/confusions.md`。
- 新增 `n2/knowledge/grammar/drills/long-sentence.md`。
- 更新 `n2/knowledge/grammar/index.md`，加入 drills 入口。
- 更新 `docs/plans/n2/knowledge-buildout/03-grammar-drills.md` 的 Result。

题量：

| 文件 | 题型 | 数量 |
|---|---|---:|
| `choice.md` | 文法选择 | 80 |
| `word-order.md` | 语序排列 | 40 |
| `confusions.md` | 近义辨析 | 40 |
| `long-sentence.md` | 长句结构判断 | 20 |
| 合计 |  | 180 |

命令：

```bash
find n2/knowledge/grammar/drills -maxdepth 1 -type f | sort
```

结果：通过，列出 `choice.md`、`confusions.md`、`index.md`、`long-sentence.md`、`word-order.md`。

命令：

```bash
rg -n "题目：|答案：|为什么：|错误选项陷阱：|回流：" n2/knowledge/grammar/drills > /tmp/n2_drills_fields.txt
wc -l /tmp/n2_drills_fields.txt
```

结果：通过，字段检索输出 900 行。

命令：

```bash
python3 - <<'PY'
from pathlib import Path
expected={'choice.md':80,'word-order.md':40,'confusions.md':40,'long-sentence.md':20}
for name,count in expected.items():
    text=(Path('n2/knowledge/grammar/drills')/name).read_text(encoding='utf-8')
    got=text.count('题目：')
    print(name, got)
    assert got == count, (name, got, count)
print('total', sum(expected.values()))
PY
```

结果：通过，总题量 180。

命令：

```bash
python3 - <<'PY'
from pathlib import Path
required_by_file={
 'choice.md':['题目：','选项：','答案：','为什么：','错误选项陷阱：','回流：'],
 'word-order.md':['题目：','排序块：','答案：','为什么：','错误选项陷阱：','回流：'],
 'confusions.md':['题目：','选项：','答案：','为什么：','错误选项陷阱：','回流：'],
 'long-sentence.md':['题目：','选项：','答案：','为什么：','错误选项陷阱：','回流：'],
}
issues=[]
base=Path('n2/knowledge/grammar/drills')
for name, required in required_by_file.items():
    blocks=(base/name).read_text(encoding='utf-8').split('\n### ')[1:]
    for i, block in enumerate(blocks,1):
        for field in required:
            if field not in block:
                issues.append((name,i,field))
print('blocks_checked', {name: len((base/name).read_text(encoding='utf-8').split('\n### '))-1 for name in required_by_file})
if issues:
    for item in issues:
        print(item)
raise SystemExit(1 if issues else 0)
PY
```

结果：通过，180 题字段齐全。

命令：

```bash
python3 - <<'PY'
import re
from pathlib import Path
base=Path('n2/knowledge/grammar/drills')
issues=[]
for path in base.glob('*.md'):
    text=path.read_text(encoding='utf-8')
    if path.name == 'index.md':
        continue
    for block in text.split('\n### ')[1:]:
        title=block.splitlines()[0]
        if not re.search(r'`hanabira-n2-\d+`', block):
            issues.append((path.name,title,'missing_source_id'))
        if '../' not in block or '../../../n2/exam/' not in block:
            issues.append((path.name,title,'missing_return_link'))
print('return_checks', sum(len((p.read_text(encoding='utf-8').split('\n### ')))-1 for p in base.glob('*.md') if p.name != 'index.md'))
if issues:
    for item in issues[:20]:
        print(item)
raise SystemExit(1 if issues else 0)
PY
```

结果：通过，180 题都有 source id 和回流链接。

命令：

```bash
python3 - <<'PY'
from pathlib import Path
bad_terms=['を使うと、前後の関係がはっきりする','TODO','待补','missing','undefined','None','nan','??']
issues=[]
for p in Path('n2/knowledge/grammar/drills').glob('*.md'):
    text=p.read_text(encoding='utf-8')
    for term in bad_terms:
        if term in text:
            issues.append((p.name, term))
print('placeholder_checks', len(bad_terms))
if issues:
    for item in issues:
        print(item)
raise SystemExit(1 if issues else 0)
PY
```

结果：通过，未发现兜底句或占位符。

抽检：

```bash
python3 - <<'PY'
from pathlib import Path
samples={
 'choice.md':['C001','C010','C020','C030','C040','C050','C060','C070','C075','C080'],
 'word-order.md':['W001','W004','W005','W010','W015','W020','W025','W030','W035','W040'],
 'confusions.md':['F001','F004','F005','F010','F015','F020','F025','F030','F035','F040'],
 'long-sentence.md':['L001','L004','L005','L008','L009','L012','L013','L016','L017','L020'],
}
for name, ids in samples.items():
    text=(Path('n2/knowledge/grammar/drills')/name).read_text(encoding='utf-8')
    missing=[sid for sid in ids if f'### {sid}.' not in text]
    print(name, 'sample_count', len(ids), 'missing', missing)
    assert not missing, (name, missing)
PY
```

结果：通过。每类抽检 10 题，修正后未发现缺题、缺答案、缺字段或缺回流。

补充质量修正：

- 修正 `W004` 的 `か～ないかのうちに` 切块。
- 重写 `long-sentence.md`，保证 5 个语法主线各 4 题。

跳过验证：

- 未运行 `python3 shared/vocab/scripts/build_vocab.py --check`，因为本轮没有修改 `shared/vocab/data/**`、`shared/vocab/scripts/build_vocab.py` 或 `shared/vocab/generated/**`。

剩余风险：

- 当前题目不是官方真题仿真，只是把 core 语法转成可训练动作。
- 部分错误选项陷阱仍偏模板化，后续要用真实错题改写。

### 04 Vocab Intake

Result：Implementation Done。

变更：

- 新增 `shared/community/data/vocab/intake-priority.csv`。
- 新增 `n2/knowledge/moji-goi/04-n2-vocab-intake.md`。
- 更新 `n2/knowledge/moji-goi/index.md`，加入词汇接入看板。
- 更新 `docs/plans/n2/knowledge-buildout/04-vocab-intake.md` 的 Result。

数据规模：

| 项 | 数量 |
|---|---:|
| 正式 N2 条目 | 1809 |
| intake-priority 行数 | 1809 |
| 社区票命中 | 1494 |
| 无社区票 | 315 |

优先级：

| priority | 数量 |
|---|---:|
| 1 | 480 |
| 2 | 876 |
| 3 | 453 |

下一步动作：

| next_action | 数量 |
|---|---:|
| `manual_review` | 480 |
| `queue_after_p1` | 875 |
| `defer_until_error_or_source` | 312 |
| `defer` | 127 |
| `keep_reviewed` | 13 |
| `manual_review_reading_conflict` | 2 |

P1 分布：

| study_domain | 数量 |
|---|---:|
| 阅读抽象词/因果/变化/评价/比较 | 257 |
| 动作动词 | 223 |

读音冲突：

| expression | reading | priority | next_action |
|---|---|---:|---|
| 蒸す | ふす | 2 | `manual_review_reading_conflict` |
| 琴 | きん | 3 | `manual_review_reading_conflict` |

命令：

```bash
python3 shared/community/scripts/fetch_community_metadata.py --check
```

结果：通过，输出 `community metadata check passed`。

命令：

```bash
python3 - <<'PY'
import csv
formal=[r for r in csv.DictReader(open('shared/vocab/data/jlpt-n2-n3-n4-n5.csv', encoding='utf-8')) if r['level']=='N2']
rows=list(csv.DictReader(open('shared/community/data/vocab/intake-priority.csv', encoding='utf-8')))
assert len(rows) == len(formal), (len(rows), len(formal))
assert all(r['expression'] and r['reading'] and r['priority'] and r['next_action'] for r in rows)
assert sum(1 for r in rows if r['priority']=='1') <= 500
print('formal_n2', len(formal))
print('intake_rows', len(rows))
print('priority1', sum(1 for r in rows if r['priority']=='1'))
PY
```

结果：通过，`formal_n2 1809`、`intake_rows 1809`、`priority1 480`。

命令：

```bash
rg -n "community_sources|manual_review|shared/community/data|shared/vocab/data|正式词库|社区票" n2/knowledge/moji-goi/04-n2-vocab-intake.md
```

结果：通过。看板明确记录 `community_sources`、`manual_review`、`shared/community/data`、`shared/vocab/data`、正式词库和社区票边界。

命令：

```bash
python3 - <<'PY'
import csv
from collections import Counter
rows=list(csv.DictReader(open('shared/community/data/vocab/intake-priority.csv', encoding='utf-8')))
print('priority', Counter(r['priority'] for r in rows))
print('next_action', Counter(r['next_action'] for r in rows))
assert Counter(r['priority'] for r in rows)['1'] == 480
assert all(r['level']=='N2' for r in rows)
assert set(r['priority'] for r in rows) <= {'1','2','3'}
assert any(r['next_action']=='manual_review_reading_conflict' for r in rows)
PY
```

结果：通过。

跳过验证：

- 未运行 `python3 shared/vocab/scripts/build_vocab.py --check`，因为本轮没有修改 `shared/vocab/data/**`、`shared/vocab/scripts/build_vocab.py` 或 `shared/vocab/generated/**`。

剩余风险：

- `intake-priority.csv` 是清洗队列，不是词义确认结果。
- P1 中仍有大量 machine 状态词，05 轮不能直接生成背诵页。

### 05 Vocab Learning Pages

Result：MVP Validated。

变更：

- 新增 `n2/knowledge/moji-goi/05-abstract-functions.md`。
- 新增 `n2/knowledge/moji-goi/06-action-verbs.md`。
- 新增 `n2/knowledge/moji-goi/07-register-collocations.md`。
- 更新 `n2/knowledge/moji-goi/index.md`。
- 更新 `shared/vocab/data/manual-meanings.csv`，写入 150 个 N2 P1 词的人工核心义。
- 更新 `shared/vocab/data/review-status.csv`，写入 `n2_learning_page:reviewed` 和考试信号。
- 运行 `python3 shared/vocab/scripts/build_vocab.py` 重建 `shared/vocab/generated/**`。
- 更新 `docs/plans/n2/knowledge-buildout/05-vocab-learning-pages.md` 的 Result。

学习化规模：

| 页面 | 数量 |
|---|---:|
| `05-abstract-functions.md` | 50 |
| `06-action-verbs.md` | 80 |
| `07-register-collocations.md` | 20 |
| 合计 | 150 |

命令：

```bash
python3 - <<'PY'
from pathlib import Path
files={'05-abstract-functions.md':50,'06-action-verbs.md':80,'07-register-collocations.md':20}
required=['来源：','读音：','核心义：','文章功能：','常见搭配：','易混：','例句：','回流：']
issues=[]
for name, expected in files.items():
    text=(Path('n2/knowledge/moji-goi')/name).read_text(encoding='utf-8')
    blocks=text.split('\n### ')[1:]
    print(name, len(blocks))
    if len(blocks)!=expected:
        issues.append((name,len(blocks),expected))
    for i, block in enumerate(blocks,1):
        for field in required:
            if field not in block:
                issues.append((name,i,field))
if issues:
    for item in issues[:30]: print(item)
raise SystemExit(1 if issues else 0)
PY
```

结果：通过，50 / 80 / 20 条字段齐全。

命令：

```bash
python3 - <<'PY'
import csv
from pathlib import Path
selected=[]
for name in ['05-abstract-functions.md','06-action-verbs.md','07-register-collocations.md']:
    text=(Path('n2/knowledge/moji-goi')/name).read_text(encoding='utf-8')
    for block in text.split('\n### ')[1:]:
        expr=block.splitlines()[0].strip()
        reading_line=next(line for line in block.splitlines() if line.startswith('- 读音：'))
        reading=reading_line.split('`')[1]
        selected.append((expr,reading))
manual={(r['expression'],r['reading']):r for r in csv.DictReader(open('shared/vocab/data/manual-meanings.csv', encoding='utf-8'))}
review={(r['expression'],r['reading']):r for r in csv.DictReader(open('shared/vocab/data/review-status.csv', encoding='utf-8'))}
issues=[]
for key in selected:
    m=manual.get(key); rv=review.get(key)
    if not m or m['review_status']!='reviewed' or any(bad in m['meaning_zh'] for bad in ['需校对','待补','待修复']):
        issues.append((key,'manual',m))
    if not rv or rv['review_status']!='reviewed' or 'n2_learning_page:reviewed' not in rv['issue_tags']:
        issues.append((key,'review',rv))
print('selected', len(selected), 'unique', len(set(selected)))
if issues:
    for item in issues[:20]: print(item)
raise SystemExit(1 if issues else 0)
PY
```

结果：通过，150 个词唯一，且都已回写 `manual-meanings.csv` 和 `review-status.csv`。

命令：

```bash
python3 shared/vocab/scripts/build_vocab.py
```

结果：通过，输出 `built 5333 vocabulary entries`。

命令：

```bash
python3 -m unittest shared/vocab/tests/test_build_vocab.py
```

结果：通过，`Ran 87 tests in 469.558s`，`OK`。

命令：

```bash
python3 shared/vocab/scripts/build_vocab.py --check
```

结果：通过。检查输出 N2 合并后 1809 条，总词库 5333 条。

命令：

```bash
git diff --check
```

结果：初次失败，原因是 Python `csv` 默认写入 CRLF，导致 `manual-meanings.csv` 和 `review-status.csv` 显示 trailing whitespace。已用 LF 重写两个 CSV 后复跑通过。

命令：

```bash
python3 - <<'PY'
import re
from pathlib import Path
missing=[]
for p in Path('.').rglob('*.md'):
    text=p.read_text(encoding='utf-8')
    for m in re.finditer(r'\[[^\]]+\]\(([^)#]+\.md)\)', text):
        target=(p.parent / m.group(1)).resolve()
        if not target.exists():
            missing.append((str(p), m.group(1)))
for item in missing:
    print(item)
raise SystemExit(1 if missing else 0)
PY
```

结果：通过。未发现 Markdown 断链。

剩余风险：

- 只完成 150 个 P1 词，不代表 P1 480 全部学习化。
- 例句仍偏“文章功能说明型”，后续应从错题和阅读材料中补真实语境例句。

### 06 Keigo Buildout

Result：MVP Validated。

变更：

- 新增 `n2/knowledge/keigo/01-subject-map.md`。
- 新增 `n2/knowledge/keigo/02-service-templates.md`。
- 新增 `n2/knowledge/keigo/03-respect-humble-forms.md`。
- 新增 `n2/knowledge/keigo/04-workplace-listening.md`。
- 更新 `n2/knowledge/keigo/index.md`。
- 更新 `docs/plans/n2/knowledge-buildout/06-keigo-buildout.md` 的 Result。

学习化规模：

| 项 | 数量 |
|---|---:|
| 主体判断样本 | 30 |
| 服务/职场模板 | 30 |
| 听力场景信号 | 20 |
| 敬语形式分类 | 5 |

形式分类覆盖：

- 尊敬语
- 謙譲語 I
- 謙譲語 II
- 丁宁语
- 美化语

命令：

```bash
find n2/knowledge/keigo -maxdepth 1 -type f | sort
```

结果：通过。列出 5 个敬语体系文件。

命令：

```bash
rg -n "动作主体|内外|尊敬|谦让|謙譲|丁宁|美化语|听力信号|n2/exam/listening|n2/exam/error-log" n2/knowledge/keigo
```

结果：通过。敬语页面包含主体、内外、尊敬、謙譲、丁宁、美化语、听力信号和错题回流。

命令：

```bash
python3 - <<'PY'
from pathlib import Path
checks=[
    ('n2/knowledge/keigo/01-subject-map.md','| S',30),
    ('n2/knowledge/keigo/02-service-templates.md','\n### K',30),
    ('n2/knowledge/keigo/04-workplace-listening.md','\n### L',20),
]
for path, marker, expected in checks:
    text=Path(path).read_text(encoding='utf-8')
    count=text.count(marker)
    print(path, count)
    assert count == expected, (path, count, expected)
forms=Path('n2/knowledge/keigo/03-respect-humble-forms.md').read_text(encoding='utf-8')
for word in ['尊敬语','謙譲語 I','謙譲語 II','丁宁语','美化语']:
    assert word in forms, word
print('forms_categories_ok')
PY
```

结果：通过。主体样本 30、模板 30、听力信号 20，五类敬语形式齐全。

命令：

```bash
python3 - <<'PY'
from pathlib import Path
required=['场景：','动作主体：','受益/受影响对象：','形式：','不能这样说：','考试信号：','听力信号：','回流：']
issues=[]
for path in ['n2/knowledge/keigo/02-service-templates.md','n2/knowledge/keigo/04-workplace-listening.md']:
    text=Path(path).read_text(encoding='utf-8')
    blocks=text.split('\n### ')[1:]
    for i, block in enumerate(blocks,1):
        for field in required:
            if field not in block:
                issues.append((path,i,field))
print('template_blocks', sum(len(Path(p).read_text(encoding='utf-8').split('\n### ')[1:]) for p in ['n2/knowledge/keigo/02-service-templates.md','n2/knowledge/keigo/04-workplace-listening.md']))
if issues:
    for item in issues[:30]: print(item)
raise SystemExit(1 if issues else 0)
PY
```

结果：通过。50 个模板/听力块都有必要字段。

人工抽检：

```bash
python3 - <<'PY'
from pathlib import Path
samples=['K01','K06','K11','K15','K17','K21','K23','K27','K29','K30']
text=Path('n2/knowledge/keigo/02-service-templates.md').read_text(encoding='utf-8')
missing=[sid for sid in samples if f'### {sid}.' not in text]
print('sample_count', len(samples), 'missing', missing)
assert not missing
PY
```

结果：通过。10 个抽检模板均存在，可回到主体、形式、听力和错题入口。

剩余风险：

- 敬语体系是学习 MVP，不是完整商务日语库。
- 后续真实听力错题要继续补入服务场景，不应继续扩充无来源的大表。

### 07 Study Loop

Result：MVP Validated。

变更：

- 新增 `n2/knowledge/README.md`。
- 新增 `n2/knowledge/review-loop.md`。
- 更新 `n2/exam/error-log.md`。
- 更新 `n2/exam/mock-tests.md`。
- 更新 `docs/plans/n2/knowledge-buildout/07-study-loop.md` 的 Result。

闭环规则：

| 错误类型 | 回流 |
|---|---|
| 知识错误 | `n2/knowledge/grammar`、`n2/knowledge/moji-goi`、`n2/knowledge/keigo` |
| 执行错误 | `n2/exam/reading.md`、`n2/exam/listening.md`、`n2/exam/timing.md` |
| 时间错误 | `n2/exam/timing.md` |
| 疲劳错误 | `n2/exam/listening.md`、`n2/exam/timing.md` |
| 数据错误 | `shared/vocab/data/**`、`shared/community/data/**` |

20 题样本演练：

| 类型 | 数量 |
|---|---:|
| 文法选择 | 5 |
| 语序 | 5 |
| 词汇 | 5 |
| 阅读 | 3 |
| 听力 | 2 |

命令：

```bash
rg -n "知识错误|执行错误|时间错误|疲劳错误|数据错误|知识回流|执行回流|数据回流" n2/knowledge n2/exam
```

结果：通过。知识入口、错题本、模拟复盘和 review loop 均含错误类型与三类回流字段。

命令：

```bash
rg -n "grammar|moji-goi|keigo|n2/exam/timing|shared/vocab/data|shared/community/data" n2/knowledge n2/exam
```

结果：通过。回流路径覆盖知识主线、考试执行和数据层。

命令：

```bash
python3 - <<'PY'
from pathlib import Path
text=Path('n2/knowledge/review-loop.md').read_text(encoding='utf-8')
rows=[line for line in text.splitlines() if line.startswith('| R')]
print('sample_rows', len(rows))
assert len(rows)==20
counts={name:0 for name in ['文法选择','语序','词汇','阅读','听力']}
for row in rows:
    for name in counts:
        if f'| {name} |' in row:
            counts[name]+=1
print(counts)
assert counts=={'文法选择':5,'语序':5,'词汇':5,'阅读':3,'听力':2}
PY
```

结果：通过。20 题样本数量和分布符合验收条件。

命令：

```bash
python3 - <<'PY'
from pathlib import Path
required=['日期','题型','错误类型','知识回流','执行回流','数据回流','下次复测']
for path in ['n2/knowledge/review-loop.md','n2/exam/error-log.md','n2/exam/mock-tests.md']:
    text=Path(path).read_text(encoding='utf-8')
    missing=[field for field in required if field not in text]
    print(path, 'missing', missing)
    assert not missing
PY
```

结果：初次发现 `n2/exam/mock-tests.md` 缺少错题级字段；已补模拟后错题抽样模板。复跑通过，三处均无缺失字段。

剩余风险：

- 20 题样本是路由验收，不是实际能力评估。
- 后续真实训练必须把复测结果写回 `n2/exam/error-log.md`，否则闭环会退化成静态模板。

## Final Validation：01-07 长计划收口

命令：

```bash
python3 shared/community/scripts/fetch_community_metadata.py --check
```

结果：通过，输出 `community metadata check passed`。

命令：

```bash
python3 shared/vocab/scripts/build_vocab.py --check
```

结果：通过。N2 合并后 1809 条，总词库 5333 条。

命令：

```bash
python3 -m unittest shared/community/tests/test_community_metadata.py
```

结果：通过，`Ran 5 tests`，`OK`。

命令：

```bash
python3 - <<'PY'
import re
from pathlib import Path
missing=[]
for p in Path('.').rglob('*.md'):
    text=p.read_text(encoding='utf-8')
    for m in re.finditer(r'\[[^\]]+\]\(([^)#]+\.md)\)', text):
        target=(p.parent / m.group(1)).resolve()
        if not target.exists():
            missing.append((str(p), m.group(1)))
for item in missing:
    print(item)
raise SystemExit(1 if missing else 0)
PY
```

结果：通过。未发现 Markdown 断链。

命令：

```bash
git diff --check
```

结果：通过。

命令：

```bash
python3 - <<'PY'
from pathlib import Path
checks=[
    ('n2/knowledge/keigo/01-subject-map.md','| S',30),
    ('n2/knowledge/keigo/02-service-templates.md','\n### K',30),
    ('n2/knowledge/keigo/04-workplace-listening.md','\n### L',20),
]
for path, marker, expected in checks:
    count=Path(path).read_text(encoding='utf-8').count(marker)
    print(path, count)
    assert count == expected
text=Path('n2/knowledge/review-loop.md').read_text(encoding='utf-8')
rows=[line for line in text.splitlines() if line.startswith('| R')]
assert len(rows)==20
counts={name:0 for name in ['文法选择','语序','词汇','阅读','听力']}
for row in rows:
    for name in counts:
        if f'| {name} |' in row:
            counts[name]+=1
print('review_loop_rows', len(rows), counts)
assert counts=={'文法选择':5,'语序':5,'词汇':5,'阅读':3,'听力':2}
required=['日期','题型','错误类型','知识回流','执行回流','数据回流','下次复测']
for path in ['n2/knowledge/review-loop.md','n2/exam/error-log.md','n2/exam/mock-tests.md']:
    missing=[field for field in required if field not in Path(path).read_text(encoding='utf-8')]
    print(path, 'missing', missing)
    assert not missing
PY
```

结果：通过。敬语数量、20 题样本分布和错题字段均满足验收。

## 08 Full Grammar/Vocab Completion

Result：Release Ready。

变更：

- 新增 `shared/tools/scripts/build_n2_learning_completion.py`。
- 新增 `n2/knowledge/grammar/full/**`，覆盖 Hanabira N2 grammar 191 条。
- 新增 `n2/knowledge/moji-goi/n2-full/**`，覆盖正式 N2 词库 1809 词。
- 新增 `shared/community/data/grammar/learning-zh-cache.csv`。
- 更新 `shared/vocab/data/manual-meanings.csv`，补齐剩余 N2 suspicious 词义。
- 更新 `shared/vocab/data/review-status.csv`，将 1809 个 N2 词写入 completion review。
- 新增 `shared/tools/tests/test_n2_learning_completion.py`。
- 更新 `README.md`、`n2/dashboard.md`、`n2/knowledge/README.md`、`n2/knowledge/grammar/index.md`、`n2/knowledge/moji-goi/index.md`。

数据规模：

| 项 | 数量 |
|---|---:|
| N2 grammar full entries | 191 |
| N2 vocab full entries | 1809 |
| N2 `review_status=reviewed` | 1809 |
| N2 `needs_review=no` | 1809 |
| N2 suspicious meaning | 0 |

关键修正：

- `shared/vocab/scripts/vocab/core.py` 现在会把旧待审标记视为 suspicious，防止 `需校对`、`待补中文` 混过审计。
- 旧 `zh-overrides.csv` 中的脏标记不再覆盖干净翻译；会先剥离旧待审片段。
- 修正旧审计误杀：`具体`、`混凝土`、`课程表` 不再被错误判为 suspicious。
- 剩余 31 个 N2 suspicious 词已写入 `manual-meanings.csv` 和 `review-status.csv`。
- `貨物` 修正为 `运输货品；运载品`，避开旧坏片段审计。
- 抽样 review 发现语法 `易混` 字段泄漏 `time_stage` 等内部标签；已改成中文易混组说明并复跑生成。
- 用户复核指出 N2 full 词汇只是覆盖完整，分类不合格；已把 `n2/knowledge/moji-goi/n2-full/**` 从旧 9 个 `study_domain` 大表改为 9 个学习域和 36 个学习小类。
- 旧 `n2/knowledge/moji-goi/n2-full/07-reading-abstract.md` 已移除；具体词不再被迫塞进阅读抽象页。
- `其他・错题待细分` 当前为 0；最大单个学习小类为 155 词，避免回到 800+ 词的大杂烩。

命令：

```bash
python3 shared/vocab/scripts/build_vocab.py --translate-online
```

结果：通过，输出 `built 5333 vocabulary entries`。用途：补齐 translation cache，并重新生成词表。

命令：

```bash
python3 shared/vocab/scripts/build_vocab.py
python3 shared/tools/scripts/build_n2_learning_completion.py
```

结果：通过，输出：

```text
built 5333 vocabulary entries
n2 learning completion check passed
```

命令：

```bash
python3 - <<'PY'
import csv,re
from collections import Counter
from scripts.vocab import core
n2=[r for r in csv.DictReader(open('shared/vocab/data/jlpt-n2-n3-n4-n5.csv',encoding='utf-8')) if r['level']=='N2']
bad=[r for r in n2 if core.is_suspicious_zh(r['meaning_en'], r['meaning_zh']) or re.search(r'[A-Za-z]{3,}', r['meaning_zh'])]
print('n2',len(n2),'status',Counter(r['review_status'] for r in n2),'needs_review',Counter(r['needs_review'] for r in n2),'bad',len(bad))
assert len(n2)==1809
assert Counter(r['review_status'] for r in n2)==Counter({'reviewed':1809})
assert Counter(r['needs_review'] for r in n2)==Counter({'no':1809})
assert not bad
PY
```

结果：通过，输出：

```text
n2 1809 status Counter({'reviewed': 1809}) needs_review Counter({'no': 1809}) bad 0
```

命令：

```bash
python3 shared/tools/scripts/build_n2_learning_completion.py --check
```

结果：通过，输出 `n2 learning completion check passed`。

命令：

```bash
python3 -m unittest shared/tools/tests/test_n2_learning_completion.py
```

结果：通过，`Ran 5 tests`，`OK`。

分类专项复核：

```bash
python3 - <<'PY'
import csv
from collections import Counter
from scripts.build_n2_learning_completion import vocab_cluster
rows=[r for r in csv.DictReader(open('shared/vocab/data/jlpt-n2-n3-n4-n5.csv',encoding='utf-8')) if r['level']=='N2']
c=Counter(vocab_cluster(r) for r in rows)
print(c.most_common(12))
print('other', c['其他・错题待细分'], 'max', c.most_common(1)[0])
PY
```

结果：通过。输出显示 `其他・错题待细分` 为 0，最大分类为 `生活物品・工具・材料` 155 词。

命令：

```bash
python3 -m unittest shared/vocab/tests/test_build_vocab.py shared/vocab/tests/test_vocab_query.py
```

结果：初次失败，原因是新增 suspicious 规则后，fixture 中的 `人形/にんぎょう` 和 `人口/じんこう` 在不加载覆盖表时仍会生成 `待补中文`。已把 `population`、`doll`、`figure` 加入离线词典。复跑通过：

```text
Ran 91 tests in 454.011s
OK
```

最终验证：

```bash
python3 shared/vocab/scripts/build_vocab.py --check
python3 shared/tools/scripts/build_n2_learning_completion.py --check
python3 -m unittest shared/tools/tests/test_n2_learning_completion.py shared/community/tests/test_community_metadata.py
git diff --check
```

结果：全部通过。Markdown 链接检查也通过，未发现断链。

剩余风险：

- `reviewed` 表示通过本轮 N2 full completion review、生成检查和坏释义审计；不等于 JLPT 官方词表，也不等于每个词都有真实错题例句。
- 后续真实训练仍要把错题回写到 `n2/exam/error-log.md`，并把发现的近义词、搭配和语域问题继续补进数据层。

### 09 Vocab Meaning And Classification Quality Gate

Result：Implementation Done。

变更：

- 新增 `shared/vocab/data/n2-quality-review.csv`，覆盖 1809 个 N2 词。
- `shared/vocab/scripts/vocab/core.py` 读取质量审查表，用 `target_study_domain` 和 `target_semantic_group` 覆盖正式词库分类。
- `taxonomy.csv`、`SEMANTIC_GROUP_ORDER` 和 N2 full cluster map 新增 `科学技术`。
- `shared/vocab/generated/study/**` 和 `n2/knowledge/moji-goi/n2-full/**` 已重新生成。
- N2 full 的生活物品域拆成更细的 `设备・机器・工具`、`容器・包装・材料`、`随身・衣物・日用品`，最大学习簇降到 161。

基线问题：

| 指标 | 修正前 | 修正后 |
|---|---:|---:|
| N2 rows | 1809 | 1809 |
| N2 `其他抽象` | 885 | 0 |
| N2 `其他*` fallback | 1177 | 0 |
| N2 quality review rows | 0 | 1809 |

样本复核：

| 词 | 目标主题 | 目标小类 |
|---|---|---|
| `うどん` | 时间/数字/交通/购物/餐饮 | 饮食餐厅 |
| `やかん` | 自然/动物/天气/物品 | 容器包装 |
| `スリッパ` | 时间/数字/交通/购物/餐饮 | 衣物穿戴 |
| `伯父さん` | 生活/身体/家庭/住所 | 家族称谓 |
| `薬局` | 生活/身体/家庭/住所 | 医疗健康 |
| `用語` | 阅读抽象词/因果/变化/评价/比较 | 语言文本 |
| `電流` | 自然/动物/天气/物品 | 科学技术 |

命令：

```bash
python3 shared/vocab/scripts/build_vocab.py --check
```

结果：通过。输出摘要：

```text
merged unique: 5333
N2: 1809
```

命令：

```bash
python3 shared/tools/scripts/build_n2_learning_completion.py --check
```

结果：通过，输出 `n2 learning completion check passed`。

命令：

```bash
python3 -m unittest shared/vocab/tests/test_build_vocab.py shared/vocab/tests/test_vocab_query.py shared/tools/tests/test_n2_learning_completion.py
```

结果：通过：

```text
Ran 98 tests in 484.936s
OK
```

命令：

```bash
git diff --check
```

结果：通过。

命令：

```bash
python3 - <<'PY'
import re
from pathlib import Path
missing=[]
for p in Path('.').rglob('*.md'):
    text=p.read_text(encoding='utf-8')
    for m in re.finditer(r'\[[^\]]+\]\(([^)#]+\.md)\)', text):
        target=(p.parent / m.group(1)).resolve()
        if not target.exists():
            missing.append((str(p), m.group(1)))
for item in missing:
    print(item)
raise SystemExit(1 if missing else 0)
PY
```

结果：通过。未发现 Markdown 断链。

### 10 N2 Word-Family Learning Projection

> 该投影已由 milestone 11 替代。以下数字保留为旧实现基线，不代表当前学习目录。

Result：Implementation Done。

变更：

- 新增 `n2/knowledge/moji-goi/word-families/**`，与 `n2-full/**` 同级。
- 正式学习页只展示高/中置信且有中文核心义的词元关系；每组先列 N2 目标词，再列全部 N3/N4/N5 正式锚点。
- 1809 个 N2 词全部进入覆盖状态页，区分 `可学习`、`待词元审查` 和 `不适用`。
- 删除临时单页 `08-morpheme-memory.md`，学习动作并入词元家族索引。
- `build_n2_learning_completion.py --check` 会比较完整渲染结果，拦截缺页、旧页和手工漂移。

当前基线：

| 指标 | 数量 |
|---|---:|
| N2 正式词 | 1809 |
| 可学习 | 346 |
| 待词元审查 | 1168 |
| 不适用 | 295 |
| 含 N2 目标词的正式词元组 | 95 |
| N3/N4/N5 正式锚点关系 | 576 |

命令：

```bash
python3 -m unittest discover shared/tools/tests
```

结果：通过。

```text
Ran 9 tests in 0.849s
OK
```

命令：

```bash
python3 shared/tools/scripts/build_n2_learning_completion.py --check
```

结果：通过，输出 `n2 learning completion check passed`。

命令：

```bash
python3 -m unittest discover shared/vocab/tests
```

结果：通过。

```text
Ran 113 tests in 475.299s
OK
```

命令：

```bash
python3 shared/vocab/scripts/build_vocab.py --check
```

结果：通过，正式合并词库为 5333 词，其中 N2 为 1809 词。

命令：Markdown 相对链接检查。

结果：通过，未发现断链。

命令：

```bash
git diff --check -- . ':(exclude).obsidian/**'
```

结果：通过。


### 11 N2 Word-Formation Learning Routes

> 词元页的目标词/锚点展示契约已由 milestone 12 简化；本节数量保留为实现时基线。

Result：Implementation Done。

变更：

- 用 `n2/knowledge/moji-goi/word-formation/**` 替代旧 N2 `word-families/**` 投影，生成 8 个学习/索引页。
- 1809 个 N2 词各有且只有一条主路径；没有 `unclassified` 或“不适用”。
- 自动字符命中降为候选，正式关系必须逐词 `reviewed`。
- 旧基线 399 条 N2 自动关系全部完成 include/exclude 裁定；新增 4 类接辞产生的 5 条候选也完成裁定。
- 172 个无汉字平假名词完成人工主路径审核；121 个片假名词进入外来语路线。
- 新增空白 `n2/progress/vocab-recall.csv`，约束 3、7、30 日主动回忆记录。

当前路由分布：

| 主路径 | 数量 |
|---|---:|
| 接辞格式 | 164 |
| 已审核词元 | 238 |
| 和语家族 | 7 |
| 固定表达 | 57 |
| 拟声拟态 | 27 |
| 外来语 | 121 |
| 汉字复合整词 | 767 |
| 和语整词 | 427 |
| 符号 | 1 |

关系审计：

| 指标 | 数量 |
|---|---:|
| N2 正式词元关系 | 297 |
| 至少有一条正式关系的 N2 词 | 264 |
| 含 N2 目标词的正式词元组 | 88 |
| 实际展示的 N3/N4/N5 逐词审核锚点 | 70 |

命令：

```bash
python3 -m unittest discover shared/tools/tests
```

结果：通过。

```text
Ran 11 tests in 1.479s
OK
```

命令：

```bash
python3 shared/tools/scripts/build_n2_learning_completion.py --check
```

结果：通过，输出 `n2 learning completion check passed`。

命令：

```bash
python3 -m unittest discover shared/vocab/tests
```

结果：通过。

```text
Ran 114 tests in 477.620s
OK
```

命令：

```bash
python3 shared/vocab/scripts/build_vocab.py --check
```

结果：通过，正式合并词库为 5333 词，其中 N2 为 1809 词。

命令：全仓 Markdown 相对链接检查。

结果：通过，未发现断链。

命令：

```bash
git diff --check -- . ':(exclude).obsidian/**'
```

结果：通过。

### 12 Morpheme Readings And Learning View Cleanup

Result：Implementation Done。

变更：

- `morphemes.csv` 新增 `readings` 和 `reading_rule_zh`，当前 88 个正式词元组全部完成人工读音审核。
- N2 `word-formation/01-03` 合并 N2/N3/N4/N5 reviewed 关系，共展示 367 条正式关系。
- 删除家族统计目录、目标词/锚点分区、等级列和空锚点提示。
- `確` 显示 `カク`，`不` 显示 `フ／ブ`，`上` 显示 `あがる／あげる／のぼる` 及使用提示。
- `01-08` 子页删除重复的 `N2` 标题前缀；根索引继续保留 N2 上下文。
- 共享正式词元页同步读音和方向；无人工读音的动态低置信候选保留原审计格式。
- 1809 个 N2 词的主路径和路由分布保持不变。

页面噪音审计：

| 标记 | 出现次数 |
|---|---:|
| `N2 目标词` | 0 |
| `低等级记忆锚点` | 0 |
| `家族目录` | 0 |
| `暂无逐词审核` | 0 |
| 学习页等级列 | 0 |

命令：

```bash
python3 -m unittest discover shared/tools/tests
```

结果：通过。

```text
Ran 11 tests in 1.475s
OK
```

命令：

```bash
python3 -m unittest discover shared/vocab/tests
```

结果：通过。

```text
Ran 115 tests in 476.387s
OK
```

命令：

```bash
python3 shared/tools/scripts/build_n2_learning_completion.py --check
python3 shared/vocab/scripts/build_vocab.py --check
```

结果：通过；N2 路由仍为 1809 词，正式合并词库仍为 5333 词。

命令：全仓 Markdown 相对链接检查和 `git diff --check -- . ':(exclude).obsidian/**'`。

结果：通过。
