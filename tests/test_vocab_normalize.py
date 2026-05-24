import unittest

from scripts.vocab.normalize import build_entries
from scripts.vocab.io import load_translation_cache, load_zh_overrides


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


if __name__ == "__main__":
    unittest.main()
