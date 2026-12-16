import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import build_vocab  # noqa: E402
import check_all  # noqa: E402


class NihongoCompassTest(unittest.TestCase):
    def test_full_repo_contract_and_links(self):
        self.assertEqual([], check_all.validate_all())

    def test_vocab_is_synced_and_clean(self):
        self.assertEqual([], build_vocab.build_all(check_only=True))
        n2_rows = build_vocab.load_csv(ROOT / "vocab/data/n2-core.csv")
        foundation_rows = build_vocab.load_csv(ROOT / "vocab/data/foundation-n5-n3.csv")
        self.assertGreaterEqual(len(n2_rows), 250)
        self.assertGreaterEqual(len(foundation_rows), 3500)
        # Ensure N5 greetings never leak into N2 core
        n2_exprs = {r["expression"] for r in n2_rows}
        for bad in ("おはよう", "こんばんは", "さようなら", "じゃんけん"):
            self.assertNotIn(bad, n2_exprs)

    def test_key_linguistic_fixes_preserved(self):
        g01 = (ROOT / "grammar/01-time-point-and-sequence.md").read_text(encoding="utf-8")
        g03 = (ROOT / "grammar/03-condition-assumption-regardless.md").read_text(encoding="utf-8")
        g06 = (ROOT / "grammar/06-tendency-conjecture-difficulty.md").read_text(encoding="utf-8")
        m02 = (ROOT / "moji-goi/02-affixes-morphemes.md").read_text(encoding="utf-8")
        k01 = (ROOT / "keigo/01-actor-relationship.md").read_text(encoding="utf-8")

        self.assertIn("休むことなく", g01)
        self.assertNotIn("投(な)げ出(で)す", g03)
        self.assertIn("病気(びょうき)**がち**", g06)
        self.assertIn("残(のこ)っている**のではあるまいか**", g06)
        self.assertIn("反時計回(はんとけいまわ)り", m02)
        self.assertNotIn("反時計回り | はんどけいまわり", m02)
        self.assertIn("田中(たなか)はただ今(いま)席(せき)を外(はず)しております", k01)


if __name__ == "__main__":
    unittest.main()
