import unittest

from shared.vocab.scripts.vocab.classify import (
    classify_inflection_type,
    classify_semantic_group,
    classify_study_domain,
    guess_pos,
    refine_semantic_group,
)


class VocabClassifyFastTest(unittest.TestCase):
    def test_existence_verb_is_not_noun(self):
        meaning = "(humble) to be (animate), to exist"
        pos = guess_pos("居る", "いる", meaning)

        self.assertEqual(pos, "动词")
        self.assertEqual(classify_inflection_type("居る", "いる", meaning, pos), "一段动词")

    def test_godan_ru_exception_for_chiru(self):
        meaning = "to fall, to scatter (e.g., blossoms)"
        pos = guess_pos("散る", "ちる", meaning)

        self.assertEqual(pos, "动词")
        self.assertEqual(classify_inflection_type("散る", "ちる", meaning, pos), "五段动词")

    def test_inspection_is_exam_work_not_action_verb(self):
        meaning = "inspection, examination"
        pos = guess_pos("検査", "けんさ", meaning)
        domain = classify_study_domain("検査", "けんさ", meaning, pos, "阅读抽象词")

        self.assertEqual(pos, "名词")
        self.assertEqual(domain, "学校/考试/公司/职场/服务")
        self.assertEqual(classify_semantic_group("検査", "けんさ", meaning, pos, "", domain), "考试作业")

    def test_action_nouns_are_suru_nouns_not_plain_nouns(self):
        cases = [
            ("確認", "かくにん", "affirmation, confirmation", "感知认知"),
            ("解決", "かいけつ", "settlement, solution, resolution", "应对解决"),
            ("努力", "どりょく", "great effort, exertion, endeavor", "应对解决"),
            ("決定", "けってい", "decision, determination", "规则责任"),
            ("修理", "しゅうり", "repairing, mending", "加工整理"),
        ]

        for expression, reading, meaning, group in cases:
            with self.subTest(expression=expression):
                pos = guess_pos(expression, reading, meaning)
                inflection = classify_inflection_type(expression, reading, meaning, pos)
                domain = classify_study_domain(expression, reading, meaning, pos, "阅读抽象词")

                self.assertEqual(pos, "する名词")
                self.assertEqual(inflection, "する名词")
                self.assertEqual(domain, "动作动词")
                coarse_group = classify_semantic_group(expression, reading, meaning, pos, inflection, domain)
                self.assertEqual(refine_semantic_group(expression, reading, meaning, domain, coarse_group), group)

    def test_refines_large_learning_groups(self):
        cases = [
            ("修理", "しゅうり", "repairing, mending", "动作动词", "手部操作", "加工整理"),
            ("協力", "きょうりょく", "cooperation, collaboration", "动作动词", "社会行为", "协作参加"),
            ("制限", "せいげん", "restriction, limitation", "动作动词", "社会行为", "规则责任"),
            ("乾く", "かわく", "to get dry", "动作动词", "自然变化", "自然物理变化"),
            ("続く", "つづく", "to be continued", "动作动词", "自然变化", "状态持续变化"),
            ("文字", "もじ", "letter, character", "阅读抽象词/因果/变化/评价/比较", "语言文本", "语言单位"),
            ("秒", "びょう", "second", "时间/数字/交通/购物/餐饮", "时间日期", "时长频率"),
        ]

        for expression, reading, meaning, domain, parent, refined in cases:
            with self.subTest(expression=expression):
                self.assertEqual(refine_semantic_group(expression, reading, meaning, domain, parent), refined)

    def test_post_release_sweep_classification_fixes(self):
        sewa_pos = guess_pos("世話", "せわする", "looking after; to look after")
        sewa_domain = classify_study_domain("世話", "せわする", "looking after; to look after", sewa_pos, "人际沟通/情绪/态度")
        self.assertEqual(sewa_domain, "人际/沟通/情绪/态度")
        self.assertEqual(
            classify_semantic_group("世話", "せわする", "looking after; to look after", sewa_pos, "する名词", sewa_domain),
            "关系交往",
        )

        self.assertEqual(
            refine_semantic_group("字", "じ", "letter; character", "阅读抽象词/因果/变化/评价/比较", "语言文本"),
            "语言单位",
        )

        kanji_pos = guess_pos("漢字", "かんじ", "kanji; Chinese character")
        kanji_domain = classify_study_domain("漢字", "かんじ", "kanji; Chinese character", kanji_pos, "阅读抽象词")
        self.assertEqual(kanji_domain, "阅读抽象词/因果/变化/评价/比较")
        self.assertEqual(
            classify_semantic_group("漢字", "かんじ", "kanji; Chinese character", kanji_pos, "", kanji_domain),
            "语言单位",
        )

        for expression, reading, meaning in [
            ("人物", "じんぶつ", "character, personality, talented man"),
            ("方々", "かたがた", "persons"),
        ]:
            with self.subTest(expression=expression):
                pos = guess_pos(expression, reading, meaning)
                domain = classify_study_domain(expression, reading, meaning, pos, "人际沟通/情绪/态度")
                self.assertEqual(domain, "人际/沟通/情绪/态度")
                self.assertEqual(classify_semantic_group(expression, reading, meaning, pos, "", domain), "称呼人物")


if __name__ == "__main__":
    unittest.main()
