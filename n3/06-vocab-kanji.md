# N3/N4/N5 词汇和汉字：统一入口

结论：这里不是官方词表。JLPT 新版考试不公布完整词汇范围，本仓库使用开源 CSV 做本地备考词库。主背诵路径已经融合为一个词库，等级只作为难度参考保留在表格里。

## 1. 本地词库统计

- 合并去重后：3524 词。
- N5: 718 词。
- N4: 666 词。
- N3: 2140 词。
- 数据源：`shared/vocab/data/raw/open-anki-jlpt-decks/*.csv`。
- 合并结果：`shared/vocab/data/jlpt-n3-n4-n5.csv`。
- 学习页只显示中文释义；可疑释义会显示为 `待补中文`。
- CSV 内部保留英文源释义，`needs_review=yes` 表示需要后续校对。
- 任何错词例子都视为同类问题样本：修生成规则、覆盖表和测试，不手改单个 Markdown。

## 2. 入口

| 学习页 | 用途 |
|---|---|
| [词表总入口](../shared/vocab/generated/index.md) | 从这里进入主题词表、总表、词性和专项复盘。 |
| [主题词表](../shared/vocab/generated/study/index.md) | 融合 N3/N4/N5 后按主题分页背。 |
| [全量总表](../shared/vocab/generated/all.md) | 3524 词集中查阅，保留等级列。 |
| [按词性查词](../shared/vocab/generated/reference/index.md) | 全量词表按词性和活用类型查。 |
| [动词](../shared/vocab/generated/reference/verbs.md) | 五段、一段、する、来る等活用类型。 |
| [形容词和副词](../shared/vocab/generated/reference/adjectives-adverbs.md) | い形容词、な形容词、副词。 |
| [名词和表达](../shared/vocab/generated/reference/nouns-expressions.md) | 名词、表达和其他非活用词。 |
| [易混汉字和读音专项](../shared/vocab/generated/review/kanji-reading-confusions.md) | 集中处理同音、多读音和近形词。 |

## 3. 主题分布

| 主题 | 数量 |
|---|---|
| 生活/身体/家庭/住所 | 207 |
| 人际/沟通/情绪/态度 | 272 |
| 学校/考试/公司/职场/服务 | 283 |
| 时间/数字/交通/购物/餐饮 | 385 |
| 动作动词 | 719 |
| 性质/状态/形容词/副词 | 378 |
| 阅读抽象词/因果/变化/评价/比较 | 721 |
| 自然/动物/天气/物品 | 403 |
| 方位/数量/助数词 | 156 |

## 4. 少量高频例子

| 场景 | 词汇 | 复习重点 |
|---|---|---|
| 学校 | 授業、講義、課題、提出、休講 | 和听力里的通知、延期、提交一起背 |
| 公司 | 会議、資料、担当、報告、連絡 | 和职场敬语、电话、安排一起背 |
| 交通 | 電車、乗り換え、改札、片道、往復 | 和时间、站台、修正信息一起背 |
| 购物餐饮 | 予約、注文、会計、返品、交換 | 和请求、拒绝、服务表达一起背 |
| 阅读抽象 | 理由、結果、影響、変化、比較 | 和原因、转折、评价、作者态度一起背 |

## 5. 易错点

| 易错点 | 正确做法 |
|---|---|
| 可疑释义别硬背 | 看到 `待补中文` 时先查词典，再补进 `shared/vocab/data/zh-overrides.csv`。 |
| 只看等级 | N3 默认吃掉 N4/N5 地基，要按主题混合复习。 |
| 不背搭配 | 每个错词至少补一个例句或固定搭配。 |
| 自他动词不分 | 回到 `shared/vocab/generated/reference/verbs.md` 和 `03-verbs.md`。 |
| 汉字只记一个读音 | 回到 `shared/vocab/generated/review/kanji-reading-confusions.md` 做专项。 |

## 6. 本章 Checklist

| 检查项 | 完成 |
|---|---|
| 已知道本仓库词库不是官方范围 | [ ] |
| 已能从本页进入主题词表和全量总表 | [ ] |
| 已按主题而不是五十音开始背词 | [ ] |
| 已把词汇错题归因到读音、意思、搭配、场景或词性 | [ ] |
