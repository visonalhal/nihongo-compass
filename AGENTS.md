# AGENTS 工作流指南

治理 profile：`nihongo-content`。这是轻量内容项目，不要把它当成重型软件工程仓库处理。

## Git 工作流

- 本仓库固定在 `main` 分支上直接修改、提交和 push；不要新建、切换或要求使用 `codex/*` 等临时工作分支。
- 处理未提交内容前先确认 `git status`，但不要把简单内容修改升级成 PR/分支流程。

## 默认入口

- 本仓库当前主线是 2026 年 12 月 JLPT N2 备考体系，主产物是 N2 学习笔记、N2/N3/N4/N5 词汇数据和生成后的 Markdown 词表。
- N3 已完成并归档到 `archive/n3-2026-07/`；除非用户明确要求查旧资料，不要把归档内容当成当前主线继续扩写。
- 先判断用户请求属于内容编辑、学习路线调整、词汇数据维护、脚本修复还是验证。不要在普通内容问题上触发 debugging、TDD、前端设计或多 agent 流程。
- 内容修改优先保持当前 N2 主线结构：`00-plan.md`、`01-dashboard.md`、`knowledge/**`、`exam/**`。
- 词汇源数据在 `data/vocab/**`；生成产物在 `vocab/**` 和 `vocab/kanji.md`。不要手改生成产物来绕过数据或脚本问题。

## Skills 边界

- 默认可用：`intent-routing`、`brainstorming-lite`、`verification-before-completion-lite`。
- `brainstorming-lite` 只在学习路线、章节结构或内容取舍不清时使用；简单改错、补例句、改表格直接做。
- `testing-quality` 已废弃，不要使用。
- 不使用 `build-web-apps`、原始 Superpowers workflow、前端设计、E2E、Playwright、PR review 流程，除非用户明确把任务改成对应工程任务。
- 只有脚本报错、测试失败、生成结果明显不符合预期，或用户明确要求排障时，才使用 `systematic-debugging-lite`。

## 内容规则

- 面向中文学习者解释 N2/N3/N4/N5 内容，中文说明要直接、可复习，不写泛泛励志话。
- 日语例句保留日文、假名/读音和中文含义的学习价值；不要为了压缩而删掉关键接续、语气或易错点。
- 语法内容优先讲接续、语义边界、常见误用和考试识别信号。
- 词汇内容优先保持等级、读音、中文释义、词性、活用类型、场景和语义分组一致。
- 遇到可疑释义，不要凭空定稿；先标记或补进 `data/vocab/zh-overrides.csv`，再重新生成。

## 词汇生成与验证

- 修改 `scripts/build_vocab.py`、`data/vocab/**` 或词汇生成规则后，运行：

```bash
python3 -m unittest tests/test_build_vocab.py
python3 scripts/build_vocab.py --check
```

- 只改普通 Markdown 学习笔记时，不强制跑脚本测试；完成前至少检查相关章节链接、标题层级和 Checklist 是否一致。
- 使用在线翻译只允许通过显式参数 `python3 scripts/build_vocab.py --translate-online`，不要在未说明的情况下引入网络依赖。
