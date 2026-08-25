# M0 基线与内容合同

## Goal

把当前 Knowledge 的真实问题、目标结构、内容模板、旧文件处置方式和验收样本固定下来，使后续重写不再由生成数量或旧目录惯性驱动。

## Non-Goals

- 不重写正式 Knowledge lesson。
- 不删除旧学习页。
- 不修改词汇数据、生成脚本或测试。
- 不决定每一条社区 grammar candidate 是否属于官方 N2。

## Scope

- `docs/plans/2026-08-22-n2-knowledge-rebuild/**`
- `n2/knowledge/**/*.md` 的只读盘点
- 直接引用 Knowledge 的入口文档只读盘点

## Checklist

- [x] 建立 54 份现有文档的 disposition：`retain-and-rewrite`、`replace`、`remove-after-cutover`。
- [x] 确认目标目录中的每个 lesson 有单一语言学习目的。
- [x] 固定 lesson、grammar unit、vocabulary cluster、keigo scenario 四种写作模板。
- [x] 固定正文 forbidden-noise 检索规则。
- [x] 选定 M1 的三个代表性试点主题。
- [x] 为三个试点各写一份验收样本说明，包含合格和不合格边界。
- [x] 记录所有需要用户确认的开放决策。

## Acceptance Criteria

- 每份当前 Knowledge 文档都有明确处置，不存在“以后再看”的未知状态。
- 每个目标 lesson 都能用一句话回答“学完后能区分或使用什么”。
- 模板只包含语言学习所需字段，没有来源、状态、回流或 per-card quiz。
- 三个试点覆盖三种不同风险：语法接续与语义、词汇词义与搭配、敬语人物关系与语用。
- forbidden-noise gate 可以用明确 `rg` 规则执行，并限定在正文 lesson，避免误扫计划证据。
- `decisions.md` 记录所有改变范围或内容合同的决定。

## Validation

```bash
find n2/knowledge -type f -name '*.md' | sort
find docs/plans/2026-08-22-n2-knowledge-rebuild -maxdepth 1 -type f | sort
rg -n '^## (Goal|Non-Goals|Scope|Checklist|Acceptance Criteria|Validation|Failure Signals|Result)$' \
  docs/plans/2026-08-22-n2-knowledge-rebuild/m*.md
git diff --check
```

人工 review：

- 随机选择 5 份 grammar、5 份 moji-goi、3 份 keigo 旧文档，确认 disposition 与实际问题一致。
- 从目标目录逐项反问：这是否是语言知识，还是来源、数据、项目状态或考试运营。

## Failure Signals

- disposition 只按目录批量决定，没有看内容是否包含可复用知识。
- 模板仍要求每卡来源、考试信号、易混、回流等固定字段。
- 目标目录继续保留 `full`、`reference`、`drills` 或全量词表作为平行入口。
- 试点只选择最容易写的内容，无法暴露接续、词义或语用风险。

## Result

Completed。

- [文档 disposition](./m0-disposition.md) 覆盖基线全部 54 份文档：4 份 retain-and-rewrite、22 份 replace、28 份 remove-after-cutover。
- [目标 lesson](./target-lessons.md) 固定 10 个 grammar、8 个 moji-goi 和 4 个 keigo 学习结果。
- [内容模板](./content-templates.md) 固定 lesson、grammar unit、vocabulary cluster、keigo scenario 和 quiz 合同。
- [验收样本](./acceptance-samples.md) 固定三个试点的合格与不合格边界。
- 当前没有阻断 M1 的开放决策。
