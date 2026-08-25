# 证据

## Baseline

### Repository state

- 审阅日期：2026-08-22。
- 审阅范围：`n2/knowledge/**/*.md` 全部 54 份文档。
- 总行数：约 16,565。
- 工作区已有修改：`.obsidian/workspace.json`；本计划不得触达。

### Structural noise

全量结构检索得到：

| 项目 | 数量 |
|---|---:|
| `来源` 字段 | 460 |
| `状态` 字段 | 191 |
| `考试信号` 字段 | 360 |
| per-card `小测` | 310 |
| `回流` / `错题回流` | 690 |
| grammar core cards | 119 |
| grammar full cards | 191 |
| 独立 grammar drills | 180 |
| 通用伪词汇例句 | 150 |

这些数量只证明当前结构由模板和记录驱动，不作为新计划的内容完成指标。

### Representative correctness failures

- `Verb ことなく` 被写成 `动词ます形去ます + ことなく`，例句自身却使用辞书形 `休むことなく`。
- `～上で` 没有区分 `Vた上で` 与 `V辞书形 / Nの上で`。
- `～ままに`、`～あまり`、`～がち`、`～っこない`、`～ばかりだ` 等存在错误或过度泛化的接续。
- `目下` 在“目前”义下被标为 `めした`，应区分 `もっか` 与 `めした`。
- `コンセント`、`オルガン`、`スマート` 等按英语同源词直译，没有给出日语常用义。
- 动作词页面存在词性、自动词/他动词、助词和语义分类错误。
- 敬语页面把“较直接、场合不够合适”写成“不能这样说”。
- grammar drills 多数在题干中同时出现目标标签和完整例句，错误选项解释重复模板，不能证明辨析能力。

## Reference Plan Pattern

已核对两个用户指定项目：

- Premier Store OS TS：`docs/plans/YYYY-MM-DD-topic/README.md` 负责 objective、status、scope、validation 和 completion boundary，`evidence.md` 保存实施与验证事实。
- Helix：同样使用日期目录，并进一步要求目录 README 为状态 owner、一个 active milestone、独立 `decisions.md` / `evidence.md`、每个 milestone 包含验收和失败信号。

本计划采用两者共同结构，并使用 Helix 的 milestone 细化方式；没有照搬工程发布、分支或生产 rollout 字段。

## Milestone Evidence

### M0 Baseline and content contract

状态：Completed，2026-08-22。

产物：

- `m0-disposition.md`：54/54 文档已分配处置。
- `target-lessons.md`：22/22 目标 lesson 已定义单一学习结果。
- `content-templates.md`：四类正文模板和 quiz contract 已固定。
- `acceptance-samples.md`：三个 M1 试点的正反验收样本已固定。

验证：

- disposition 集合与 `find n2/knowledge -name '*.md'` 完全一致。
- disposition 计数：retain-and-rewrite 4、replace 22、remove-after-cutover 28。
- target lesson 计数：Grammar 10、Moji-goi 8、Keigo 4。
- 全仓 Markdown 链接：0 断链。
- `git diff --check`：通过。

### M1 Learning template and pilots

状态：Completed，2026-08-22。

Review 文件：

- `n2/knowledge/grammar/01-time-phase-state.md`
- `n2/knowledge/moji-goi/04-semantic-contrasts.md`
- `n2/knowledge/keigo/03-speech-acts.md`

发现与修正：

- Grammar：`～一方だ` 的原正面例句虽能解释，但不足以稳定显示单向趋势，已换成 `オンラインで手続きできるサービスは増える一方だ`。
- Moji-goi：将 `きっかけ` 的弱搭配替换为稳定的 `きっかけを作る`，并用同一事件中的不同因果位置验证四词边界。
- Keigo：请求、许可和拒绝逐项标记动作主体；保留 `～てください` 的语法成立性，只说明直接程度。

模板结论：批准扩展。三个试点均可脱离来源、ID 和旧 index 独立学习；没有退化为一条一记录的字段表。

### M2 Grammar rebuild

状态：Completed，2026-08-22。

产物：

- 10/10 目标 lesson 和一个单一 Grammar index。
- 每课恰有一个 `本课小结`、一个课末 `小测` 和一个 `答案`；每个 learning unit 以 `> 小结：` 开始。

全量 review：

- 所有纳入表达已逐课核对接续、前后项关系、例句和限制。
- `ことなく` 明确为 `V辞书形 + ことなく`，并保留自然形式 `休むことなく`。
- `～上で` 拆为 `Vた上で`、`V辞书形上で` 和 `Nの上では` 三种时间／视角结构。
- `わけ` 系分别进入结论、不可能、社会约束和部分否定课程；`次第` 系分别进入立即行动、取决于变量和正式说明课程。
- 复核中另修正 `品質も良い` 为 `品質が良い`，并把 `～に越したことはない` 的接续写为明确词类。

参考核验：

- [日本国际交流基金会「教科書を作ろう」文法索引](https://www.kyozai.jpf.go.jp/kyozai/grammar/text/kanalist/ja/render.do)
- [日本国际交流基金会「～上で」文法说明](https://www.kyozai.jpf.go.jp/kyozai/material/BMA00061/ja/render.do)
- [日本国际交流基金会「ごみの減量化」中的 `～つつある`](https://www.kyozai.jpf.go.jp/kyozai/material/DCH00004/ja/render.do)

### M3 Moji-goi rebuild

状态：Completed，2026-08-22。

产物：8/8 目标 lesson 和一个单一 Moji-goi index。

全量 review：

- 读音课把促音、连浊和长音限定为验证线索，不写成无例外规则。
- 构词课只保留稳定语素贡献；复合动词同时说明动作阶段、方向和已词汇化整体义。
- 近义词、自动词／他动词、助词、固定搭配和语域逐组核验。
- review 中修正 `予想以外` 例句为真正体现范围排除的 `選択肢以外`，补足 `対照する` 的两个结果对象，并把 `制度の問題点を見直す` 改为自然的 `制度そのものを見直す`。
- `コンセント`、`マンション`、`クレーム`、`テンション`、`カンニング`、`オルガン` 和 `スマート` 均按日语实际搭配说明；旧错读 `目下（めした）` 没有进入新课程。

参考核验：

- [コトバンク「原因」](https://kotobank.jp/word/%E5%8E%9F%E5%9B%A0-491406)、[「理由」](https://kotobank.jp/word/%E7%90%86%E7%94%B1-149483)、[「要因」](https://kotobank.jp/word/%E8%A6%81%E5%9B%A0-652736)、[「きっかけ」](https://kotobank.jp/word/%E5%88%87%E6%8E%9B-2027888)
- [日本国际交流基金会拟声拟态词教材](https://www.kyozai.jpf.go.jp/kyozai/movie/hikidasu/ja/render.do)
- [コトバンク「コンセント」](https://kotobank.jp/word/%E3%81%93%E3%82%93%E3%81%9B%E3%82%93%E3%81%A8-3152275)、[「クレーム」](https://kotobank.jp/word/%E3%81%8F%E3%82%8C%E3%83%BC%E3%83%A0-3150260)、[「テンション」](https://kotobank.jp/word/%E3%81%A6%E3%82%93%E3%81%97%E3%82%87%E3%83%B3-3214821)

### M4 Keigo rebuild

状态：Completed，2026-08-22。

产物：4/4 目标 lesson 和一个单一 Keigo index；电话、预约、接待和职场各有完整短对话。

全量 review：

- 每个主要表达都能回答动作主体、对话对象、内外关系和交际目的。
- review 中把电话询问从含义不够准确的 `お電話番号を確認させていただけますか` 改为 `お電話番号を伺ってもよろしいでしょうか`。
- 特殊动词表将 `行く・来る` 与 `いる` 分行，避免把 `伺う／参る／おる` 当作同一动作的自由替换。
- `～てください`、`了解しました` 等形式不再被判为绝对错误，只按关系与负担说明直接程度。

参考核验：

- [文化厅《敬語の指針》](https://www.bunka.go.jp/seisaku/bunkashingikai/kokugo/hokoku/pdf/keigo_tosin.pdf)
- [文化厅「敬語のTPO～依頼の仕方～」](https://www.bunka.go.jp/seisaku/kokugo_nihongo/kokugo_shisaku/keigo/chapter3/detail.html)
- [日本国际交流基金会「謙譲の意味を持つ動詞」](https://www.kyozai.jpf.go.jp/kyozai/material/BMA00090/ja/render.do)

### M5 Cutover and final validation

状态：Completed，2026-08-22。

结构结果：

- `n2/knowledge/` 现有 26 份 Markdown：1 个根 README、3 个领域 index、22 个 lesson。
- 基线 54 份旧文档中，4 个入口完成原位重写，其余 50 份旧正文和生成视图全部移除。
- `grammar/full/**`、`grammar/drills/**`、`moji-goi/n2-full/**`、`moji-goi/word-formation/**` 和 `review-loop.md` 没有残留 Markdown。
- `n2/README.md`、`n2/dashboard.md`、`n2/exam/mock-tests.md` 和 `n2/exam/error-log.md` 已去除旧入口和旧完成声明。
- `shared/tools/scripts/build_n2_learning_completion.py` 已从 1,594 行生成器改为只读合同检查；对应测试从生成数量改为课程合同和高风险回归。

最终命令：

```text
python3 -m unittest discover shared/tools/tests
.....
Ran 5 tests ... OK

python3 shared/tools/scripts/build_n2_learning_completion.py --check
N2 Knowledge contract check passed: 22 lessons, 3 indexes, no legacy pages

全仓 Markdown link check
0 broken links

Knowledge forbidden-noise check
0 matches

find n2/knowledge -type f -name '*.md' | wc -l
26

git diff --check
passed
```

内部迁移检查：

- [M5 内部迁移检查](./m5-learning-validation.md) 使用 12 个未复用正文例句的题目。
- 12/12 均能由接续、时间关系、搭配、语义角色或人物方向推出，不依赖来源与考试标签。
- 该结果只证明内容内部可推出，不证明课末小测质量或独立学习者可用性。
- `.obsidian/workspace.json` 在实施前已存在用户修改，本计划未编辑或纳入结构重构。

### 2026-08-25 Post-review corrective pass

后续 review 发现：

- Grammar 多课和 Moji-goi 复合动词课的小测直接写出“反复倾向、轻微状态、程度、目的、持续、完成”等目标功能。
- `n2/knowledge/README.md` 仍向学习者解释来源、状态、数据路径和错题流程不属于正文，治理边界本身泄漏进了学习入口。
- 旧 completion generator 退役后，`formation-families.csv`、`word-formation-overrides.csv` 和 `n2/progress/vocab-recall.csv` 已无消费者，但正式数据 README 仍把它们描述为活动合同。
- 2026-08-22 的同一 agent 12/12 自评没有发现以上问题，不能作为独立学习验证证据。

修正：

- 全量重审 22 课课末小测；把中文功能标签改为日语接续、搭配、人物关系和上下文线索。
- 合同检查加入已知泄题语句的回归门禁。
- Knowledge 根入口只保留学习目标、三条主线和使用顺序。
- 删除三个失去消费者的数据文件，并同步清理正式数据 README 及其生成代码中的旧合同。
- 将 `m5-learning-validation.md` 降级为内部迁移检查，明确不证明独立学习者可用性。

验证结果：

```text
python3 -m unittest discover shared/tools/tests
Ran 6 tests ... OK

python3 shared/tools/scripts/build_n2_learning_completion.py --check
N2 Knowledge contract check passed: 22 lessons, 3 indexes, no legacy pages or route data

python3 -m unittest discover shared/vocab/tests
Ran 115 tests ... OK

python3 shared/vocab/scripts/build_vocab.py --check
passed

全仓 Markdown link check
0 broken links

Knowledge forbidden-noise check
0 matches

Quiz target-label leakage check
0 matches

Active dead-contract reference check
0 matches

git diff --check
passed
```

## Residual Risks

- 当前社区语法与正式词库中已经存在错误信息，不能把它们当作唯一语言事实来源。
- N2 没有官方发布的穷尽式语法和词汇清单，因此“候选全覆盖”不能成为完成定义。
- 自动检查可以拦截结构噪音和断链，但无法证明日语自然、语义边界准确或练习有效；这些项目必须保留人工 review。
- 内容迁移和 corrective review 仍由同一实施 agent 执行；独立学习者对理解成本和遗忘点的反馈尚未形成，本计划不宣称已经完成这类验证。
