# 第 06 轮：测试分层

## 目标

把 90 秒级全量测试拆成快速单元验证和提交前全量回归。高频修错不能每次都等全量测试。

## 实现策略

1. 拆分测试文件：
   ```text
   tests/test_vocab_normalize.py
   tests/test_vocab_classify.py
   tests/test_vocab_audit.py
   tests/test_vocab_render.py
   tests/test_vocab_integration.py
   ```
2. 保留全量测试入口：
   ```bash
   python3 -m unittest
   ```
3. 定义快速验证：
   ```bash
   python3 -m unittest tests/test_vocab_classify.py tests/test_vocab_audit.py
   ```
4. 把大批量 round 测试整理成数据驱动 fixtures。
5. 每类错误保留代表性样本，不堆重复测试。

## 验证策略

运行：

```bash
python3 -m unittest tests/test_vocab_classify.py
python3 -m unittest tests/test_vocab_audit.py
python3 -m unittest
python3 scripts/build_vocab.py --check
```

记录耗时：

```bash
time python3 -m unittest tests/test_vocab_classify.py tests/test_vocab_audit.py
time python3 -m unittest
```

## 通过标准

- 快速测试能覆盖常见修错流程。
- 全量测试仍可运行。
- 测试文件按职责拆分。
- 代表性样本保留，重复堆样本减少。

## 执行记录

执行日期：2026-05-24

新增文件：

- `tests/__init__.py`
- `tests/README.md`
- `tests/test_vocab_normalize.py`
- `tests/test_vocab_classify.py`
- `tests/test_vocab_audit.py`
- `tests/test_vocab_render.py`

已实现：

- 快速分类测试覆盖 `居る`、`散る`、`検査`。
- 快速 normalize 测试覆盖人工释义、review status、issue tags、mnemonic 分离。
- 快速 audit 测试覆盖 known issue 回归检测和 source vote 校验。
- 快速 render 测试覆盖 study index 表头和 meaning/mnemonic 分离。
- `tests/test_build_vocab.py` 暂保留为 integration 全量回归。
- `python3 -m unittest` 现在能发现 `tests/` 下所有测试；此前该命令实际跑 0 个测试，这是错误配置，已用 `tests/__init__.py` 修正。
- `tests/README.md` 定义了快速验证、模块代表性验证和提交前全量回归命令。

耗时记录：

```text
time python3 -m unittest tests/test_vocab_classify.py tests/test_vocab_audit.py
  Ran 5 tests in 0.021s
  0.080s total

time python3 -m unittest
  Ran 95 tests in 111.955s
  1:52.04 total
```

验证结果：

```text
python3 -m unittest tests/test_vocab_classify.py
  Ran 3 tests in 0.001s
  OK

python3 -m unittest tests/test_vocab_audit.py
  Ran 2 tests in 0.022s
  OK

python3 -m unittest tests/test_vocab_normalize.py tests/test_vocab_render.py tests/test_vocab_query.py
  Ran 7 tests in 0.063s
  OK

python3 -m unittest
  Ran 95 tests in 111.955s
  OK

python3 scripts/build_vocab.py --check
  passed
```

## Checklist

- [x] 已拆出 normalize 测试。
- [x] 已拆出 classify 测试。
- [x] 已拆出 audit 测试。
- [x] 已拆出 render 测试。
- [x] 已保留 integration 测试。
- [x] 已定义快速验证命令。
- [x] 已记录快速验证耗时。
- [x] 已记录全量回归耗时。
