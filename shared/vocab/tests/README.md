# 测试分层

## 快速验证

用于日常修词、改分类和改审计规则：

```bash
python3 -m unittest shared/vocab/tests/test_vocab_classify.py shared/vocab/tests/test_vocab_audit.py
```

## 模块代表性验证

用于确认 normalize、render、query 也没有被改坏：

```bash
python3 -m unittest shared/vocab/tests/test_vocab_normalize.py shared/vocab/tests/test_vocab_render.py shared/vocab/tests/test_vocab_query.py
```

## 全量回归

提交前运行：

```bash
python3 -m unittest discover shared/vocab/tests
python3 shared/vocab/scripts/build_vocab.py --check
```

`shared/vocab/tests/test_build_vocab.py` 暂时保留为 integration 回归。不要继续往里面堆重复样本；新增错误优先落到对应快速测试文件。
