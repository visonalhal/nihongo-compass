# 第 02 轮：错误标签和审计

## 目标

让同类错误能批量定位，让已知坏词不能通过 `--check`。

## 实现策略

1. 新增 `data/vocab/known-issues.csv`。
2. 字段建议：
   ```csv
   expression,reading,issue_tag,expected,reason,status
   ```
3. 第一批 `issue_tag`：
   - `bad_translation`
   - `pos_error`
   - `domain_error`
   - `group_error`
   - `source_conflict`
   - `render_error`
4. 把已知坏样本写进 `known-issues.csv`。
5. 扩展 `scripts/build_vocab.py --check`：
   - 读取 known issues。
   - 对 `status=open` 的问题，检查当前数据是否仍命中错误。
   - 若错误未修复但未触发失败，`--check` 失败。
6. 扩展查询 CLI：
   ```bash
   python3 scripts/vocab_query.py issue bad_translation
   python3 scripts/vocab_query.py issue pos_error
   ```

## 验证策略

运行：

```bash
python3 scripts/vocab_query.py issue bad_translation
python3 scripts/vocab_query.py issue pos_error
python3 scripts/build_vocab.py --check
python3 -m unittest tests/test_build_vocab.py
```

## 通过标准

- 已知坏样本有明确错误标签。
- 查询 CLI 能按错误标签列出问题。
- `--check` 能读取 known issues。
- 回归坏样本时验证失败。

## 执行记录

执行日期：2026-05-24

新增文件：

- `data/vocab/known-issues.csv`

已实现：

- `scripts/build_vocab.py --check` 读取 known issues。
- `status=resolved` 的 issue 会校验当前字段是否保持修复结果。
- `status=open` 的 issue 在全量 `--check` 中会失败，避免已知错误被安静放过。
- `render_error` 支持检查生成 Markdown 的具体坏行。
- `scripts/vocab_query.py issue <issue_tag>` 支持按错误类型查询。

第一批已登记并修复的样本：

- `居る/いる`：`pos_error`，修正为 `动词 / 一段动词`。
- `散る/ちる`：`bad_translation`，修正为 `散落；凋谢`，并修正为 `五段动词`。
- `映る/うつる`：`bad_translation`，修正为 `映出；反映；拍出来`。
- `沿う/そう`：`bad_translation`，修正为 `沿着；遵循；符合`。
- `検査/けんさ`：`domain_error`，从 `动作动词 / 感知认知` 移到 `学校/考试/公司/职场/服务 / 考试作业`。
- `vocab/study/README.md`：`render_error`，修复重复旧三列表头。

验证结果：

```text
python3 scripts/vocab_query.py issue bad_translation
  matches: 3

python3 scripts/vocab_query.py issue pos_error
  matches: 1

python3 scripts/vocab_query.py issue domain_error
  matches: 1

python3 scripts/vocab_query.py issue render_error
  matches: 1

python3 -m unittest tests/test_vocab_query.py
  Ran 4 tests in 0.017s
  OK

python3 -m unittest tests/test_build_vocab.py
  Ran 80 tests in 104.182s
  OK

python3 scripts/build_vocab.py --check
  passed
  动作动词: 719
  学校/考试/公司/职场/服务: 284
```

## Checklist

- [x] 已新增 `data/vocab/known-issues.csv`。
- [x] 已定义第一批 `issue_tag`。
- [x] 已录入第一批已知坏样本。
- [x] `--check` 已读取 known issues。
- [x] 查询 CLI 支持 `issue` 子命令。
- [x] 已新增相关测试。
- [x] 已运行本轮验证命令。
