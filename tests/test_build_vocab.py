import unittest
import tempfile
from pathlib import Path

import scripts.build_vocab as build_vocab
from scripts.build_vocab import build_entries, display_zh, render_pos_word_list, table_rows, translate_meaning


class BuildVocabTest(unittest.TestCase):
    def test_dedupes_to_lowest_level_and_keeps_seen_levels(self):
        rows_by_level = {
            "N3": [
                {
                    "expression": "学校",
                    "reading": "がっこう",
                    "meaning": "school",
                    "tags": "JLPT JLPT_3",
                    "guid": "n3-school",
                }
            ],
            "N5": [
                {
                    "expression": "学校",
                    "reading": "がっこう",
                    "meaning": "school",
                    "tags": "JLPT JLPT_5",
                    "guid": "n5-school",
                }
            ],
        }

        entries = build_entries(rows_by_level)

        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0]["level"], "N5")
        self.assertEqual(entries[0]["seen_in_levels"], "N5,N3")

    def test_assigns_scene_pos_and_reviewable_chinese_meaning(self):
        rows_by_level = {
            "N3": [
                {
                    "expression": "会議",
                    "reading": "かいぎ",
                    "meaning": "meeting, conference",
                    "tags": "JLPT JLPT_3",
                    "guid": "meeting",
                },
                {
                    "expression": "食べる",
                    "reading": "たべる",
                    "meaning": "to eat",
                    "tags": "JLPT JLPT_5",
                    "guid": "eat",
                },
            ]
        }

        entries = build_entries(rows_by_level)
        by_expression = {entry["expression"]: entry for entry in entries}

        self.assertEqual(by_expression["会議"]["scene"], "公司/职场/敬语")
        self.assertEqual(by_expression["会議"]["study_domain"], "学校/考试/公司/职场/服务")
        self.assertEqual(by_expression["食べる"]["pos_guess"], "动词")
        self.assertEqual(by_expression["食べる"]["inflection_type"], "一段动词")
        self.assertTrue(by_expression["会議"]["meaning_zh"])
        self.assertEqual(by_expression["会議"]["needs_review"], "yes")

    def test_classifies_verb_and_adjective_inflection_types(self):
        rows_by_level = {
            "N5": [
                {"expression": "食べる", "reading": "たべる", "meaning": "to eat", "tags": "", "guid": "eat"},
                {"expression": "書く", "reading": "かく", "meaning": "to write", "tags": "", "guid": "write"},
                {"expression": "する", "reading": "する", "meaning": "to do", "tags": "", "guid": "do"},
                {"expression": "勉強", "reading": "べんきょう (する)", "meaning": "study", "tags": "", "guid": "study"},
                {"expression": "来る", "reading": "くる", "meaning": "to come", "tags": "", "guid": "come"},
                {"expression": "高い", "reading": "たかい", "meaning": "high, expensive", "tags": "", "guid": "high"},
                {"expression": "静か", "reading": "しずか", "meaning": "quiet", "tags": "", "guid": "quiet"},
                {"expression": "お手洗い", "reading": "おてあらい", "meaning": "toilet, restroom", "tags": "", "guid": "restroom"},
            ]
        }

        entries = build_entries(rows_by_level)
        by_expression = {entry["expression"]: entry for entry in entries}

        self.assertEqual(by_expression["食べる"]["pos_guess"], "动词")
        self.assertEqual(by_expression["食べる"]["inflection_type"], "一段动词")
        self.assertEqual(by_expression["書く"]["inflection_type"], "五段动词")
        self.assertEqual(by_expression["する"]["inflection_type"], "する动词")
        self.assertEqual(by_expression["勉強"]["pos_guess"], "する名词")
        self.assertEqual(by_expression["勉強"]["inflection_type"], "する名词")
        self.assertEqual(by_expression["来る"]["inflection_type"], "来る")
        self.assertEqual(by_expression["高い"]["pos_guess"], "形容词")
        self.assertEqual(by_expression["高い"]["inflection_type"], "い形容词")
        self.assertEqual(by_expression["静か"]["pos_guess"], "形容词")
        self.assertEqual(by_expression["静か"]["inflection_type"], "な形容词")
        self.assertNotEqual(by_expression["お手洗い"]["pos_guess"], "形容词")

    def test_translation_keywords_do_not_match_inside_unrelated_words(self):
        rows_by_level = {
            "N5": [
                {
                    "expression": "警官",
                    "reading": "けいかん",
                    "meaning": "police officer",
                    "tags": "JLPT JLPT_5",
                    "guid": "police",
                }
            ]
        }

        entries = build_entries(rows_by_level)

        self.assertEqual(entries[0]["meaning_zh"], "警察")

    def test_scene_keywords_do_not_match_inside_unrelated_words(self):
        rows_by_level = {
            "N5": [
                {
                    "expression": "パン",
                    "reading": "パン",
                    "meaning": "bread",
                    "tags": "JLPT JLPT_5",
                    "guid": "bread",
                }
            ]
        }

        entries = build_entries(rows_by_level)

        self.assertEqual(entries[0]["scene"], "购物/餐厅/服务")

    def test_renders_full_word_list_grouped_by_part_of_speech(self):
        rows_by_level = {
            "N5": [
                {
                    "expression": "食べる",
                    "reading": "たべる",
                    "meaning": "to eat",
                    "tags": "JLPT JLPT_5",
                    "guid": "eat",
                },
                {
                    "expression": "学校",
                    "reading": "がっこう",
                    "meaning": "school",
                    "tags": "JLPT JLPT_5",
                    "guid": "school",
                },
            ]
        }
        entries = build_entries(rows_by_level)

        markdown = render_pos_word_list(entries)

        self.assertIn("# N3/N4/N5 全量词表：按词性分类", markdown)
        self.assertIn("## 动词", markdown)
        self.assertIn("### 一段动词", markdown)
        self.assertIn("## 名词", markdown)
        self.assertLess(markdown.index("## 动词"), markdown.index("## 名词"))
        self.assertIn("| 食べる | たべる |", markdown)
        self.assertIn("| 学校 | がっこう |", markdown)
        self.assertNotIn("| 英文 |", markdown)
        self.assertNotIn("to eat", markdown)

    def test_detects_suru_nouns_before_plain_nouns_or_verbs(self):
        rows_by_level = {
            "N5": [
                {
                    "expression": "勉強",
                    "reading": "べんきょう (する)",
                    "meaning": "study",
                    "tags": "JLPT JLPT_5",
                    "guid": "study",
                }
            ]
        }

        entries = build_entries(rows_by_level)

        self.assertEqual(entries[0]["pos_guess"], "する名词")

    def test_display_zh_translates_english_review_fragments(self):
        entry = {"meaning_zh": "听见；听；待校对:to ask"}

        self.assertEqual(display_zh(entry), "听见；听；询问")

    def test_translate_meaning_uses_translation_cache_for_real_chinese(self):
        self.assertEqual(translate_meaning("to eat", {"to eat": "吃"}), "吃")

    def test_display_zh_replaces_unknown_english_with_review_marker(self):
        entry = {"meaning_zh": "待校对:to eat"}

        self.assertNotIn("to eat", display_zh(entry))

    def test_study_table_uses_chinese_only_columns(self):
        rows_by_level = {
            "N5": [
                {
                    "expression": "食べる",
                    "reading": "たべる",
                    "meaning": "to eat",
                    "tags": "JLPT JLPT_5",
                    "guid": "eat",
                }
            ]
        }
        entries = build_entries(rows_by_level)
        entries[0]["meaning_zh"] = "待校对:to eat"

        markdown = table_rows(entries)

        self.assertIn("| 日文 | 读音 | 中文 | 等级 | 优先级 |", markdown)
        self.assertNotIn("| 英文 |", markdown)
        self.assertIn("| 食べる | たべる | 吃 | N5 | 1 |", markdown)
        self.assertNotIn("to eat", markdown)

    def test_write_study_pages_uses_unified_study_directory_and_all_table(self):
        rows_by_level = {
            "N5": [
                {"expression": "食べる", "reading": "たべる", "meaning": "to eat", "tags": "", "guid": "eat"},
                {"expression": "学校", "reading": "がっこう", "meaning": "school", "tags": "", "guid": "school"},
            ],
            "N4": [
                {"expression": "会議", "reading": "かいぎ", "meaning": "meeting, conference", "tags": "", "guid": "meeting"}
            ],
            "N3": [
                {"expression": "影響", "reading": "えいきょう", "meaning": "influence, effect", "tags": "", "guid": "effect"}
            ],
        }
        entries = build_entries(rows_by_level)

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            original_vocab_dir = build_vocab.VOCAB_DIR
            original_root = build_vocab.ROOT
            try:
                build_vocab.VOCAB_DIR = tmp / "vocab"
                build_vocab.ROOT = tmp
                build_vocab.VOCAB_DIR.mkdir()
                old_scene = build_vocab.VOCAB_DIR / "scene-school-work.md"
                old_scene.write_text("old", encoding="utf-8")
                old_level_dir = build_vocab.VOCAB_DIR / "n5"
                old_level_dir.mkdir()
                (old_level_dir / "README.md").write_text("old n5", encoding="utf-8")

                build_vocab.write_study_pages(entries)
                build_vocab.write_index(entries)

                self.assertTrue((build_vocab.VOCAB_DIR / "index.md").exists())
                self.assertTrue((build_vocab.VOCAB_DIR / "study" / "05-actions-verbs.md").exists())
                self.assertTrue((build_vocab.VOCAB_DIR / "all.md").exists())
                self.assertTrue((build_vocab.VOCAB_DIR / "by-pos" / "verbs.md").exists())
                self.assertTrue((build_vocab.VOCAB_DIR / "review" / "kanji-reading-confusions.md").exists())
                self.assertFalse(old_scene.exists())
                self.assertFalse(old_level_dir.exists())

                all_markdown = (build_vocab.VOCAB_DIR / "all.md").read_text(encoding="utf-8")
                self.assertIn("| 日文 | 读音 | 中文 | 等级 | 主题 | 优先级 |", all_markdown)
                self.assertNotIn("| 英文 |", all_markdown)

                index = (tmp / "06-vocab-kanji.md").read_text(encoding="utf-8")
                self.assertIn("vocab/index.md", index)
                self.assertIn("vocab/study/", index)
                self.assertIn("vocab/all.md", index)
                self.assertIn("vocab/by-pos/index.md", index)
                self.assertNotIn("scene-school-work.md", index)
                self.assertNotIn("vocab/n5/README.md", index)
                self.assertNotIn("vocab/n4/README.md", index)
                self.assertNotIn("vocab/n3/README.md", index)
            finally:
                build_vocab.VOCAB_DIR = original_vocab_dir
                build_vocab.ROOT = original_root


if __name__ == "__main__":
    unittest.main()
