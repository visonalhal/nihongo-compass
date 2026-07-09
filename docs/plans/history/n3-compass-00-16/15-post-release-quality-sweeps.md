# 第 15 轮：追加质量巡检

## 目标

总体整改完成后，再做风险分层巡检，专门抓翻译错误、归类错误和同形异读导致的错误。

这里不承诺“3524 个词 0 错”。那是假的。真正可执行的目标是：把高风险错误扫出来，修正高置信问题，并把发现的问题纳入 known issues、review status、source votes 和自动审计。

## 巡检轮次

### 15.1 翻译风险巡检

检查范围：

- 中文释义里残留英文或日文。
- 中文释义出现 `待补中文`、`需校对`。
- 交通词被过度泛化成 `电车`。
- `上` 这类同形异读被统一套成一个中文义。
- 多义词漏义，例如 `口` 漏掉 `job opening`。

发现并修正：

| 词 | 问题 | 修正 |
|---|---|---|
| `急行(きゅうこう)` | `express train or bus` 被翻成泛泛的 `电车` | `急行；快车` |
| `汽車(きしゃ)` | `train (steam)` 被翻成 `电车` | `火车；蒸汽火车` |
| `下り(くだり)` | `down-train` 被翻成 `电车` | `下行；下行列车` |
| `列車(れっしゃ)` | `train (ordinary)` 被翻成 `电车` | `列车；火车` |
| `上(じょう)` | 同形异读被套成 `上面；在上方` | `上等；上卷；上级` |
| `上(うわ)` | 同形异读被套成 `上面；在上方` | `上部；表面；外侧` |
| `上(かみ)` | 同形异读被套成 `上面；在上方` | `上方；上游；上位` |
| `口(くち)` | 漏掉 `job opening` 义 | `嘴；开口；岗位名额` |

### 15.2 归类风险巡检

检查范围：

- 人物词被放进自然物品。
- 语言单位被放进课程学习或文本作品。
- 同形异读词不按读音分流。
- `其他*`、兜底组和跨域词抽检。

发现并修正：

| 词 | 问题 | 修正 |
|---|---|---|
| `世話(せわする)` | 归入 `说话沟通`，但实际是照顾/关照关系 | `人际/沟通/情绪/态度 / 关系交往` |
| `字(じ)` | 未稳定进入语言单位 | `阅读抽象词/因果/变化/评价/比较 / 语言单位` |
| `漢字(かんじ)` | 放在课程学习，学习路径不准 | `阅读抽象词/因果/变化/评价/比较 / 语言单位` |
| `人物(じんぶつ)` | 被放进自然物品工具 | `人际/沟通/情绪/态度 / 称呼人物` |
| `方々(かたがた)` | 被放进方位位置，和 `方々(ほうぼう)` 混 | `人际/沟通/情绪/态度 / 称呼人物` |

### 15.3 防回归巡检

已补入口：

- `data/vocab/manual-meanings.csv`
- `data/vocab/review-status.csv`
- `data/vocab/known-issues.csv`
- `data/vocab/source-votes.csv`
- `scripts/vocab/core.py` 审计规则
- `tests/test_vocab_classify.py`
- `tests/test_vocab_normalize.py`

确认结果：

- `bad_translation` known issues：11 个，全部可查询。
- `domain_error` known issues：6 个，全部可查询。
- known entry issues 全部为 `reviewed`。
- known entry issues 全部有 `manual-meanings` source vote。
- `reviewed` 词条从 5 个增加到 18 个。

## 验证策略

运行：

```bash
python3 -m unittest tests.test_vocab_classify tests.test_vocab_normalize
python3 scripts/build_vocab.py --check
python3 scripts/vocab_query.py issue bad_translation --limit 0
python3 scripts/vocab_query.py issue domain_error --limit 0
```

最终收尾还要运行：

```bash
python3 -m unittest
python3 scripts/build_vocab.py --check
git diff --check
```

## 通过标准

- 新发现的高置信错误已经修正。
- 修正必须从数据或分类规则入口进入，不手改生成 Markdown。
- 每个修正项都有 known issue 防回归。
- 每个修正项都有 reviewed 状态和 source vote。
- 自动验证通过。

## Checklist

- [x] 已完成翻译风险巡检。
- [x] 已修正交通词泛化错误。
- [x] 已修正 `上` 的同形异读错误。
- [x] 已补足 `口` 的多义释义。
- [x] 已完成归类风险巡检。
- [x] 已修正语言单位归类。
- [x] 已修正人物词归类。
- [x] 已补 known issues。
- [x] 已补 review status。
- [x] 已补 source votes。
- [x] 已补自动测试。
- [x] 已跑全量 unittest。
- [x] 已跑 `build_vocab.py --check`。
- [x] 已提交并 push。
