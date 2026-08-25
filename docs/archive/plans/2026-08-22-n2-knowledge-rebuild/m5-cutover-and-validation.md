# M5 切换与最终验收

## Goal

把三个已验收领域切换为唯一 Knowledge 入口，移除旧噪音和再生成路径，并用自动检查、人工语言 review 和学习任务验证完成边界。

## Non-Goals

- 不在收尾阶段继续扩充新主题。
- 不为了保留历史而在 `n2/knowledge/` 建 archive 副本。
- 不把计划完成等同于 N2 备考完成。
- 不用一次脚本绿灯替代语言质量验收。

## Scope

- `n2/knowledge/README.md`
- grammar、moji-goi、keigo 三个 index 和已验收 lesson
- 直接引用旧 Knowledge 路径的 `README.md`、`n2/plan.md`、`n2/dashboard.md` 等入口
- 会重新生成旧 Knowledge 页的 `shared/tools/**` 脚本和测试
- 本计划的 README、milestone、decisions、evidence 和 `docs/plans/README.md`

## Checklist

- [x] 根 Knowledge README 只说明学习目标、三领域和学习顺序。
- [x] 三个领域 index 只链接已验收 lesson。
- [x] 删除或停止生成 `grammar/full/**`。
- [x] 删除独立 `grammar/drills/**`，将有效题目改写进课末小测。
- [x] 删除 grammar 去向/reference 索引。
- [x] 删除 `moji-goi/n2-full/**`、vocab intake 和 route index。
- [x] 删除 `n2/knowledge/review-loop.md`。
- [x] 删除或改写其他不再属于目标信息架构的旧页面。
- [x] 修复所有指向旧路径的当前入口链接。
- [x] 如旧 completion generator 会重新生成废弃页面，删除对应输出职责并更新测试。
- [x] 执行 forbidden-noise、标题结构、断链和 whitespace 检查。
- [x] 完成 grammar、moji-goi、keigo 最终人工 review。
- [x] 用未出现于正文的题目完成一次跨领域内部迁移检查。
- [x] 将最终验证结果和剩余风险写入 `evidence.md`。
- [x] 回写当前入口后，再把 plan 状态更新为 completed 并迁入历史计划位置。

## Acceptance Criteria

### Single learning path

- `n2/knowledge/README.md` 是唯一根入口。
- grammar、moji-goi、keigo 各只有一个 index 和一套 lesson，不存在 core/full/reference/generated 平行入口。
- 旧页面名称不再出现在当前入口或学习页链接中。

### Noise-free content

- 所有正文 lesson 的 forbidden-noise 检索为零。
- Knowledge 中不存在来源表、状态表、route table、错题回流、复测协议和全量数据视图。
- 每课只出现一组小测和答案；不存在 per-card quiz。

### Language quality

- Grammar 高风险项 100% review，其余纳入项完成全量 review。
- Moji-goi 的读音、词义、搭配、外来语和例句完成全量 review；高风险旧错误没有复现。
- Keigo 的人物关系、形式方向和礼貌判断完成全量 review。
- 最终交叉抽检未发现阻断性错误；发现任一基础接续、读音、核心义或敬语方向错误时，M5 不得完成。

### Transfer check and learning boundary

- 使用未复用正文原句的跨领域题目检查内容能否迁移。
- Grammar 能根据语境选择形式并解释决定性差异。
- Moji-goi 能根据搭配或语境区分同组词。
- Keigo 能根据人物关系选择表达并说明理由。
- 内部检查不得冒充独立学习者验证；后续 review 发现的真实错误必须回写证据。

### Repository validation

- 所有 Markdown 内部链接存在。
- `git diff --check` 通过。
- 受影响脚本和数据的对应测试与 `--check` 命令通过。
- `.obsidian/**` 没有被纳入变更。

## Validation

结构与噪音：

```bash
find n2/knowledge -type f -name '*.md' | sort
if rg -n '来源：|状态：|priority|考试信号：|听力信号：|错题回流：|^- 回流：|hanabira-n2-|shared/(community|vocab)/' \
  n2/knowledge -g '*.md'; then exit 1; fi
rg -n '^## 本课小结$|^> 小结：|^## 小测$|^## 答案$' n2/knowledge -g '*.md'
git diff --check
```

Markdown links：

```bash
python3 - <<'PY'
import re
from pathlib import Path

missing = []
for path in Path('.').rglob('*.md'):
    if '.git' in path.parts:
        continue
    text = path.read_text(encoding='utf-8')
    for match in re.finditer(r'\[[^\]]+\]\(([^)#]+\.md)(?:#[^)]+)?\)', text):
        target = (path.parent / match.group(1)).resolve()
        if not target.exists():
            missing.append((str(path), match.group(1)))
for item in missing:
    print(item)
raise SystemExit(1 if missing else 0)
PY
```

如果修改 N2 全量学习页生成工具：

```bash
python3 -m unittest discover shared/tools/tests
python3 shared/tools/scripts/build_n2_learning_completion.py --check
```

如果修改正式词汇数据或生成规则：

```bash
python3 -m unittest discover shared/vocab/tests
python3 shared/vocab/scripts/build_vocab.py --check
```

如果修改社区元数据：

```bash
python3 -m unittest discover shared/community/tests
```

## Failure Signals

- 为修复断链而保留已经废弃的平行入口。
- 自动检查为绿，但人工抽检仍发现基础语言错误。
- 旧生成脚本可以重新生成 full、n2-full 或 route pages。
- 将旧页面复制到 Knowledge 内的 archive，导致学习入口继续可见。
- 计划标记完成，但 current README、dashboard 或 index 仍声明旧“全量完成”状态。

## Result

Completed，2026-08-22。

- Knowledge 已切换为 1 个根入口、3 个领域 index 和 22 个 lesson。
- 50 份旧正文、full、drills、n2-full、route 和 review-loop 页面已移除，没有在 Knowledge 内保留 archive 副本。
- 旧 completion generator 已改为只读合同检查，不再生成旧页面。
- 自动检查、全仓 Markdown 断链、forbidden noise 和 whitespace 均通过；内部迁移检查与 2026-08-25 corrective review 见 [evidence](./evidence.md)。
