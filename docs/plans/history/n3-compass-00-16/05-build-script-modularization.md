# 第 05 轮：生成脚本模块化

## 目标

拆薄 `scripts/build_vocab.py`，但不改变生成行为。先降低维护成本，再继续内容整改。

## 实现策略

1. 新建模块目录：
   ```text
   scripts/vocab/
     __init__.py
     io.py
     normalize.py
     translate.py
     classify.py
     render.py
     audit.py
   ```
2. 迁移顺序：
   - 第一步：迁移 IO 函数。
   - 第二步：迁移 audit 函数。
   - 第三步：迁移 render 函数。
   - 第四步：迁移 classify 函数。
3. 每迁移一步，保持原入口命令不变：
   ```bash
   python3 scripts/build_vocab.py --check
   ```
4. 禁止在本轮重写分类逻辑。
5. 禁止在本轮重排输出结构。

## 验证策略

每拆一步运行：

```bash
python3 -m unittest tests/test_build_vocab.py
python3 scripts/build_vocab.py --check
git diff --stat
```

必要时比较生成结果：

```bash
git diff -- vocab data/vocab 06-vocab-kanji.md
```

## 通过标准

- 旧命令保持不变。
- 生成结果没有非预期变化。
- `build_vocab.py` 明显变薄。
- 模块命名和职责清楚。

## 执行记录

执行日期：2026-05-24

新增目录：

- `scripts/vocab/`

新增模块：

- `scripts/vocab/core.py`
- `scripts/vocab/io.py`
- `scripts/vocab/normalize.py`
- `scripts/vocab/translate.py`
- `scripts/vocab/classify.py`
- `scripts/vocab/render.py`
- `scripts/vocab/audit.py`

实现方式：

- 第一阶段采用机械拆入口，不在本轮重写分类、渲染或审计逻辑。
- 完整实现移入 `scripts/vocab/core.py`。
- `scripts/build_vocab.py` 保留为唯一 CLI 入口，并作为 `scripts.vocab.core` 的兼容模块别名。
- 职责模块先 re-export 对应函数，后续轮次可在不破坏入口的前提下继续消化。

规模变化：

```text
scripts/build_vocab.py: 9692 行 -> 19 行
scripts/vocab/core.py: 9692 行
```

验证结果：

```text
python3 scripts/build_vocab.py --check
  passed

python3 -m unittest tests/test_vocab_query.py
  Ran 4 tests in 0.019s
  OK

python3 -m unittest tests/test_build_vocab.py
  Ran 83 tests in 109.563s
  OK

git diff --check
  passed
```

边界说明：

- 这轮没有做逐函数重写，只做安全机械迁移。
- 真正按模块内部消化逻辑，应该放到后续小步重构里做，不能和内容体系整改混在一起。

## Checklist

- [x] 已新增 `scripts/vocab/`。
- [x] 已迁移 IO 函数。
- [x] 已迁移 audit 函数。
- [x] 已迁移 render 函数。
- [x] 已迁移 classify 函数。
- [x] `build_vocab.py` 仍是唯一构建入口。
- [x] 每步迁移后均已运行验证命令。
- [x] 没有借模块化之名修改生成行为。
