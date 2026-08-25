# M3 文字・語彙重建

## Goal

把文字词汇从全量词表、错误分类和孤立释义，重建为读音规律、构词关系、语义对比、搭配和语域知识。

## Non-Goals

- 不把 1809 个 N2 候选词逐个搬入 Knowledge。
- 不重建正式词库的完整数据质量系统。
- 不使用通用句子假装词汇例句。
- 不按五十音、source vote、priority 或 review status 组织 lesson。

## Scope

目标 lesson：

1. 汉字读音与表记
2. 接辞与汉字语素
3. 复合动词
4. 近义词和语义边界
5. 搭配、助词和语域
6. 固定表达
7. 拟声拟态词
8. 外来语

## Checklist

- [x] 更新 moji-goi index，只保留能力目标和学习顺序。
- [x] 完成 8 个目标 lesson；如调整数量，先记录决策。
- [x] 汉字读音规则只保留有可靠适用边界的规律，并给出反例或限制。
- [x] 构词 lesson 解释词元贡献，不用错误中文拆字。
- [x] 复合动词解释前后项如何共同形成意义，不做纯字形归组。
- [x] 近义词以词群组织，并给出实际搭配和语境差异。
- [x] 动词核验自动词/他动词、常见助词和可接受宾语。
- [x] 固定表达说明场景和语气，不按机器类别硬分。
- [x] 拟声拟态词使用能体现感官、状态或动作方式的例句。
- [x] 外来语按日语实际义核验，不按英语同源词直译。
- [x] 每课小测至少包含一次从语境选词或产出搭配。
- [x] 完成一次全量人工语言 review 和一次交叉抽检。

## Acceptance Criteria

- 目标 8 个 lesson 均符合 plan-level lesson contract。
- 每个纳入课程的词至少提供正确读音、核心义，以及搭配、对比或构词关系中的一项；孤立释义不能独立成卡。
- 动词内容没有明显词性、自动词/他动词或助词错误。
- 外来语解释反映日语常用义，明确必要的 false friend 差异。
- 不存在 `文章では X が手がかりになる`、`説明文では X が動作の結果を示す` 等可替换任意词的伪例句。
- 不存在把 `目下（もっか）`、`コンセント`、`オルガン`、`スマート` 等已知问题原样带入新课程。
- 每个语义对比组能给出至少一个可观察差异：对象、程度、因果角色、搭配、语域或说话人态度。
- Moji-goi 正文的 forbidden-noise 检索为零。
- `n2-full/**`、word route index 和 vocab intake 不再被新入口引用。

## Validation

```bash
find n2/knowledge/moji-goi -maxdepth 1 -type f -name '*.md' | sort
rg -n '^## 本课小结$|^> 小结：|^## 小测$|^## 答案$' \
  n2/knowledge/moji-goi/{01-reading-orthography,02-affixes-morphemes,03-compound-verbs,04-semantic-contrasts,05-collocations-register,06-fixed-expressions,07-mimetics,08-loanwords}.md
if rg -n '来源：|状态：|priority|考试信号：|错题回流：|^- 回流：|shared/(community|vocab)/' \
  n2/knowledge/moji-goi/{01-reading-orthography,02-affixes-morphemes,03-compound-verbs,04-semantic-contrasts,05-collocations-register,06-fixed-expressions,07-mimetics,08-loanwords}.md; then exit 1; fi
if rg -n '文章では.*手がかりになる|説明文では.*動作の結果を示す' \
  n2/knowledge/moji-goi/{01-reading-orthography,02-affixes-morphemes,03-compound-verbs,04-semantic-contrasts,05-collocations-register,06-fixed-expressions,07-mimetics,08-loanwords}.md; then exit 1; fi
git diff --check
```

如果修改正式词汇数据或生成规则，追加：

```bash
python3 -m unittest discover shared/vocab/tests
python3 shared/vocab/scripts/build_vocab.py --check
```

人工验证：

- 每课随机抽取至少 5 个词，检查读音、词义、搭配和例句。
- 所有外来语和所有标记为高风险的旧错误执行 100% review。
- 随机遮住中文释义，用例句和搭配判断能否区分同组词。

## Failure Signals

- 学习页重新退化成大表或一词一条记录。
- 为保持旧分类而把词放入不符合其实际意义的章节。
- 例句只说明“这是线索”，没有展示词的句法和语境。
- 数据检查通过，但人工抽检仍发现基础词义、读音或助词错误。

## Result

Completed，2026-08-22。

- 8 个目标 lesson 全部完成，词汇知识单位由全量词表改为读音规律、构词关系、近义词群、搭配和场景。
- `目下` 的旧错读未进入课程；`コンセント`、`オルガン`、`スマート` 等高风险外来语已按日语实际义重写。
- 全量人工 review、搭配抽检和跨领域新语境验证完成；修正记录见 [evidence](./evidence.md)。
