# AGENTS 工作流指南

这是轻量内容项目，不要把它当成重型软件工程仓库处理。项目不启用额外治理 Skill，依赖全局合同和本文件的内容边界。

## Git 工作流

- 本仓库固定在 `main` 分支上直接修改、提交和 push；不要新建、切换或要求使用 `codex/*` 等临时工作分支。
- 处理未提交内容前先确认 `git status`，但不要把简单内容修改升级成 PR/分支流程。
- `.obsidian/**` 属于本地工作区状态；除非用户明确要求，不要把它纳入结构重构或内容修改。

## 默认入口

- 项目展示名是 **Nihongo Compass**。
- 当前主线是 `n2/`：2026 年 12 月 JLPT N2 备考体系。
- N3 已完成并归档到 `n3/`；除非用户明确要求查旧资料，不要把归档内容当成当前主线继续扩写。
- 先判断用户请求属于内容编辑、学习路线调整、词汇数据维护、脚本修复还是验证。不要在普通内容问题上触发 debugging、TDD、前端设计或多 agent 流程。
- 内容修改优先保持当前 N2 主线结构：`n2/plan.md`、`n2/dashboard.md`、`n2/knowledge/**`、`n2/exam/**`。
- 词汇源数据在 `shared/vocab/data/**`；生成产物在 `shared/vocab/generated/**`。不要手改生成产物来绕过数据或脚本问题。
- 社区来源在 `shared/community/data/**`，只作为候选和元数据；正式词库仍以 `shared/vocab/data/**` 为准。

## 能力边界

- 不假定历史治理文档或磁盘里出现过的 Skill 仍然可用；只使用当前会话实际暴露且与任务明确匹配的最小能力集合。
- 普通内容编辑、改错、补例句和表格维护直接完成，不升级成 brainstorming、TDD、前端、E2E、PR review 或多 Agent 流程。
- 只有真实脚本错误、测试失败、生成异常或用户明确要求排障时，才进入系统化诊断。

## 内容规则

- 面向中文学习者解释 N2/N3/N4/N5 内容，中文说明要直接、可复习，不写泛泛励志话。
- 日语例句保留日文、假名/读音和中文含义的学习价值；不要为了压缩而删掉关键接续、语气或易错点。
- 语法内容优先讲接续、语义边界、常见误用和考试识别信号。
- 词汇内容优先保持等级、读音、中文释义、词性、活用类型、场景和语义分组一致。
- 遇到可疑释义，不要凭空定稿；先标记或补进 `shared/vocab/data/manual-meanings.csv` 或相关审计表，再重新生成。

## 词汇生成与验证

- 修改 `shared/vocab/scripts/**`、`shared/vocab/data/**` 或词汇生成规则后，运行：

```bash
python3 -m unittest discover shared/vocab/tests
python3 shared/vocab/scripts/build_vocab.py --check
```

- 修改社区元数据脚本或数据后，运行：

```bash
python3 -m unittest discover shared/community/tests
```

- 修改 N2 全量学习页生成工具后，运行：

```bash
python3 -m unittest discover shared/tools/tests
python3 shared/tools/scripts/build_n2_learning_completion.py --check
```

- 只改普通 Markdown 学习笔记时，不强制跑脚本测试；完成前至少检查相关章节链接、标题层级和 checklist 是否一致。
- 使用在线翻译只允许通过显式参数 `python3 shared/vocab/scripts/build_vocab.py --translate-online` 或相关工具的显式参数，不要在未说明的情况下引入网络依赖。
