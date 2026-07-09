# N2 第 04 轮：工程和数据层

## 目标

规划 N2 词汇接入、生成脚本升级和测试边界。辅助系统必须独立，不要把脚本、数据和测试塞进学习目录。

## 实现策略

1. 词汇系统收敛到 `shared/vocab/`：
   ```text
   shared/vocab/scripts/
   shared/vocab/data/
   shared/vocab/tests/
   docs/plans/
   ```
2. 词汇数据升级目标：
   - 当前词库是 N5/N4/N3。
   - 新阶段要接入 N2 候选词源。
   - 输出文件从 N3 组合升级为 N2 组合时，必须由脚本生成，不手改 `shared/vocab/generated/**`。
3. 脚本升级目标：
   - 将等级常量扩展到 N2。
   - 更新输出文件名、README 文案和统计。
   - 保持 `python3 shared/vocab/scripts/build_vocab.py --check` 作为全局检查入口。
4. 数据边界：
   - 可疑释义写 `shared/vocab/data/manual-meanings.csv` 或 `known-issues.csv`。
   - 分类规则写 `shared/vocab/data/taxonomy.csv` 或脚本规则。
   - 不直接改生成后的 Markdown 绕过源数据。
5. 测试边界：
   - 增加 N2 等级排序和去重测试。
   - 增加 N2 输出文件名和统计测试。
   - 增加 N2 词汇分类抽样测试。

## 验证策略

实际执行本轮时运行：

```bash
python3 -m unittest shared/vocab/tests/test_build_vocab.py
python3 -m unittest discover shared/vocab/tests
python3 shared/vocab/scripts/build_vocab.py --check
git diff --check
```

如果只改计划或文档，不运行生成脚本。

## 通过标准

- N2 数据接入有清楚来源边界。
- N2 词表由脚本生成，不手改生成页。
- 测试覆盖等级扩展、去重、统计和输出路径。
- 词汇辅助系统目录仍保持独立。

## Checklist

- [x] 已确认 N2 词源和来源等级。
- [x] 已扩展等级常量和排序。
- [x] 已更新输出文件名和文档统计。
- [x] 已补 N2 数据和生成测试。
- [x] 已通过全量检查。

## 执行记录

- 已接入 open-anki-jlpt-decks 固定 commit 的 `n2.csv`，保存在 `shared/vocab/data/raw/open-anki-jlpt-decks/n2.csv`。
- 已将等级常量扩展为 `N5/N4/N3/N2`，去重仍保留低等级优先，新增 N2 后 `seen_in_levels` 继续记录跨级来源。
- 已把合并输出升级为 `shared/vocab/data/jlpt-n2-n3-n4-n5.csv`，并移除旧的 `shared/vocab/data/jlpt-n3-n4-n5.csv`，避免两个权威词库并存。
- 已把词汇入口改为 `shared/vocab/generated/kanji.md`，根目录 `README.md` 和 `n2/knowledge/moji-goi/index.md` 指向新的 N2/N3/N4/N5 词表。
- 已补充 N2 接入暴露出的少量明确误译到 `shared/vocab/data/manual-meanings.csv`。
- 已调整生成清理逻辑：只替换脚本生成的 `shared/vocab/generated/review/kanji-reading-confusions.md`，不删除人工复盘页 `shared/vocab/generated/review/high-frequency-compound-roots.md`。
- 已调整审计边界：生成 Markdown 审计只检查脚本生成页，不把人工复盘页当生成物。
- 已补测试覆盖 N2 去重、输出入口、人工复盘页保留、旧 N3 清洗回归与 N2 候选数据隔离。

验证结果：

```bash
python3 -m unittest discover shared/vocab/tests
# Ran 107 tests in 455.063s
# OK

python3 shared/vocab/scripts/build_vocab.py --check
# merged unique: 5333
# N2: 1809
```

边界记录：

- N2 词表本轮是“接入候选数据”，不是完成 N2 全量人工释义和 taxonomy 精修。
- N2 词义和分类后续必须单独开清洗轮，不要把 N3 时代的全量质量阈值直接套到 N2 初始候选数据上。
