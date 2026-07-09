import unittest

from shared.vocab.scripts.vocab.normalize import build_entries
from shared.vocab.scripts.vocab.io import load_translation_cache, load_zh_overrides


class VocabNormalizeFastTest(unittest.TestCase):
    def test_manual_meaning_and_trust_metadata_are_applied(self):
        rows_by_level = {
            "N3": [
                {
                    "expression": "散る",
                    "reading": "ちる",
                    "meaning": "to fall, to scatter (e.g., blossoms)",
                    "tags": "",
                    "guid": "chiru",
                }
            ]
        }

        entries = build_entries(rows_by_level, load_translation_cache(), load_zh_overrides())
        entry = entries[0]

        self.assertEqual(entry["meaning_zh"], "散落；凋谢")
        self.assertEqual(entry["review_status"], "reviewed")
        self.assertEqual(entry["needs_review"], "no")
        self.assertIn("bad_translation:resolved", entry["issue_tags"])
        self.assertIn("花瓣", entry["mnemonic_zh"])
        self.assertNotIn("花瓣", entry["meaning_zh"])

    def test_post_release_translation_sweep_overrides_are_applied(self):
        rows_by_level = {
            "N4": [
                {"expression": "急行", "reading": "きゅうこう", "meaning": "express train or bus", "tags": "", "guid": "kyuukou"},
                {"expression": "汽車", "reading": "きしゃ", "meaning": "train (steam)", "tags": "", "guid": "kisha"},
                {"expression": "上", "reading": "じょう", "meaning": "first volume; superior quality; governmental", "tags": "", "guid": "jou"},
                {"expression": "口", "reading": "くち", "meaning": "job opening; mouth", "tags": "", "guid": "kuchi"},
            ]
        }

        entries = build_entries(rows_by_level, load_translation_cache(), load_zh_overrides())
        by_key = {(entry["expression"], entry["reading"]): entry for entry in entries}

        self.assertEqual(by_key[("急行", "きゅうこう")]["meaning_zh"], "急行；快车")
        self.assertEqual(by_key[("汽車", "きしゃ")]["meaning_zh"], "火车；蒸汽火车")
        self.assertEqual(by_key[("上", "じょう")]["meaning_zh"], "上等；上卷；上级")
        self.assertEqual(by_key[("口", "くち")]["meaning_zh"], "嘴；开口；岗位名额")
        self.assertEqual(by_key[("急行", "きゅうこう")]["review_status"], "reviewed")

    def test_action_domain_does_not_render_action_nouns_as_plain_nouns(self):
        rows_by_level = {
            "N3": [
                {"expression": "確認", "reading": "かくにん", "meaning": "affirmation, confirmation", "tags": "", "guid": "kakunin"},
                {"expression": "解決", "reading": "かいけつ", "meaning": "settlement, solution, resolution", "tags": "", "guid": "kaiketsu"},
            ]
        }

        entries = build_entries(rows_by_level, load_translation_cache(), load_zh_overrides())

        for entry in entries:
            with self.subTest(expression=entry["expression"]):
                self.assertEqual(entry["study_domain"], "动作动词")
                self.assertEqual(entry["pos_guess"], "する名词")
                self.assertEqual(entry["inflection_type"], "する名词")


if __name__ == "__main__":
    unittest.main()
