import unittest

from shared.vocab.scripts.vocab.io import load_translation_cache, load_zh_overrides
from shared.vocab.scripts.vocab.normalize import build_entries
from shared.vocab.scripts.vocab.render import render_study_index, render_study_page, table_rows


class VocabRenderFastTest(unittest.TestCase):
    def test_study_index_has_one_four_column_header(self):
        rows_by_level = {
            "N3": [
                {"expression": "検査", "reading": "けんさ", "meaning": "inspection, examination", "tags": "", "guid": "kensa"}
            ]
        }
        entries = build_entries(rows_by_level, load_translation_cache(), load_zh_overrides())

        markdown = render_study_index(entries)

        self.assertIn("| 主题 | 数量 | 页面 | 小类摘要 |", markdown)
        self.assertNotIn("| 主题 | 数量 | 页面 |\n|---|---:|---|", markdown)

    def test_table_rows_do_not_render_mnemonics_as_meanings(self):
        rows_by_level = {
            "N3": [
                {"expression": "散る", "reading": "ちる", "meaning": "to fall, to scatter (e.g., blossoms)", "tags": "", "guid": "chiru"}
            ]
        }
        entries = build_entries(rows_by_level, load_translation_cache(), load_zh_overrides())

        markdown = table_rows(entries)

        self.assertIn("散落；凋谢", markdown)
        self.assertNotIn("花瓣下班", markdown)

    def test_study_page_renders_memory_signal_confusion_and_group_quiz(self):
        rows_by_level = {
            "N3": [
                {"expression": "問題", "reading": "もんだい", "meaning": "a problem", "tags": "", "guid": "mondai"},
                {"expression": "文字", "reading": "もじ", "meaning": "letter, character", "tags": "", "guid": "moji"},
            ]
        }
        entries = build_entries(rows_by_level, load_translation_cache(), load_zh_overrides())

        markdown = render_study_page("阅读抽象词", "按阅读功能背。", entries)

        self.assertIn("#### 搞笑记忆", markdown)
        self.assertIn("题目界的麻烦制造机", markdown)
        self.assertIn("#### 考场信号", markdown)
        self.assertIn("阅读高频", markdown)
        self.assertIn("#### 易混提醒", markdown)
        self.assertIn("#### 小测", markdown)
        self.assertIn("`問題` 的读音和核心意思是？", markdown)


if __name__ == "__main__":
    unittest.main()
