# N2 第 02 轮：知识体系

## 目标

建立 N2 的长期知识结构。主干只放真正的知识体系：文字词汇、语法、敬语。阅读和听力不放在这里，它们是考试执行层。

## 实现策略

1. 创建知识目录：
   ```text
   n2/knowledge/
     moji-goi/
     grammar/
     keigo/
   ```
2. `n2/knowledge/moji-goi/` 承载文字和词汇体系：
   - 汉字读音和音训陷阱。
   - 熟语和构词。
   - 抽象词、书面词、评价词。
   - 搭配、近义词、反义词和语域。
3. `n2/knowledge/grammar/` 承载 N2 语法体系：
   - N3 桥接，只补影响 N2 的基础。
   - 句子结构、形式名词、书面表达。
   - 条件让步、原因结果、评价判断、程度限定。
   - 语序题拆块和文法题限时判断卡。
4. `n2/knowledge/keigo/` 承载敬语和待遇表达：
   - 尊敬语、谦让语、丁宁语分层。
   - 动作主体和内外关系。
   - 职场、服务、电话、邮件固定表达。
5. 每个知识目录都必须有 `index.md`，且每个 index 说明：
   - 本目录解决什么问题。
   - 学习顺序。
   - 错题回流路径。
   - 和 `n2/exam/` 的关系。

## 验证策略

```bash
find knowledge -maxdepth 2 -type f | sort
rg -n "文字|語彙|文法|敬語|待遇|错题|exam" knowledge
```

Markdown 链接检查同第 01 轮。

## 通过标准

- `n2/knowledge/` 只包含知识体系，不混入模拟考试记录。
- 文字词汇、语法、敬语三条主线都有入口。
- N3 地基只作为桥接，不重新铺成主线。
- 阅读和听力只被引用为应用场景，不作为知识目录一级主干。

## Checklist

- [x] 已创建 `n2/knowledge/moji-goi/`。
- [x] 已创建 `n2/knowledge/grammar/`。
- [x] 已创建 `n2/knowledge/keigo/`。
- [x] 三个目录都有 `index.md`。
- [x] 已明确知识层和考试层边界。

## 执行记录

- 已创建 `n2/knowledge/moji-goi/index.md`，定义文字词汇、构词、抽象词、搭配和生成词表边界。
- 已创建 `n2/knowledge/grammar/index.md`，定义 N2 文法主线和考场动作。
- 已创建 `n2/knowledge/grammar/n3-bridge.md`，只保留影响 N2 的 N3 地基。
- 已创建 `n2/knowledge/keigo/index.md`，定义敬语主体、内外关系和场景表达。
