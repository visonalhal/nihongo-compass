import unittest

from scripts import vocab_query


class VocabQueryTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.entries = vocab_query.read_entries()

    def test_word_query_returns_source_and_generated_locations(self):
        matches = vocab_query.filter_entries(self.entries, "word", ["散る"])
        self.assertEqual(1, len(matches))
        entry = matches[0]
        self.assertEqual("散る", entry.row["expression"])
        self.assertEqual("data/vocab/jlpt-n3-n4-n5.csv:1760", f"{vocab_query.DATA_PATH.relative_to(vocab_query.ROOT)}:{entry.csv_line}")
        self.assertIn("vocab/study/05-actions-verbs-part-1.md", vocab_query.generated_locations(entry))
        votes = [vote for vote in vocab_query.read_source_votes() if vocab_query.source_vote_matches_entry(vote, entry)]
        self.assertTrue(any(vote.row["source_level"] == "C" for vote in votes))
        self.assertTrue(any(vote.row["source_kind"] == "dict_fact" for vote in votes))

    def test_reading_query_matches_reading_variants(self):
        matches = vocab_query.filter_entries(self.entries, "reading", ["ちる"])
        self.assertTrue(any(entry.row["expression"] == "散る" for entry in matches))

    def test_domain_group_and_pos_queries(self):
        domain_matches = vocab_query.filter_entries(self.entries, "domain", ["动作动词"])
        group_matches = vocab_query.filter_entries(self.entries, "group", ["动作动词", "移动到达"])
        pos_matches = vocab_query.filter_entries(self.entries, "pos", ["动词"])
        self.assertEqual(719, len(domain_matches))
        self.assertEqual(69, len(group_matches))
        self.assertGreater(len(pos_matches), 600)

    def test_issue_query_returns_known_issue_rows(self):
        issues = vocab_query.read_known_issues()
        matches = vocab_query.filter_issues(issues, "bad_translation")
        self.assertTrue(any(issue.row["expression"] == "散る" for issue in matches))
        self.assertTrue(any(issue.row["expression"] == "映る" for issue in matches))


if __name__ == "__main__":
    unittest.main()
