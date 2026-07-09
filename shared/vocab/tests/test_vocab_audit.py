import unittest

from shared.vocab.scripts.vocab.audit import (
    audit_classification,
    audit_source_votes,
    audit_taxonomy_group_sizes,
    expectation_failures,
    new_audit_issues,
)
from shared.vocab.scripts.vocab.io import load_translation_cache, load_zh_overrides
from shared.vocab.scripts.vocab.normalize import build_entries


class VocabAuditFastTest(unittest.TestCase):
    def test_known_issue_expectation_detects_regression(self):
        entry = {"meaning_zh": "跌倒；驱散"}
        issue = {"expected": "meaning_zh=散落；凋谢"}

        failures = expectation_failures(entry, issue)

        self.assertTrue(any("meaning_zh expected 散落；凋谢" in failure for failure in failures))

    def test_source_votes_are_valid_for_seed_entries(self):
        rows_by_level = {
            "N5": [
                {"expression": "居る", "reading": "いる", "meaning": "(humble) to be (animate), to exist", "tags": "", "guid": "iru"}
            ],
            "N3": [
                {"expression": "散る", "reading": "ちる", "meaning": "to fall, to scatter (e.g., blossoms)", "tags": "", "guid": "chiru"},
                {"expression": "映る", "reading": "うつる", "meaning": "to be reflected, to come out (photo)", "tags": "", "guid": "utsuru"},
                {"expression": "沿う", "reading": "そう", "meaning": "to run along, to follow", "tags": "", "guid": "sou"},
                {"expression": "検査", "reading": "けんさ", "meaning": "inspection, examination", "tags": "", "guid": "kensa"},
            ],
        }
        entries = build_entries(rows_by_level, load_translation_cache(), load_zh_overrides())
        issues = new_audit_issues()

        audit_source_votes(entries, issues, require_matches=False)

        self.assertEqual(issues["source_evidence"], [])

    def test_taxonomy_group_size_audit_uses_max_target(self):
        entries = [
            {"study_domain": "动作动词", "semantic_group": "手部操作"}
            for _ in range(101)
        ]
        issues = new_audit_issues()

        audit_taxonomy_group_sizes(entries, issues)

        self.assertTrue(any("动作动词 / 手部操作 has 101 entries" in issue for issue in issues["classification"]))

    def test_action_domain_rejects_plain_nouns(self):
        entry = {
            "expression": "確認",
            "reading": "かくにん",
            "study_domain": "动作动词",
            "semantic_group": "感知认知",
            "pos_guess": "名词",
        }
        issues = new_audit_issues()

        audit_classification(entry, issues)

        self.assertTrue(any("plain 名词 inside 动作动词" in issue for issue in issues["classification"]))


if __name__ == "__main__":
    unittest.main()
