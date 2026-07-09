# N2 第 01 轮：N3 归档

## 目标

把 N3 学习内容归档为只读历史资料，让根目录释放给 N2。归档不是重写 N3，也不是清理工程层。

## 实现策略

1. 创建归档目标：
   ```text
   archive/n3-2026-07/
   ```
2. 只迁移 N3 学习内容：
   - 根目录 N3 学习页：`00-roadmap.md`、`01-checklist.md`、`02-foundation.md` 到 `11-error-log.md`。
   - N3 语法目录：`grammar/`。
   - N3 专项练习：`practice/`。
   - N3 考前导出：`exports/`，如果确认是 N3 final review。
3. 不迁移工程层：
   - 不移动 `scripts/`。
   - 不移动 `data/`。
   - 不移动 `tests/`。
   - 不移动 `docs/plans/`。
   - 不移动 `.obsidian/`。
4. 在归档目录新增入口说明：
   - 写清归档日期。
   - 写清这是 N3 备考历史材料。
   - 写清 N2 主线不再从这里继续编辑。
5. 迁移后更新根目录入口，避免旧链接直接指向已移动文件。

## 验证策略

```bash
git status --short
find archive/n3-2026-07 -maxdepth 2 -type f | sort
test -d scripts && test -d data && test -d tests && test -d docs/plans
```

Markdown 链接检查：

```bash
python3 - <<'PY'
import re
from pathlib import Path
missing = []
for p in Path('.').rglob('*.md'):
    text = p.read_text(encoding='utf-8')
    for m in re.finditer(r'\[[^\]]+\]\(([^)#]+\.md)\)', text):
        target = (p.parent / m.group(1)).resolve()
        if not target.exists():
            missing.append((str(p), m.group(1)))
for item in missing:
    print(item)
raise SystemExit(1 if missing else 0)
PY
```

## 通过标准

- N3 学习内容能从 `archive/n3-2026-07/` 查回。
- `scripts/`、`data/`、`tests/`、`docs/plans/` 仍在原位置。
- 根目录不再以 N3 直考路线作为主入口。
- 没有 Markdown 断链。

## Checklist

- [x] 已创建 `archive/n3-2026-07/`。
- [x] 已迁移 N3 学习内容。
- [x] 已保留工程层原位。
- [x] 已更新入口链接。
- [x] 已完成断链检查。

## 执行记录

- 已迁移 N3 根目录学习页、`grammar/`、`practice/` 和 N3 考前导出到 `archive/n3-2026-07/`。
- 已新增 `archive/n3-2026-07/ARCHIVE.md` 作为归档入口。
- 已保留 `scripts/`、`data/`、`tests/`、`docs/plans/`、`vocab/` 在原位置。
- 已修正归档后 `06-vocab-kanji.md` 指向根目录生成词表的相对链接。
