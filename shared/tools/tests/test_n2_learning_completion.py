import unittest

from shared.tools.scripts import build_n2_learning_completion as knowledge_check


ROOT = knowledge_check.ROOT
KNOWLEDGE_ROOT = knowledge_check.KNOWLEDGE_ROOT


class N2KnowledgeContractTest(unittest.TestCase):
    def test_canonical_structure_and_content_contract(self):
        self.assertEqual([], knowledge_check.validate_knowledge())
        self.assertEqual(26, len(knowledge_check.expected_markdown_files()))

    def test_legacy_generated_pages_are_gone(self):
        for legacy_dir in knowledge_check.LEGACY_DIRS:
            with self.subTest(directory=legacy_dir):
                self.assertEqual([], list(legacy_dir.glob("*.md")))
        for path in knowledge_check.RETIRED_DATA_FILES:
            with self.subTest(path=path.relative_to(ROOT)):
                self.assertFalse(path.exists())

    def test_high_risk_grammar_regressions(self):
        time_text = (KNOWLEDGE_ROOT / "grammar/01-time-phase-state.md").read_text(
            encoding="utf-8"
        )
        basis_text = (
            KNOWLEDGE_ROOT / "grammar/08-basis-viewpoint-target-scope.md"
        ).read_text(encoding="utf-8")
        discourse_text = (KNOWLEDGE_ROOT / "grammar/09-discourse-flow.md").read_text(
            encoding="utf-8"
        )

        self.assertIn("V辞书形 + ことなく", time_text)
        self.assertIn("休むことなく", time_text)
        self.assertNotIn("- 接续：Vます形去ます + ことなく", time_text)
        self.assertIn("Vた + 上で", basis_text)
        self.assertIn("V辞书形 + 上で", basis_text)
        self.assertIn("N + の + 上では", basis_text)
        self.assertIn("到着し次第", discourse_text)
        self.assertIn("天候次第で", discourse_text)
        self.assertIn("～した次第です", discourse_text)

    def test_known_loanword_errors_are_not_reintroduced(self):
        text = (KNOWLEDGE_ROOT / "moji-goi/08-loanwords.md").read_text(encoding="utf-8")
        for expected in [
            "コンセント | 电源插座",
            "マンション | 公寓式集合住宅",
            "オルガン | 风琴、管风琴等乐器",
            "カンニング | 考试作弊",
        ]:
            self.assertIn(expected, text)

    def test_keigo_direction_is_explicit(self):
        actor_text = (KNOWLEDGE_ROOT / "keigo/01-actor-relationship.md").read_text(
            encoding="utf-8"
        )
        form_text = (KNOWLEDGE_ROOT / "keigo/02-form-system.md").read_text(
            encoding="utf-8"
        )
        scenario_text = (KNOWLEDGE_ROOT / "keigo/04-scenario-dialogues.md").read_text(
            encoding="utf-8"
        )

        self.assertIn("先生が資料をご覧になります", actor_text)
        self.assertIn("私が先生の資料を拝見します", actor_text)
        self.assertIn("尊敬语：对方做", form_text)
        self.assertIn("谦让／丁重：我方做", form_text)
        self.assertIn("田中はただ今席を外しております", scenario_text)
        self.assertNotIn("田中部長はただ今いらっしゃいません", scenario_text)

    def test_quizzes_do_not_restate_target_labels(self):
        for domain, lessons in knowledge_check.LESSONS.items():
            for filename in lessons:
                path = KNOWLEDGE_ROOT / domain / filename
                text = path.read_text(encoding="utf-8")
                quiz = text.split("## 小测", 1)[1].split("## 答案", 1)[0]
                with self.subTest(path=path.relative_to(ROOT)):
                    for hint in knowledge_check.FORBIDDEN_QUIZ_HINTS:
                        self.assertNotIn(hint, quiz)


if __name__ == "__main__":
    unittest.main()
