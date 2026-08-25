# 06 Keigo Buildout：敬语和待遇表达体系

## Objective

单独建立 N2 敬语和待遇表达体系，让学习者能判断动作主体、内外关系、礼貌层级和服务场景，而不是背零散固定句。

## Non-Goals

- 不从 Hanabira N2 grammar 里硬抽敬语体系。
- 不把普通丁宁语全部归为敬语重点。
- 不写成只有尊敬语/谦让语表格。

## Scope

更新或新增：

- `n2/knowledge/keigo/01-subject-map.md`
- `n2/knowledge/keigo/02-service-templates.md`
- `n2/knowledge/keigo/03-respect-humble-forms.md`
- `n2/knowledge/keigo/04-workplace-listening.md`

敬语学习条目最少包含：

```text
场景：
动作主体：
受益/受影响对象：
形式：
不能这样说：
考试信号：
听力信号：
回流：
```

## Acceptance Criteria

- 覆盖尊敬语、谦让语 I、谦让语 II、丁宁语、美化语。
- 至少 30 个主体判断样本。
- 至少 30 个服务/职场模板。
- 至少 20 个听力场景信号。
- 每个模板都能说明“谁做动作、对谁说、为什么用这个礼貌层级”。
- 和 `n2/exam/listening.md`、`n2/exam/error-log.md` 有明确回流关系。

## Validation

```bash
find n2/knowledge/keigo -maxdepth 1 -type f | sort
rg -n "动作主体|内外|尊敬|谦让|丁宁|美化语|听力信号|n2/exam/listening|n2/exam/error-log" n2/knowledge/keigo
git diff --check
```

人工抽检：

- 抽 10 个敬语模板。
- 每个模板必须能回答“谁的动作”“向谁说”“为什么不是另一个形式”。

## Failure Signals

- 只列形式，不判断主体。
- 尊敬语和谦让语解释反了。
- 服务听力表达没有归入场景。
- 模板无法回流错题。

## Result

MVP Validated。

已建立 `n2/knowledge/keigo/` 的四个核心页面：

- `01-subject-map.md`：30 个主体和内外关系判断样本。
- `02-service-templates.md`：30 个服务/职场模板。
- `03-respect-humble-forms.md`：覆盖尊敬语、謙譲語 I、謙譲語 II、丁宁语、美化语。
- `04-workplace-listening.md`：20 个职场听力信号。

验收重点不是形式数量，而是每个模板都能说明动作主体、受影响对象、礼貌层级和错题回流。敬语没有从 Hanabira 普通语法里硬凑，而是单独作为待遇表达体系建设。
