import csv
import json
import unittest

from shared.community.scripts import fetch_community_metadata as community


class CommunityMetadataTest(unittest.TestCase):
    def test_local_check_passes(self):
        self.assertEqual([], community.validate_all())

    def test_hanabira_grammar_raw_and_normalized_shape(self):
        rows = community.load_json_list(community.GRAMMAR_RAW)

        self.assertGreaterEqual(len(rows), 180)
        self.assertLessEqual(len(rows), 220)
        for row in rows:
            for field in ("title", "short_explanation", "long_explanation", "formation", "examples"):
                self.assertIn(field, row)

        with community.GRAMMAR_NORMALIZED.open(encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            normalized = list(reader)

        self.assertEqual(list(community.GRAMMAR_FIELDS), reader.fieldnames)
        self.assertEqual(len(rows), len(normalized))
        self.assertTrue(all(row["source_id"] == "hanabira-grammar-n2" for row in normalized))
        self.assertTrue(all(row["review_status"] == "raw" for row in normalized))

    def test_vocab_raw_sources_shape(self):
        hanabira_rows = community.load_json_list(community.HANABIRA_VOCAB_RAW)

        self.assertGreaterEqual(len(hanabira_rows), 1750)
        self.assertLessEqual(len(hanabira_rows), 1900)
        for row in hanabira_rows:
            for field in ("vocabulary_original", "vocabulary_simplified", "vocabulary_english", "p_tag"):
                self.assertIn(field, row)

        with community.BLUSKYO_VOCAB_RAW.open(encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            bluskyo_rows = list(reader)

        self.assertEqual(["Kanji", "Reading"], reader.fieldnames)
        self.assertGreaterEqual(len(bluskyo_rows), 1750)
        self.assertLessEqual(len(bluskyo_rows), 1900)

    def test_sources_json_records_license_sha_and_boundary(self):
        with community.SOURCES_JSON.open(encoding="utf-8") as handle:
            rows = json.load(handle)

        by_id = {row["id"]: row for row in rows}
        self.assertEqual(set(community.SOURCE_DEFS), set(by_id))
        for source_id, row in by_id.items():
            self.assertTrue(row["license"], source_id)
            self.assertTrue(row["repo"], source_id)
            self.assertTrue(row["path"], source_id)
            self.assertTrue(row["blob_sha"], source_id)
            self.assertTrue(row["usage_boundary"], source_id)

    def test_community_source_votes_stay_isolated_from_formal_vocab_votes(self):
        with community.VOCAB_SOURCE_VOTES.open(encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            rows = list(reader)

        self.assertEqual(list(community.SOURCE_VOTE_FIELDS), reader.fieldnames)
        self.assertTrue(rows)
        self.assertTrue(all(row["expression"] and row["reading"] for row in rows))
        self.assertEqual({"hanabira-vocab-n2", "bluskyo-vocab-n2"}, {row["source_id"] for row in rows})

        formal = community.FORMAL_VOCAB_SOURCE_VOTES.read_text(encoding="utf-8")
        self.assertNotIn("hanabira-vocab-n2", formal)
        self.assertNotIn("bluskyo-vocab-n2", formal)


if __name__ == "__main__":
    unittest.main()
