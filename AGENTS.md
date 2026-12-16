# AGENTS 工作流指南

这是轻量个人日语备考内容库（**Nihongo Compass**，目标 **2027 年 7 月 JLPT N2**），不要当成重型软件工程仓库处理。

## Git 工作流

- 固定在 `main` 分支直接修改，不建临时工作分支。
- `.obsidian/**` 属于本地工作区状态，除非明确要求，不要修改。

## 目录结构

- 根目录：`README.md`、`syllabus.md`、`plan.md`、`dashboard.md`。
- 学习主线：`grammar/`（00–12）、`moji-goi/`（01–08）、`keigo/`（01–04）。
- 词库系统：`vocab/data/`（源 CSV：`n2-core.csv`、`foundation-n5-n3.csv`）→ `vocab/n2/` 与 `vocab/foundation/`（由 `scripts/build_vocab.py` 生成，勿手改生成页绕过 CSV）。
- 考试执行：`exam/`（阅读、听力、限时、模考、错题本）。
- 维护校验：`scripts/`（`build_vocab.py`、`check_all.py`、`test_compass.py`）。

## 内容规则

- 面向中文学习者，解释直接、好记，不写空泛励志话或企业公文套话。
- 所有日语例句、搭配、小测保持 `汉字(假名)` 注音（片假名不加平假名注音）。
- 语法、词汇优先采用「30 秒速查表 + 易混对决金句卡片 + ❌ 排错红线 + 二选一小测」。

## 校验命令

```bash
python3 scripts/build_vocab.py --check
python3 scripts/check_all.py
python3 -m unittest discover scripts
```
