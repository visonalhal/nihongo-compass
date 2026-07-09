import csv
import re
import unittest
from pathlib import Path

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


if __name__ == "__main__":
    unittest.main()
