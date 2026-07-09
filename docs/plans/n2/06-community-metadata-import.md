# N2 第 06 轮：社区元数据导入

## 目标

先导入社区元数据，再决定如何转成 N2 知识体系。不要直接从网页正文写知识页，也不要把新的社区词汇票混入正式词库。

## 实现策略

1. 新增独立社区数据边界：
   ```text
   shared/community/data/
     sources.json
     grammar/
     vocab/
   ```
2. 目标来源固定为三类：
   - Hanabira N2 grammar：语法主元数据源。
   - Hanabira N2 vocab：词汇候选交叉源。
   - Bluskyo N2 vocab cleaned：词形/读音候选交叉源。
3. 新增抓取脚本：
   ```bash
   python3 shared/community/scripts/fetch_community_metadata.py --source all
   python3 shared/community/scripts/fetch_community_metadata.py --check
   ```
4. 数据边界：
   - `shared/community/data/grammar/normalized.csv` 只做英文元数据索引，不生成中文解释。
   - `shared/community/data/vocab/source-votes.csv` 只做社区候选票，不写入 `shared/vocab/data/source-votes.csv`。
   - 不抓 JLPT Sensei 正文、例句、表格。
   - 不修改 `shared/vocab/scripts/build_vocab.py`、`shared/vocab/data/jlpt-n2-n3-n4-n5.csv` 或 `shared/vocab/generated/**`。

## 验证策略

```bash
python3 shared/community/scripts/fetch_community_metadata.py --check
python3 -m unittest shared/community/tests/test_community_metadata.py
git diff --check
```

如果后续把社区元数据转入正式词库，再单独运行完整词汇生成检查。

## 通过标准

- `sources.json` 记录每个来源的 repo、path、license、blob sha 和用途边界。
- Hanabira grammar raw 是 JSON list，约 191 条，并生成同数量 normalized CSV。
- Hanabira vocab raw 是 JSON list，约 1835 条。
- Bluskyo vocab raw 是 `Kanji,Reading` CSV，约 1846 条。
- 社区 `source-votes.csv` 无空 expression/reading。
- 正式 `shared/vocab/data/source-votes.csv` 不出现 Hanabira/Bluskyo 社区 source id。

## Checklist

- [x] 已新增社区元数据抓取脚本。
- [x] 已抓取 Hanabira N2 grammar raw。
- [x] 已生成 N2 grammar normalized CSV。
- [x] 已抓取 Hanabira N2 vocab raw。
- [x] 已抓取 Bluskyo N2 vocab cleaned CSV。
- [x] 已生成社区 vocab source votes。
- [x] 已通过本轮验证命令。

## 执行记录

- 已新增 `shared/community/scripts/fetch_community_metadata.py`，通过 GitHub contents API 抓取，带固定 User-Agent。
- 已新增 `shared/community/data/sources.json`，记录 3 个来源的 license、blob sha 和用途边界。
- 已落库 Hanabira N2 grammar：191 条 raw，191 条 normalized。
- 已落库 Hanabira N2 vocab：1835 条 raw。
- 已落库 Bluskyo N2 vocab cleaned：1846 条 raw。
- 已生成社区 vocab source votes：3678 条。
- 本轮没有修改正式词库生成脚本、正式词表 CSV 或 `shared/vocab/generated/**`。

验证结果：

```bash
python3 shared/community/scripts/fetch_community_metadata.py --check
# community metadata check passed

python3 -m unittest shared/community/tests/test_community_metadata.py
# Ran 5 tests
# OK

git diff --check
# OK
```
