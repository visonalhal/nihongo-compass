import csv
import re
import unittest
from pathlib import Path

from shared.tools.scripts import build_n2_learning_completion as n2_builder
from shared.tools.scripts.build_n2_learning_completion import VOCAB_CLUSTER_ORDER, vocab_cluster
from shared.vocab.scripts.vocab import core as vocab_core


ROOT = Path(__file__).resolve().parents[3]


def read_csv(path: str) -> list[dict]:
    with (ROOT / path).open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


class N2LearningCompletionTest(unittest.TestCase):
    def test_all_grammar_ids_have_learning_blocks(self):
        expected = {row["grammar_id"] for row in read_csv("shared/community/data/grammar/normalized.csv")}
        grammar_text = "\n".join(
            path.read_text(encoding="utf-8")
            for path in (ROOT / "n2/knowledge/grammar/full").glob("*.md")
        )
        found = set(re.findall(r"hanabira-n2-\d{4}", grammar_text))
        self.assertEqual(len(expected), 191)
        self.assertEqual(expected, found)
        for grammar_id in expected:
            block_start = grammar_text.find(grammar_id)
            block = grammar_text[block_start : block_start + 1200]
            for field in ["来源：", "接续：", "核心判断：", "语义边界：", "考试信号：", "易混：", "例句：", "小测：", "错题回流："]:
                self.assertIn(field, block, f"{grammar_id} missing {field}")

    def test_all_n2_vocab_entries_have_full_learning_rows(self):
        n2_rows = [row for row in read_csv("shared/vocab/data/jlpt-n2-n3-n4-n5.csv") if row["level"] == "N2"]
        vocab_text = "\n".join(
            path.read_text(encoding="utf-8")
            for path in (ROOT / "n2/knowledge/moji-goi/n2-full").glob("*.md")
            if path.name != "index.md"
        )
        self.assertEqual(len(n2_rows), 1809)
        for row in n2_rows:
            marker = f"`{row['expression']}` | `{row['reading']}`"
            self.assertIn(marker, vocab_text)

    def test_n2_vocab_meanings_are_learning_ready(self):
        n2_rows = [row for row in read_csv("shared/vocab/data/jlpt-n2-n3-n4-n5.csv") if row["level"] == "N2"]
        bad_markers = ("需校对", "待补中文", "待补", "待修复")
        bad = []
        for row in n2_rows:
            meaning = row["meaning_zh"]
            if (
                not meaning
                or any(marker in meaning for marker in bad_markers)
                or re.search(r"[A-Za-z]{3,}", meaning)
                or vocab_core.is_suspicious_zh(row["meaning_en"], meaning)
            ):
                bad.append((row["expression"], row["reading"], meaning))
        self.assertEqual([], bad)

    def test_n2_vocab_full_pages_use_learning_categories(self):
        full_dir = ROOT / "n2/knowledge/moji-goi/n2-full"
        index_text = (full_dir / "index.md").read_text(encoding="utf-8")
        self.assertIn("全量小类分布", index_text)
        self.assertIn("人物、人际、沟通、敬语", index_text)
        self.assertIn("抽象逻辑、因果、变化、评价", index_text)
        self.assertNotIn("07-reading-abstract.md", index_text)
        self.assertFalse((full_dir / "07-reading-abstract.md").exists())

        page_texts = [
            path.read_text(encoding="utf-8")
            for path in full_dir.glob("*.md")
            if path.name != "index.md"
        ]
        self.assertGreaterEqual(len(page_texts), 8)
        for text in page_texts:
            self.assertIn("## 小类分布", text)
            self.assertIn("考场抓法：", text)
            self.assertNotIn("## 学习表", text)

    def test_n2_vocab_learning_clusters_are_complete(self):
        n2_rows = [row for row in read_csv("shared/vocab/data/jlpt-n2-n3-n4-n5.csv") if row["level"] == "N2"]
        clusters = [vocab_cluster(row) for row in n2_rows]
        unknown = sorted(set(clusters) - set(VOCAB_CLUSTER_ORDER))
        self.assertEqual([], unknown)
        self.assertNotIn("其他・错题待细分", clusters)
        self.assertEqual([], [row for row in n2_rows if row["semantic_group"].startswith("其他")])
        largest = max(clusters.count(cluster) for cluster in set(clusters))
        self.assertLessEqual(largest, 180)

        by_expression = {row["expression"]: row for row in n2_rows}
        expected_formal_targets = {
            "うどん": ("时间/数字/交通/购物/餐饮", "饮食餐厅"),
            "やかん": ("自然/动物/天气/物品", "容器包装"),
            "スリッパ": ("时间/数字/交通/购物/餐饮", "衣物穿戴"),
            "伯父さん": ("生活/身体/家庭/住所", "家族称谓"),
            "薬局": ("生活/身体/家庭/住所", "医疗健康"),
            "用語": ("阅读抽象词/因果/变化/评价/比较", "语言文本"),
            "電流": ("自然/动物/天气/物品", "科学技术"),
        }
        for expression, (domain, group) in expected_formal_targets.items():
            with self.subTest(expression=expression):
                row = by_expression[expression]
                self.assertEqual(row["study_domain"], domain)
                self.assertEqual(row["semantic_group"], group)
                self.assertIn("n2_vocab_quality:reviewed", row["issue_tags"])

        self.assertEqual("寒暄・敬语・服务固定句", vocab_cluster(by_expression["おはよう"]))
        self.assertEqual("人物・身份・关系", vocab_cluster(by_expression["伯父さん"]))
        self.assertEqual("饮食・活动・日常场景", vocab_cluster(by_expression["うどん"]))
        self.assertEqual("文本・语言・符号", vocab_cluster(by_expression["用語"]))
        self.assertEqual("科学・数学・技术", vocab_cluster(by_expression["電流"]))

    def test_vocab_study_index_no_longer_exposes_n2_fallback_bucket(self):
        study_index = (ROOT / "shared/vocab/generated/study/index.md").read_text(encoding="utf-8")

        self.assertNotIn("其他抽象: 885", study_index)
        self.assertNotIn("其他抽象", study_index)

    def test_n2_word_formation_projection_has_one_route_per_word(self):
        projection = n2_builder.word_formation_projection()
        route_rows = projection["route_rows"]
        route_keys = {
            (row["entry"]["expression"], row["entry"]["reading"])
            for row in route_rows
        }
        n2_rows = [
            row
            for row in read_csv("shared/vocab/data/jlpt-n2-n3-n4-n5.csv")
            if row["level"] == "N2"
        ]
        expected_keys = {(row["expression"], row["reading"]) for row in n2_rows}

        self.assertEqual(1809, len(route_rows))
        self.assertEqual(expected_keys, route_keys)
        self.assertEqual(len(route_rows), len(route_keys))
        self.assertFalse(
            [row for row in route_rows if row["primary_route"] not in n2_builder.FORMATION_ROUTES]
        )
        self.assertFalse([row for row in route_rows if not row["learning_page"]])
        self.assertEqual(121, projection["route_counts"]["loanword"])
        self.assertEqual(1, projection["route_counts"]["symbol"])
        self.assertTrue(
            all(
                n2_builder.is_pure_kanji_surface(
                    vocab_core.first_expression(row["entry"]["expression"])
                )
                for row in route_rows
                if row["primary_route"] == "kanji_compound"
            )
        )

        by_expression = {row["entry"]["expression"]: row for row in route_rows}
        expected_routes = {
            "圧縮": "kanji_compound",
            "見上げる": "verified_morpheme",
            "～感": "affix_pattern",
            "お元気で": "fixed_expression",
            "うろうろ": "mimetic",
            "アクセント": "loanword",
            "あいまい": "wago_whole",
            "×": "symbol",
        }
        for expression, route in expected_routes.items():
            with self.subTest(expression=expression):
                self.assertEqual(route, by_expression[expression]["primary_route"])
        self.assertIn("wago", by_expression["見上げる"]["auxiliary_routes"])

    def test_n2_morpheme_relations_are_reviewed_and_fully_adjudicated(self):
        projection = n2_builder.word_formation_projection()
        main_records = projection["main_records"]
        self.assertTrue(main_records)
        self.assertTrue(all(record["review_status"] == "reviewed" for record in main_records))
        self.assertTrue(all(vocab_core.is_main_word_family_record(record) for record in main_records))

        main_pairs = {
            (record["entry"]["expression"], record["morpheme_id"])
            for record in main_records
        }
        for pair in {
            ("上品", "action:上"),
            ("下品", "action:下"),
            ("～振り", "action:振"),
            ("御中", "suffix:中"),
        }:
            self.assertNotIn(pair, main_pairs)
        for pair in {
            ("見上げる", "action:上"),
            ("売り切れる", "action:切"),
            ("不満", "prefix:不"),
        }:
            self.assertIn(pair, main_pairs)

        audit = n2_builder.n2_morpheme_adjudication()
        self.assertEqual(399, audit["baseline_count"])
        self.assertEqual([], audit["missing"])

    def test_n2_word_formation_groups_merge_all_reviewed_relations(self):
        projection = n2_builder.word_formation_projection()
        main_by_morpheme = {}
        for record in projection["main_records"]:
            main_by_morpheme.setdefault(record["morpheme_id"], []).append(record)

        for morpheme_id, group in projection["morpheme_groups"]:
            self.assertTrue(any(record["entry"]["level"] == "N2" for record in group["records"]))
            self.assertTrue(
                all(record["review_status"] == "reviewed" for record in group["records"])
            )
            self.assertEqual(
                {
                    (record["entry"]["expression"], record["entry"]["reading"], record["morpheme_id"])
                    for record in main_by_morpheme[morpheme_id]
                },
                {
                    (record["entry"]["expression"], record["entry"]["reading"], record["morpheme_id"])
                    for record in group["records"]
                },
            )
            self.assertTrue(
                group["morpheme"].get("readings")
                or group["morpheme"].get("reading_rule_zh")
            )

        hiragana_review_rows = [
            row
            for row in projection["route_rows"]
            if n2_builder.requires_hiragana_route_review(row["entry"])
        ]
        self.assertEqual(172, len(hiragana_review_rows))
        self.assertTrue(all(row["route_source"] == "manual" for row in hiragana_review_rows))

    def test_n2_word_formation_pages_follow_generated_contract(self):
        formation_dir = ROOT / "n2/knowledge/moji-goi/word-formation"
        expected_files = {
            "index.md",
            "01-affix-patterns.md",
            "02-kanji-morpheme-families.md",
            "03-compound-verbs-wago.md",
            "04-fixed-expressions.md",
            "05-mimetics-reduplication.md",
            "06-loanwords.md",
            "07-whole-word-routes.md",
            "08-route-index.md",
        }
        self.assertEqual(expected_files, {path.name for path in formation_dir.glob("*.md")})
        self.assertFalse((ROOT / "n2/knowledge/moji-goi/word-families").exists())

        formal_text = "\n".join(
            (formation_dir / filename).read_text(encoding="utf-8")
            for filename in [
                "01-affix-patterns.md",
                "02-kanji-morpheme-families.md",
                "03-compound-verbs-wago.md",
            ]
        )
        self.assertNotIn("待补中文核心义", formal_text)
        self.assertNotIn("自动抽取候选", formal_text)
        self.assertNotIn("## 家族目录", formal_text)
        self.assertNotIn("### N2 目标词", formal_text)
        self.assertNotIn("### 低等级记忆锚点", formal_text)
        self.assertNotIn("| 词 | 读音 | 等级 |", formal_text)
        self.assertNotIn("暂无逐词审核", formal_text)

        kanji_text = (formation_dir / "02-kanji-morpheme-families.md").read_text(encoding="utf-8")
        action_text = (formation_dir / "03-compound-verbs-wago.md").read_text(encoding="utf-8")
        affix_text = (formation_dir / "01-affix-patterns.md").read_text(encoding="utf-8")
        self.assertIn("## 確\n\n**读音**：`カク`<br>\n**方向**：确定；确实；可靠", kanji_text)
        self.assertIn("## 不\n\n**读音**：`フ`／`ブ`<br>", affix_text)
        self.assertIn("## 上\n\n**读音**：`あがる`／`あげる`／`のぼる`<br>", action_text)
        self.assertIn("**读音提示**：完成和提高多用", action_text)

        def section(text: str, heading: str) -> str:
            start = text.index(f"## {heading}\n")
            end = text.find("\n## ", start + len(heading) + 4)
            return text[start:] if end < 0 else text[start:end]

        self.assertIn("`確認`", section(kanji_text, "確"))
        self.assertIn("`確率`", section(kanji_text, "確"))
        self.assertIn("`不満`", section(affix_text, "不"))
        self.assertIn("`不運`", section(affix_text, "不"))
        self.assertIn("`上げる`", section(action_text, "上"))
        self.assertIn("`見上げる`", section(action_text, "上"))

        for filename in expected_files - {"index.md"}:
            first_line = (formation_dir / filename).read_text(encoding="utf-8").splitlines()[0]
            self.assertFalse(first_line.startswith("# N2 "), filename)

        route_index = (formation_dir / "08-route-index.md").read_text(encoding="utf-8")
        n2_rows = [
            row
            for row in read_csv("shared/vocab/data/jlpt-n2-n3-n4-n5.csv")
            if row["level"] == "N2"
        ]
        for row in n2_rows:
            marker = f"| `{row['expression']}` | `{row['reading']}` |"
            self.assertEqual(1, route_index.count(marker), marker)
        self.assertNotIn("unclassified", route_index)
        self.assertNotIn("不适用", route_index)

        knowledge_index = (ROOT / "n2/knowledge/README.md").read_text(encoding="utf-8")
        moji_goi_index = (ROOT / "n2/knowledge/moji-goi/index.md").read_text(encoding="utf-8")
        formation = (ROOT / "n2/knowledge/moji-goi/02-word-formation.md").read_text(encoding="utf-8")
        self.assertIn("moji-goi/word-formation/index.md", knowledge_index)
        self.assertIn("word-formation/index.md", moji_goi_index)
        self.assertIn("word-formation/index.md", formation)

    def test_vocab_recall_log_schema_and_values(self):
        rows = n2_builder.load_vocab_recall_rows()
        self.assertEqual(n2_builder.VOCAB_RECALL_FIELDS, n2_builder.vocab_recall_header())
        self.assertEqual([], n2_builder.audit_vocab_recall_rows(rows))

        invalid = [{
            "date": "2026-07-10",
            "expression": "圧縮",
            "reading": "あっしゅく",
            "primary_route": "kanji_compound",
            "test_type": "meaning_recall",
            "interval_days": "5",
            "result": "maybe",
            "error_type": "none",
            "note": "",
        }]
        issues = n2_builder.audit_vocab_recall_rows(invalid)
        self.assertTrue(any("interval_days" in issue for issue in issues))
        self.assertTrue(any("invalid result" in issue for issue in issues))


if __name__ == "__main__":
    unittest.main()
