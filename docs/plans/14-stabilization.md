# 第 14 轮：稳定提交

## 目标

把整改结果固定到 `main`。这是收尾，不是继续扩展范围。

## 实现策略

1. 查看工作区：
   ```bash
   git status --short --branch
   git diff --stat
   ```
2. 跑最终验证：
   ```bash
   python3 -m unittest
   python3 scripts/build_vocab.py --check
   ```
3. 检查 README、roadmap、checklist 是否描述新结构。
4. 确认没有手改生成产物绕过源数据。
5. 提交：
   ```bash
   git add .
   git commit -m "Rework N3 study data and learning pipeline"
   git push
   ```

## 验证策略

提交前：

```bash
git status --short
python3 -m unittest
python3 scripts/build_vocab.py --check
```

提交后：

```bash
git status --short --branch
```

## 通过标准

- 工作区只有预期改动。
- 自动验证通过。
- README 和路线图能解释新结构。
- commit 成功。
- push 成功。

## 执行记录

### 工作区检查

- `git status --short --branch`
  - 结果：当前在 `main...origin/main`。
  - 改动性质：预期内的大迁移，包含语法章节迁移、词汇查表路径迁移、生成脚本模块化、数据侧车表、计划文档和测试分层。
- `git diff --stat`
  - 结果：63 个已跟踪文件发生变更，另有新目录和新数据文件待纳入版本控制。
  - 结论：改动范围符合 00-14 轮整改，不是孤立小修。

### 最终验证

- `python3 -m unittest`
  - 结果：通过。
  - 覆盖：98 个测试，耗时 107.042s。
- `python3 scripts/build_vocab.py --check`
  - 结果：通过。
  - 生成规模：3524 个唯一词条。
  - 等级分布：N5 718、N4 666、N3 2140。
- Markdown 链接检查：
  - 结果：缺失链接 0。
- 主学习文档旧路径残留检查：
  - `05-grammar*`、`vocab/by-pos`、`vocab/study/README` 在主入口文档中无残留。
- `git diff --check`
  - 结果：通过。

### 文档检查

- `README.md` 已指向 `grammar/index.md`、`grammar/01-foundation.md` 到 `grammar/09-index-drills.md`。
- `00-roadmap.md` 已指向 `grammar/01` 到 `grammar/09`，不再使用旧 `05.1` 到 `05.9` 路径说法。
- `01-checklist.md` 已使用新语法路径、阅读听力题型和错题回流入口。
- `vocab/index.md` 已区分主背诵、全量总表、按词性查表和专项复盘。
- `data/vocab/README.md` 已解释 source evidence、manual meanings、review status、mnemonics、taxonomy 等数据边界。

## Checklist

- [x] 已查看 `git diff --stat`。
- [x] 已确认无无关改动。
- [x] 已跑全量 unittest。
- [x] 已跑 `build_vocab.py --check`。
- [x] 已检查 README。
- [x] 已检查 roadmap。
- [x] 已检查 checklist。
- [x] 已确认生成产物来自脚本。
- [x] 已 commit。
- [x] 已 push。
