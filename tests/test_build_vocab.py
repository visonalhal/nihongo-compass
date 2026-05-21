import contextlib
import io
import unittest
import tempfile
from pathlib import Path

import scripts.build_vocab as build_vocab
from scripts.build_vocab import (
    audit_study_entries,
    build_entries,
    check,
    display_zh,
    is_suspicious_zh,
    render_all_words,
    render_pos_word_list,
    render_study_page,
    table_rows,
    translate_meaning,
)


class BuildVocabTest(unittest.TestCase):
    def minimal_entry(self, expression, reading, meaning_en, meaning_zh, study_domain, semantic_group):
        return {
            "level": "N5",
            "seen_in_levels": "N5",
            "expression": expression,
            "reading": reading,
            "meaning_en": meaning_en,
            "meaning_zh": meaning_zh,
            "pos_guess": "名词",
            "inflection_type": "",
            "study_domain": study_domain,
            "semantic_group": semantic_group,
            "scene": "阅读抽象词",
            "subcategory": "",
            "priority": "1",
            "source": "test",
            "needs_review": "no",
        }

    def test_dedupes_to_lowest_level_and_keeps_seen_levels(self):
        rows_by_level = {
            "N3": [
                {
                    "expression": "学校",
                    "reading": "がっこう",
                    "meaning": "school",
                    "tags": "JLPT JLPT_3",
                    "guid": "n3-school",
                }
            ],
            "N5": [
                {
                    "expression": "学校",
                    "reading": "がっこう",
                    "meaning": "school",
                    "tags": "JLPT JLPT_5",
                    "guid": "n5-school",
                }
            ],
        }

        entries = build_entries(rows_by_level)

        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0]["level"], "N5")
        self.assertEqual(entries[0]["seen_in_levels"], "N5,N3")

    def test_assigns_scene_pos_and_reviewable_chinese_meaning(self):
        rows_by_level = {
            "N3": [
                {
                    "expression": "会議",
                    "reading": "かいぎ",
                    "meaning": "meeting, conference",
                    "tags": "JLPT JLPT_3",
                    "guid": "meeting",
                },
                {
                    "expression": "食べる",
                    "reading": "たべる",
                    "meaning": "to eat",
                    "tags": "JLPT JLPT_5",
                    "guid": "eat",
                },
            ]
        }

        entries = build_entries(rows_by_level)
        by_expression = {entry["expression"]: entry for entry in entries}

        self.assertEqual(by_expression["会議"]["scene"], "公司/职场/敬语")
        self.assertEqual(by_expression["会議"]["study_domain"], "学校/考试/公司/职场/服务")
        self.assertEqual(by_expression["食べる"]["pos_guess"], "动词")
        self.assertEqual(by_expression["食べる"]["inflection_type"], "一段动词")
        self.assertTrue(by_expression["会議"]["meaning_zh"])
        self.assertEqual(by_expression["会議"]["needs_review"], "yes")

    def test_classifies_verb_and_adjective_inflection_types(self):
        rows_by_level = {
            "N5": [
                {"expression": "食べる", "reading": "たべる", "meaning": "to eat", "tags": "", "guid": "eat"},
                {"expression": "書く", "reading": "かく", "meaning": "to write", "tags": "", "guid": "write"},
                {"expression": "する", "reading": "する", "meaning": "to do", "tags": "", "guid": "do"},
                {"expression": "勉強", "reading": "べんきょう (する)", "meaning": "study", "tags": "", "guid": "study"},
                {"expression": "来る", "reading": "くる", "meaning": "to come", "tags": "", "guid": "come"},
                {"expression": "高い", "reading": "たかい", "meaning": "high, expensive", "tags": "", "guid": "high"},
                {"expression": "静か", "reading": "しずか", "meaning": "quiet", "tags": "", "guid": "quiet"},
                {"expression": "お手洗い", "reading": "おてあらい", "meaning": "toilet, restroom", "tags": "", "guid": "restroom"},
            ]
        }

        entries = build_entries(rows_by_level)
        by_expression = {entry["expression"]: entry for entry in entries}

        self.assertEqual(by_expression["食べる"]["pos_guess"], "动词")
        self.assertEqual(by_expression["食べる"]["inflection_type"], "一段动词")
        self.assertEqual(by_expression["書く"]["inflection_type"], "五段动词")
        self.assertEqual(by_expression["する"]["inflection_type"], "する动词")
        self.assertEqual(by_expression["勉強"]["pos_guess"], "する名词")
        self.assertEqual(by_expression["勉強"]["inflection_type"], "する名词")
        self.assertEqual(by_expression["来る"]["inflection_type"], "来る")
        self.assertEqual(by_expression["高い"]["pos_guess"], "形容词")
        self.assertEqual(by_expression["高い"]["inflection_type"], "い形容词")
        self.assertEqual(by_expression["静か"]["pos_guess"], "形容词")
        self.assertEqual(by_expression["静か"]["inflection_type"], "な形容词")
        self.assertNotEqual(by_expression["お手洗い"]["pos_guess"], "形容词")

    def test_assigns_semantic_groups_for_study_pages(self):
        rows_by_level = {
            "N5": [
                {"expression": "お母さん", "reading": "おかあさん", "meaning": "mother", "tags": "", "guid": "mother"},
                {"expression": "お父さん", "reading": "おとうさん", "meaning": "father", "tags": "", "guid": "father"},
                {"expression": "妹", "reading": "いもうと", "meaning": "younger sister", "tags": "", "guid": "sister"},
                {"expression": "姉", "reading": "あね", "meaning": "older sister", "tags": "", "guid": "older-sister"},
                {"expression": "医者", "reading": "いしゃ", "meaning": "doctor", "tags": "", "guid": "doctor"},
                {"expression": "病院", "reading": "びょういん", "meaning": "hospital", "tags": "", "guid": "hospital"},
                {"expression": "薬", "reading": "くすり", "meaning": "medicine", "tags": "", "guid": "medicine"},
                {"expression": "先生", "reading": "せんせい", "meaning": "teacher, professor", "tags": "", "guid": "teacher"},
                {"expression": "学生", "reading": "がくせい", "meaning": "student", "tags": "", "guid": "student"},
                {"expression": "学校", "reading": "がっこう", "meaning": "school", "tags": "", "guid": "school"},
            ],
            "N4": [
                {"expression": "公務員", "reading": "こうむいん", "meaning": "government worker, public servant", "tags": "", "guid": "public-servant"},
                {"expression": "運転手", "reading": "うんてんしゅ", "meaning": "driver, chauffeur", "tags": "", "guid": "driver"},
            ],
            "N3": [
                {"expression": "歌手", "reading": "かしゅ", "meaning": "singer", "tags": "", "guid": "singer"},
            ],
        }

        entries = build_entries(rows_by_level)
        by_expression = {entry["expression"]: entry for entry in entries}

        for expression in ["お母さん", "お父さん", "妹", "姉"]:
            self.assertEqual(by_expression[expression]["semantic_group"], "家族称谓")
        for expression in ["医者", "病院", "薬"]:
            self.assertEqual(by_expression[expression]["semantic_group"], "医疗健康")
        self.assertEqual(by_expression["先生"]["semantic_group"], "学生教师")
        self.assertEqual(by_expression["学生"]["semantic_group"], "学生教师")
        self.assertEqual(by_expression["学校"]["semantic_group"], "学校场所")
        for expression in ["公務員", "運転手", "歌手"]:
            self.assertEqual(by_expression[expression]["semantic_group"], "职业身份")

        self.assertEqual(by_expression["妹"]["meaning_zh"], "妹妹")
        self.assertEqual(by_expression["お母さん"]["meaning_zh"], "母亲")

    def test_translation_keywords_do_not_match_inside_unrelated_words(self):
        rows_by_level = {
            "N5": [
                {
                    "expression": "警官",
                    "reading": "けいかん",
                    "meaning": "police officer",
                    "tags": "JLPT JLPT_5",
                    "guid": "police",
                }
            ]
        }

        entries = build_entries(rows_by_level)

        self.assertEqual(entries[0]["meaning_zh"], "警察；警官")

    def test_scene_keywords_do_not_match_inside_unrelated_words(self):
        rows_by_level = {
            "N5": [
                {
                    "expression": "パン",
                    "reading": "パン",
                    "meaning": "bread",
                    "tags": "JLPT JLPT_5",
                    "guid": "bread",
                }
            ]
        }

        entries = build_entries(rows_by_level)

        self.assertEqual(entries[0]["scene"], "购物/餐厅/服务")

    def test_renders_full_word_list_grouped_by_part_of_speech(self):
        rows_by_level = {
            "N5": [
                {
                    "expression": "食べる",
                    "reading": "たべる",
                    "meaning": "to eat",
                    "tags": "JLPT JLPT_5",
                    "guid": "eat",
                },
                {
                    "expression": "学校",
                    "reading": "がっこう",
                    "meaning": "school",
                    "tags": "JLPT JLPT_5",
                    "guid": "school",
                },
            ]
        }
        entries = build_entries(rows_by_level)

        markdown = render_pos_word_list(entries)

        self.assertIn("# N3/N4/N5 全量词表：按词性分类", markdown)
        self.assertIn("## 动词", markdown)
        self.assertIn("### 一段动词", markdown)
        self.assertIn("## 名词", markdown)
        self.assertLess(markdown.index("## 动词"), markdown.index("## 名词"))
        self.assertIn("| 食べる | たべる |", markdown)
        self.assertIn("| 学校 | がっこう |", markdown)
        self.assertNotIn("| 英文 |", markdown)
        self.assertNotIn("to eat", markdown)

    def test_detects_suru_nouns_before_plain_nouns_or_verbs(self):
        rows_by_level = {
            "N5": [
                {
                    "expression": "勉強",
                    "reading": "べんきょう (する)",
                    "meaning": "study",
                    "tags": "JLPT JLPT_5",
                    "guid": "study",
                }
            ]
        }

        entries = build_entries(rows_by_level)

        self.assertEqual(entries[0]["pos_guess"], "する名词")

    def test_display_zh_translates_english_review_fragments(self):
        entry = {"meaning_zh": "听见；听；待校对:to ask"}

        self.assertEqual(display_zh(entry), "听见；听；询问")

    def test_translate_meaning_uses_translation_cache_for_real_chinese(self):
        self.assertEqual(translate_meaning("to eat", {"to eat": "吃"}), "吃")

    def test_suspicious_translation_patterns_are_blocked(self):
        self.assertTrue(is_suspicious_zh("record, minutes, document", "记录；分钟镜子不当行为守财奴悲惨的不幸味噌想念薄雾错误误会护城河移动电话模型中等现代修改水分模具"))
        self.assertTrue(is_suspicious_zh("counter for small items", "小件物品柜台"))
        self.assertTrue(is_suspicious_zh("to run", "运行"))
        self.assertTrue(is_suspicious_zh("back (of body)", "回来"))
        self.assertTrue(is_suspicious_zh("mouse, rat", "鼠标；老鼠"))
        self.assertTrue(is_suspicious_zh("publication, issue", "出版；问题"))
        self.assertTrue(is_suspicious_zh("thesis, paper", "论文；纸"))
        self.assertTrue(is_suspicious_zh("right, privilege", "对；特权"))
        self.assertTrue(is_suspicious_zh("charm, fascination, appeal", "魅力；着迷；上诉"))
        self.assertTrue(is_suspicious_zh("vacancy, opening, space", "空缺；开幕；空间"))
        self.assertTrue(is_suspicious_zh("cause, reason, fault", "原因；理由；故障"))
        self.assertTrue(is_suspicious_zh("faults, defect, weakness", "故障；缺陷；弱点"))
        self.assertTrue(is_suspicious_zh("globe, sphere, ball", "地球仪；球体；球"))
        self.assertTrue(is_suspicious_zh("(small) table, tray, meal", "表；托盘；饭"))
        self.assertTrue(is_suspicious_zh("shirt, business shirt", "衬衫；业务"))
        self.assertTrue(is_suspicious_zh("penalty, sentence, punishment", "处罚；句子；惩罚"))
        self.assertTrue(is_suspicious_zh("(in) charge", "收费"))
        self.assertTrue(is_suspicious_zh("mere, sole, plain", "仅仅；鞋底；普通的"))
        self.assertTrue(is_suspicious_zh("sound, note", "声音；注释"))
        self.assertTrue(is_suspicious_zh("humor, temper, mood", "幽默；脾气；心情"))
        self.assertTrue(is_suspicious_zh("language study", "学习"))
        self.assertTrue(is_suspicious_zh("study, den", "学习；书房"))
        self.assertTrue(is_suspicious_zh("scholarship, study, learning", "奖学金；学习"))
        self.assertTrue(is_suspicious_zh("term (school)", "术语"))
        self.assertTrue(is_suspicious_zh("period, term", "期间；术语"))
        self.assertTrue(is_suspicious_zh("deadline, term", "截止日期；术语"))
        self.assertTrue(is_suspicious_zh("credit (for a course in school); unit, denomination", "信用；单位；教派"))
        self.assertTrue(is_suspicious_zh("success, passing (e.g., exam)", "成功；路过"))
        self.assertTrue(is_suspicious_zh("first class, very good", "课、班级；非常好"))
        self.assertFalse(is_suspicious_zh("to run", "跑；行驶"))
        self.assertFalse(is_suspicious_zh("humor", "幽默"))
        self.assertFalse(is_suspicious_zh("scholarship", "奖学金"))

    def test_known_bad_meanings_are_overridden_and_not_leaked(self):
        rows_by_level = {
            "N5": [
                {"expression": "バス", "reading": "バス", "meaning": "bus; bath; bass", "tags": "", "guid": "bus"},
                {"expression": "走る", "reading": "はしる", "meaning": "to run", "tags": "", "guid": "run"},
                {"expression": "死ぬ", "reading": "しぬ", "meaning": "to die", "tags": "", "guid": "die"},
                {"expression": "背中", "reading": "せなか", "meaning": "back (of body)", "tags": "", "guid": "back"},
                {"expression": "～個", "reading": "～こ", "meaning": "counter for small items (e.g., fruits, cups)", "tags": "", "guid": "ko"},
                {"expression": "～人", "reading": "～にん", "meaning": "counter for people", "tags": "", "guid": "nin"},
            ],
            "N3": [
                {"expression": "駆ける", "reading": "かける", "meaning": "to run", "tags": "", "guid": "dash"},
                {"expression": "帰宅", "reading": "きたく", "meaning": "returning home", "tags": "", "guid": "home"},
                {"expression": "具体", "reading": "ぐたい", "meaning": "concrete, tangible, material", "tags": "", "guid": "concrete"},
                {"expression": "手段", "reading": "しゅだん", "meaning": "means, way, measure", "tags": "", "guid": "means"},
                {"expression": "方法", "reading": "ほうほう", "meaning": "method, means, technique", "tags": "", "guid": "method"},
                {"expression": "鼠", "reading": "ねずみ", "meaning": "mouse, rat", "tags": "", "guid": "mouse"},
                {"expression": "機嫌", "reading": "きげん", "meaning": "humor, temper, mood", "tags": "", "guid": "mood"},
            ],
        }

        entries = build_entries(rows_by_level)
        by_expression = {entry["expression"]: entry for entry in entries}

        self.assertEqual(by_expression["バス"]["meaning_zh"], "公交车；巴士")
        self.assertEqual(by_expression["走る"]["meaning_zh"], "跑；行驶")
        self.assertEqual(by_expression["駆ける"]["meaning_zh"], "跑；奔跑")
        self.assertEqual(by_expression["死ぬ"]["meaning_zh"], "死；死亡")
        self.assertEqual(by_expression["背中"]["meaning_zh"], "背部；后背")
        self.assertEqual(by_expression["帰宅"]["meaning_zh"], "回家")
        self.assertEqual(by_expression["具体"]["meaning_zh"], "具体")
        self.assertEqual(by_expression["手段"]["meaning_zh"], "手段；方法")
        self.assertEqual(by_expression["方法"]["meaning_zh"], "方法；办法")
        self.assertEqual(by_expression["鼠"]["meaning_zh"], "老鼠")
        self.assertEqual(by_expression["機嫌"]["meaning_zh"], "心情；情绪；脾气")
        self.assertEqual(by_expression["～個"]["meaning_zh"], "个；小物品量词")
        self.assertEqual(by_expression["～人"]["meaning_zh"], "人；人数/国籍后缀")

        markdown = table_rows(entries)
        self.assertNotIn("柜台", markdown)
        self.assertNotIn("运行", markdown)
        self.assertNotIn("回来", markdown)
        self.assertNotIn("鼠标", markdown)

    def test_high_risk_machine_translations_are_overridden(self):
        rows_by_level = {
            "N5": [
                {"expression": "有る", "reading": "ある", "meaning": "to be, to have", "tags": "", "guid": "aru"},
                {"expression": "軽い", "reading": "かるい", "meaning": "light, non-serious, minor", "tags": "", "guid": "karui"},
                {"expression": "文章", "reading": "ぶんしょう", "meaning": "sentence, text", "tags": "", "guid": "bunsho"},
                {"expression": "テーブル", "reading": "テーブル", "meaning": "table", "tags": "", "guid": "table"},
                {"expression": "電気", "reading": "でんき", "meaning": "electricity, (electric) light", "tags": "", "guid": "denki"},
                {"expression": "細い", "reading": "ほそい", "meaning": "thin, slender, fine", "tags": "", "guid": "hosoi"},
                {"expression": "ワイシャツ", "reading": "ワイシャツ", "meaning": "shirt, business shirt", "tags": "", "guid": "shirt"},
            ],
            "N4": [
                {"expression": "忘れ物", "reading": "わすれもの", "meaning": "lost article, something forgotten", "tags": "", "guid": "wasuremono"},
                {"expression": "利用", "reading": "りよう", "meaning": "use, utilization", "tags": "", "guid": "riyo"},
                {"expression": "使用", "reading": "しよう", "meaning": "use, application, employment", "tags": "", "guid": "shiyo"},
                {"expression": "会議", "reading": "かいぎ", "meaning": "business meeting; conference", "tags": "", "guid": "meeting"},
                {"expression": "用", "reading": "よう", "meaning": "errand, task, business (to take care of)", "tags": "", "guid": "yo"},
                {"expression": "用事", "reading": "ようじ", "meaning": "business to take care of; tasks; errands", "tags": "", "guid": "yoji"},
                {"expression": "水道", "reading": "すいどう", "meaning": "water service, water line", "tags": "", "guid": "suido"},
                {"expression": "プレゼント", "reading": "プレゼント", "meaning": "present, gift", "tags": "", "guid": "present"},
            ],
            "N3": [
                {"expression": "発行", "reading": "はっこう", "meaning": "publication, issue", "tags": "", "guid": "hakko"},
                {"expression": "刊行", "reading": "かんこう", "meaning": "publication, issue", "tags": "", "guid": "kanko"},
                {"expression": "論文", "reading": "ろんぶん", "meaning": "thesis, paper", "tags": "", "guid": "ronbun"},
                {"expression": "権利", "reading": "けんり", "meaning": "right, privilege", "tags": "", "guid": "kenri"},
                {"expression": "魅力", "reading": "みりょく", "meaning": "charm, fascination, appeal", "tags": "", "guid": "miryoku"},
                {"expression": "悪口", "reading": "わるくち", "meaning": "abuse, insult, slander", "tags": "", "guid": "warukuchi"},
                {"expression": "検討", "reading": "けんとう", "meaning": "consideration, examination, investigation", "tags": "", "guid": "kento"},
                {"expression": "教授", "reading": "きょうじゅ", "meaning": "teaching, instruction, professor", "tags": "", "guid": "kyoju"},
                {"expression": "土", "reading": "つち", "meaning": "earth, soil", "tags": "", "guid": "tsuchi"},
                {"expression": "土地", "reading": "とち", "meaning": "plot of land, lot, soil", "tags": "", "guid": "tochi"},
                {"expression": "害", "reading": "がい", "meaning": "harm, damage", "tags": "", "guid": "gai"},
                {"expression": "容易", "reading": "ようい", "meaning": "easy, simple, plain", "tags": "", "guid": "yoi"},
                {"expression": "発表", "reading": "はっぴょう", "meaning": "announcement, publication, presentation", "tags": "", "guid": "happyo"},
                {"expression": "空き", "reading": "あき", "meaning": "vacancy, opening, space", "tags": "", "guid": "aki"},
                {"expression": "精巧", "reading": "せいこう", "meaning": "elaborate, delicate, exquisite", "tags": "", "guid": "seiko"},
                {"expression": "罪", "reading": "つみ", "meaning": "crime, fault, indiscretion", "tags": "", "guid": "tsumi"},
                {"expression": "沖", "reading": "おき", "meaning": "open sea", "tags": "", "guid": "oki"},
                {"expression": "判", "reading": "はん", "meaning": "size, edition, judgment", "tags": "", "guid": "han"},
                {"expression": "損害", "reading": "そんがい", "meaning": "damage, loss", "tags": "", "guid": "songai"},
                {"expression": "被害", "reading": "ひがい", "meaning": "damage, injury, harm", "tags": "", "guid": "higai"},
                {"expression": "ちょうだい", "reading": "ちょうだい", "meaning": "please do for me, please give me", "tags": "", "guid": "chodai"},
                {"expression": "品", "reading": "しな", "meaning": "thing, article, goods", "tags": "", "guid": "shina"},
                {"expression": "私用", "reading": "しよう", "meaning": "personal use, private business", "tags": "", "guid": "shiyo-private"},
                {"expression": "研究室", "reading": "けんきゅうしつ", "meaning": "laboratory, professor's office", "tags": "", "guid": "kenkyushitsu"},
                {"expression": "活用", "reading": "かつよう", "meaning": "conjugation, practical use", "tags": "", "guid": "katsuyo"},
                {"expression": "陸", "reading": "りく", "meaning": "land, shore", "tags": "", "guid": "riku"},
                {"expression": "脂", "reading": "あぶら", "meaning": "fat, grease", "tags": "", "guid": "abura"},
                {"expression": "訴える", "reading": "うったえる", "meaning": "to complain, to appeal, to sue", "tags": "", "guid": "uttaeru"},
                {"expression": "地", "reading": "ち", "meaning": "earth", "tags": "", "guid": "chi"},
                {"expression": "所為", "reading": "せい", "meaning": "cause, reason, fault", "tags": "", "guid": "sei"},
                {"expression": "欠点", "reading": "けってん", "meaning": "faults, defect, weakness", "tags": "", "guid": "ketten"},
                {"expression": "欠陥", "reading": "けっかん", "meaning": "defect, fault, deficiency", "tags": "", "guid": "kekkan"},
                {"expression": "粗", "reading": "あら", "meaning": "defect, flaw, fault", "tags": "", "guid": "ara"},
                {"expression": "球", "reading": "きゅう", "meaning": "globe, sphere, ball", "tags": "", "guid": "kyu"},
                {"expression": "職", "reading": "しょく", "meaning": "employment", "tags": "", "guid": "shoku"},
                {"expression": "膳", "reading": "ぜん", "meaning": "(small) table, tray, meal", "tags": "", "guid": "zen"},
                {"expression": "尤も", "reading": "もっとも", "meaning": "quite right, plausible, natural", "tags": "", "guid": "mottomo"},
                {"expression": "灯", "reading": "ひ", "meaning": "light", "tags": "", "guid": "hi"},
                {"expression": "継ぐ", "reading": "つぐ", "meaning": "to succeed (someone in a business or inheritance)", "tags": "", "guid": "tsugu"},
                {"expression": "企業", "reading": "きぎょう", "meaning": "industry, business, undertaking", "tags": "", "guid": "kigyo"},
                {"expression": "名刺", "reading": "めいし", "meaning": "business card", "tags": "", "guid": "meishi"},
                {"expression": "営業", "reading": "えいぎょう", "meaning": "business, trade, management", "tags": "", "guid": "eigyo"},
                {"expression": "職業", "reading": "しょくぎょう", "meaning": "occupation, business", "tags": "", "guid": "shokugyo"},
                {"expression": "商売", "reading": "しょうばい", "meaning": "trade, business, commerce", "tags": "", "guid": "shobai"},
                {"expression": "刑", "reading": "けい", "meaning": "penalty, sentence, punishment", "tags": "", "guid": "kei"},
                {"expression": "床", "reading": "ゆか", "meaning": "floor", "tags": "", "guid": "yuka"},
                {"expression": "原", "reading": "はら", "meaning": "field, plain", "tags": "", "guid": "hara"},
                {"expression": "唯", "reading": "ただ", "meaning": "mere, sole, plain", "tags": "", "guid": "tada"},
                {"expression": "地味", "reading": "じみ", "meaning": "quiet, plain, conservative", "tags": "", "guid": "jimi"},
                {"expression": "貢献", "reading": "こうけん", "meaning": "contribution, services", "tags": "", "guid": "koken"},
                {"expression": "現在", "reading": "げんざい", "meaning": "now, present, current", "tags": "", "guid": "genzai"},
                {"expression": "奨学金", "reading": "しょうがくきん", "meaning": "scholarship", "tags": "", "guid": "scholarship"},
                {"expression": "期間", "reading": "きかん", "meaning": "period, term", "tags": "", "guid": "period"},
                {"expression": "期限", "reading": "きげん", "meaning": "deadline, term", "tags": "", "guid": "deadline"},
                {"expression": "音", "reading": "おと", "meaning": "sound, note", "tags": "", "guid": "oto"},
                {"expression": "物音", "reading": "ものおと", "meaning": "sounds", "tags": "", "guid": "monooto"},
                {"expression": "担当", "reading": "たんとう", "meaning": "(in) charge", "tags": "", "guid": "tanto"},
                {"expression": "料金", "reading": "りょうきん", "meaning": "fee, charge, fare", "tags": "", "guid": "ryokin"},
                {"expression": "話題", "reading": "わだい", "meaning": "topic, subject", "tags": "", "guid": "wadai"},
                {"expression": "対象", "reading": "たいしょう", "meaning": "target, object, subject", "tags": "", "guid": "taisho"},
                {"expression": "科目", "reading": "かもく", "meaning": "(school) subject, curriculum, course", "tags": "", "guid": "kamoku"},
                {"expression": "課題", "reading": "かだい", "meaning": "subject, theme, task", "tags": "", "guid": "kadai"},
                {"expression": "内容", "reading": "ないよう", "meaning": "subject, contents, detail", "tags": "", "guid": "naiyo"},
                {"expression": "題", "reading": "だい", "meaning": "title, subject, theme", "tags": "", "guid": "dai"},
                {"expression": "鳴く", "reading": "なく", "meaning": "to make sound (animal)", "tags": "", "guid": "naku"},
            ],
        }

        entries = build_entries(rows_by_level)
        by_expression = {entry["expression"]: entry for entry in entries}
        expected = {
            "有る": "有；存在",
            "軽い": "轻；轻微；轻松",
            "文章": "文章；句子；文本",
            "テーブル": "桌子；餐桌",
            "電気": "电；电灯；电力",
            "細い": "细；细长",
            "ワイシャツ": "衬衫；白衬衫",
            "忘れ物": "遗忘物；忘带的东西",
            "利用": "利用；使用",
            "使用": "使用；应用",
            "会議": "会议；会谈",
            "用": "事情；差事；任务",
            "用事": "事情；差事；任务",
            "水道": "自来水；水管",
            "プレゼント": "礼物",
            "発行": "发行；发布；刊行",
            "刊行": "刊行；出版",
            "論文": "论文；学术论文",
            "権利": "权利",
            "魅力": "魅力；吸引力",
            "悪口": "坏话；恶语；骂人话",
            "検討": "讨论；研究；审议",
            "教授": "教授；教学",
            "土": "土；土壤",
            "土地": "土地；地皮",
            "害": "害处；危害",
            "容易": "容易；简单",
            "発表": "发表；发布；公布",
            "空き": "空位；空闲；空隙",
            "精巧": "精巧；精致",
            "罪": "罪；罪过",
            "沖": "海上；海面；远海",
            "判": "版；开本；判定",
            "損害": "损害；损失",
            "被害": "受害；损害",
            "ちょうだい": "请给我；请……",
            "品": "物品；商品",
            "私用": "私事；私用",
            "研究室": "研究室；实验室；教授办公室",
            "活用": "活用；变形；有效利用",
            "陸": "陆地；陆上",
            "脂": "油脂；脂",
            "訴える": "诉说；控诉；呼吁；起诉",
            "地": "地；地面；土地",
            "所為": "原因；缘故；过错",
            "欠点": "缺点；弱点",
            "欠陥": "缺陷；缺点",
            "粗": "缺点；毛病",
            "球": "球；球体",
            "職": "职业；职位",
            "膳": "小饭桌；托盘；一餐",
            "尤も": "很有道理；理所当然",
            "灯": "灯；灯火；光亮",
            "継ぐ": "继承；接替",
            "企業": "企业；事业",
            "名刺": "名片",
            "営業": "营业；销售；经营",
            "職業": "职业",
            "商売": "买卖；生意；商业",
            "刑": "刑罚；处罚",
            "床": "地板",
            "原": "原野；平原",
            "唯": "只是；仅仅；唯一",
            "地味": "朴素；低调；不显眼",
            "貢献": "贡献",
            "現在": "现在；当前",
            "奨学金": "奖学金",
            "期間": "期间；期限",
            "期限": "期限；截止日期",
            "音": "声音；音符",
            "物音": "响声；动静",
            "担当": "负责；担当",
            "料金": "费用；票价",
            "話題": "话题",
            "対象": "对象；目标",
            "科目": "科目；课程",
            "課題": "课题；任务",
            "内容": "内容；详情",
            "題": "题目；标题；主题",
            "鳴く": "鸣叫；动物叫",
        }
        for expression, meaning_zh in expected.items():
            self.assertEqual(by_expression[expression]["meaning_zh"], meaning_zh)

        markdown = table_rows(entries)
        for bad_fragment in [
            "问题",
            "论文；纸",
            "对；特权",
            "魅力；着迷；上诉",
            "滥用；侮辱",
            "考试；调查",
            "光；不严肃",
            "使用）；应用；就业",
            "地球；土壤",
            "地块；很多",
            "开幕",
            "犯罪；故障",
            "教授、办公室",
            "丢失的文章",
            "-- ください",
            "东西；文章",
            "成为；拥有",
            "原因；理由；故障",
            "故障；缺陷",
            "地球仪",
            "表；托盘；饭",
            "衬衫；业务",
            "处罚；句子",
            "收费",
            "鞋底",
            "声音；注释",
            "幽默；脾气；心情",
            "期间；术语",
            "截止日期；术语",
        ]:
            self.assertNotIn(bad_fragment, markdown)

    def test_problem_words_are_routed_to_study_domains(self):
        rows_by_level = {
            "N5": [
                {"expression": "兄弟", "reading": "きょうだい", "meaning": "siblings (humble), brothers and sisters", "tags": "", "guid": "siblings"},
                {"expression": "後ろ", "reading": "うしろ", "meaning": "back, behind, rear", "tags": "", "guid": "behind"},
                {"expression": "～冊", "reading": "～さつ", "meaning": "counter for books", "tags": "", "guid": "satsu"},
            ],
            "N4": [
                {"expression": "高校生", "reading": "こうこうせい", "meaning": "high school student", "tags": "", "guid": "student"},
            ],
            "N3": [
                {"expression": "国家", "reading": "こっか", "meaning": "state, country, nation", "tags": "", "guid": "nation"},
                {"expression": "科目", "reading": "かもく", "meaning": "(school) subject, curriculum, course", "tags": "", "guid": "kamoku"},
                {"expression": "課題", "reading": "かだい", "meaning": "subject, theme, task", "tags": "", "guid": "kadai"},
                {"expression": "中学校", "reading": "ちゅうがっこう", "meaning": "junior high school pupil", "tags": "", "guid": "junior-high"},
                {"expression": "予習", "reading": "よしゅう", "meaning": "preparation of lessons (for class)", "tags": "", "guid": "preparation"},
                {"expression": "研究", "reading": "けんきゅう", "meaning": "study, research, investigation", "tags": "", "guid": "research"},
                {"expression": "高校; 高等学校", "reading": "こうこう; こうとうがっこう", "meaning": "high school; senior high school", "tags": "", "guid": "high-school"},
                {"expression": "上等", "reading": "じょうとう", "meaning": "first class, very good", "tags": "", "guid": "first-class"},
                {"expression": "単位", "reading": "たんい", "meaning": "credit (for a course in school); unit, denomination", "tags": "", "guid": "credit"},
                {"expression": "合格", "reading": "ごうかく", "meaning": "success, passing (e.g., exam)", "tags": "", "guid": "pass-exam"},
                {"expression": "学問", "reading": "がくもん", "meaning": "scholarship, study, learning", "tags": "", "guid": "learning"},
                {"expression": "学期", "reading": "がっき", "meaning": "term (school)", "tags": "", "guid": "school-term"},
                {"expression": "専攻", "reading": "せんこう", "meaning": "major subject, special study", "tags": "", "guid": "major"},
                {"expression": "書斎", "reading": "しょさい", "meaning": "study, den", "tags": "", "guid": "den"},
                {"expression": "試し", "reading": "ためし", "meaning": "trial, test", "tags": "", "guid": "trial"},
                {"expression": "語学", "reading": "ごがく", "meaning": "language study", "tags": "", "guid": "language-study"},
                {"expression": "退学", "reading": "たいがく", "meaning": "dropping out of school", "tags": "", "guid": "dropout"},
                {"expression": "通学", "reading": "つうがく", "meaning": "commuting to school", "tags": "", "guid": "commute-school"},
                {"expression": "進学", "reading": "しんがく", "meaning": "going on to university", "tags": "", "guid": "go-on"},
                {"expression": "姉妹", "reading": "しまい", "meaning": "sisters", "tags": "", "guid": "sisters"},
                {"expression": "従兄弟", "reading": "いとこ", "meaning": "cousin (male)", "tags": "", "guid": "cousin"},
                {"expression": "鼠", "reading": "ねずみ", "meaning": "mouse, rat", "tags": "", "guid": "mouse"},
                {"expression": "土", "reading": "つち", "meaning": "earth, soil", "tags": "", "guid": "soil"},
                {"expression": "土地", "reading": "とち", "meaning": "plot of land, lot, soil", "tags": "", "guid": "land"},
                {"expression": "陸", "reading": "りく", "meaning": "land, shore", "tags": "", "guid": "riku"},
                {"expression": "球", "reading": "きゅう", "meaning": "globe, sphere, ball", "tags": "", "guid": "ball"},
                {"expression": "職", "reading": "しょく", "meaning": "employment", "tags": "", "guid": "job"},
            ],
        }

        entries = build_entries(rows_by_level)
        by_expression = {entry["expression"]: entry for entry in entries}

        self.assertEqual(by_expression["国家"]["study_domain"], "阅读抽象词/因果/变化/评价/比较")
        self.assertEqual(by_expression["国家"]["semantic_group"], "组织制度")
        self.assertEqual(by_expression["高校生"]["semantic_group"], "学生教师")
        self.assertEqual(by_expression["科目"]["semantic_group"], "课程学习")
        self.assertEqual(by_expression["課題"]["semantic_group"], "考试作业")
        school_meanings = {
            "中学校": "初中；中学",
            "予習": "预习",
            "研究": "研究；调查",
            "高校; 高等学校": "高中；高级中学",
            "上等": "上等；高级；优秀",
            "単位": "学分；单位",
            "合格": "合格；及格",
            "学問": "学问；学术",
            "学期": "学期",
            "専攻": "专业；专攻",
            "書斎": "书房；书斋",
            "試し": "试验；尝试",
            "語学": "语言学习；外语学习",
            "退学": "退学",
            "通学": "上学；通学",
            "進学": "升学；继续升学",
        }
        for expression, meaning_zh in school_meanings.items():
            self.assertEqual(by_expression[expression]["meaning_zh"], meaning_zh)
        self.assertEqual(by_expression["書斎"]["study_domain"], "生活/身体/家庭/住所")
        self.assertEqual(by_expression["書斎"]["semantic_group"], "住所房间")
        self.assertEqual(by_expression["単位"]["semantic_group"], "课程学习")
        self.assertEqual(by_expression["合格"]["semantic_group"], "考试作业")
        for expression in ["兄弟", "姉妹", "従兄弟"]:
            self.assertEqual(by_expression[expression]["study_domain"], "生活/身体/家庭/住所")
            self.assertEqual(by_expression[expression]["semantic_group"], "家族称谓")
        self.assertEqual(by_expression["～冊"]["study_domain"], "方位/数量/助数词")
        self.assertEqual(by_expression["～冊"]["semantic_group"], "助数词")
        self.assertEqual(by_expression["後ろ"]["study_domain"], "方位/数量/助数词")
        self.assertEqual(by_expression["後ろ"]["semantic_group"], "方位位置")
        self.assertEqual(by_expression["鼠"]["study_domain"], "自然/动物/天气/物品")
        self.assertEqual(by_expression["鼠"]["semantic_group"], "动物")
        for expression in ["土", "土地", "陸"]:
            self.assertEqual(by_expression[expression]["study_domain"], "自然/动物/天气/物品")
            self.assertEqual(by_expression[expression]["semantic_group"], "天气自然")
        self.assertEqual(by_expression["球"]["study_domain"], "自然/动物/天气/物品")
        self.assertEqual(by_expression["球"]["semantic_group"], "物品工具")
        self.assertEqual(by_expression["職"]["study_domain"], "学校/考试/公司/职场/服务")
        self.assertEqual(by_expression["職"]["semantic_group"], "职业身份")

    def test_life_domain_false_positives_are_rerouted(self):
        rows_by_level = {
            "N5": [
                {"expression": "下手", "reading": "へた", "meaning": "unskillful, poor", "tags": "", "guid": "poor"},
                {"expression": "切手", "reading": "きって", "meaning": "postal (postage) stamps", "tags": "", "guid": "stamp"},
                {"expression": "手紙", "reading": "てがみ", "meaning": "letter", "tags": "", "guid": "letter"},
                {"expression": "お手洗い", "reading": "おてあらい", "meaning": "toilet, restroom, bathroom", "tags": "", "guid": "restroom"},
                {"expression": "お風呂", "reading": "おふろ", "meaning": "a bath", "tags": "", "guid": "bath"},
                {"expression": "掃除", "reading": "そうじ (する)", "meaning": "cleaning, sweeping", "tags": "", "guid": "cleaning"},
                {"expression": "みんな", "reading": "みんな", "meaning": "all, everyone, everybody", "tags": "", "guid": "everyone"},
                {"expression": "皆さん", "reading": "みなさん", "meaning": "all of you, everyone", "tags": "", "guid": "everyone-polite"},
            ],
            "N4": [
                {"expression": "家内", "reading": "かない", "meaning": "(one's own) wife", "tags": "", "guid": "wife"},
                {"expression": "一生懸命", "reading": "いっしょうけんめい", "meaning": "very hard (as in \"to work hard\"), with utmost effort", "tags": "", "guid": "hard"},
                {"expression": "皆", "reading": "みな", "meaning": "everyone", "tags": "", "guid": "everyone-kanji"},
            ],
            "N3": [
                {"expression": "画家", "reading": "がか", "meaning": "painter", "tags": "", "guid": "painter"},
                {"expression": "農家", "reading": "のうか", "meaning": "farmer, farm family", "tags": "", "guid": "farmer"},
                {"expression": "博士", "reading": "はかせ", "meaning": "doctorate, PhD., doctor", "tags": "", "guid": "phd"},
                {"expression": "退院", "reading": "たいいんする", "meaning": "leaving hospital", "tags": "", "guid": "discharge"},
                {"expression": "虫歯", "reading": "むしば", "meaning": "cavity, tooth decay", "tags": "", "guid": "cavity"},
                {"expression": "生命", "reading": "せいめい", "meaning": "life", "tags": "", "guid": "life"},
                {"expression": "気体", "reading": "きたい", "meaning": "vapor, gas", "tags": "", "guid": "gas"},
                {"expression": "頭痛", "reading": "ずつう", "meaning": "headache", "tags": "", "guid": "headache"},
                {"expression": "家事", "reading": "かじ", "meaning": "household matters; housework", "tags": "", "guid": "housework"},
                {"expression": "面接", "reading": "めんせつ", "meaning": "interview", "tags": "", "guid": "interview"},
                {"expression": "タオル", "reading": "タオル", "meaning": "(hand) towel", "tags": "", "guid": "towel"},
                {"expression": "大家", "reading": "おおや", "meaning": "landlord", "tags": "", "guid": "landlord"},
                {"expression": "命令", "reading": "めいれい", "meaning": "order, command, decree", "tags": "", "guid": "command-noun"},
                {"expression": "命じる", "reading": "めいじる", "meaning": "to order, to command, to appoint", "tags": "", "guid": "command-verb"},
                {"expression": "指揮", "reading": "しき", "meaning": "command, direction", "tags": "", "guid": "command"},
                {"expression": "インタビュー", "reading": "インタビュー", "meaning": "interview", "tags": "", "guid": "interview-katakana"},
            ],
        }

        entries = build_entries(rows_by_level)
        by_expression = {entry["expression"]: entry for entry in entries}

        self.assertEqual(by_expression["下手"]["study_domain"], "性质/状态/形容词/副词")
        self.assertEqual(by_expression["切手"]["study_domain"], "学校/考试/公司/职场/服务")
        self.assertEqual(by_expression["手紙"]["study_domain"], "学校/考试/公司/职场/服务")
        self.assertEqual(by_expression["画家"]["semantic_group"], "职业身份")
        self.assertEqual(by_expression["農家"]["semantic_group"], "职业身份")
        self.assertEqual(by_expression["博士"]["semantic_group"], "学生教师")
        self.assertEqual(by_expression["退院"]["semantic_group"], "医疗健康")
        self.assertEqual(by_expression["退院"]["meaning_zh"], "出院")
        self.assertEqual(by_expression["虫歯"]["semantic_group"], "医疗健康")
        self.assertEqual(by_expression["生命"]["study_domain"], "阅读抽象词/因果/变化/评价/比较")
        self.assertEqual(by_expression["生命"]["meaning_zh"], "生命")
        self.assertEqual(by_expression["気体"]["study_domain"], "自然/动物/天气/物品")
        self.assertEqual(by_expression["気体"]["meaning_zh"], "气体")
        self.assertEqual(by_expression["頭痛"]["semantic_group"], "医疗健康")
        self.assertEqual(by_expression["家事"]["study_domain"], "生活/身体/家庭/住所")
        self.assertEqual(by_expression["家事"]["semantic_group"], "家务日用品")
        for expression in ["お手洗い", "お風呂", "掃除", "タオル"]:
            self.assertEqual(by_expression[expression]["study_domain"], "生活/身体/家庭/住所")
            self.assertEqual(by_expression[expression]["semantic_group"], "家务日用品")
        self.assertEqual(by_expression["大家"]["semantic_group"], "住所房间")
        self.assertEqual(by_expression["家内"]["semantic_group"], "家族称谓")
        self.assertEqual(by_expression["面接"]["study_domain"], "学校/考试/公司/职场/服务")
        self.assertEqual(by_expression["面接"]["semantic_group"], "会议业务")
        self.assertEqual(by_expression["面接"]["meaning_zh"], "面试")
        self.assertEqual(by_expression["一生懸命"]["meaning_zh"], "非常努力；拼命")
        self.assertEqual(by_expression["命令"]["meaning_zh"], "命令；指令；法令")
        self.assertEqual(by_expression["命じる"]["meaning_zh"], "命令；任命")
        self.assertEqual(by_expression["指揮"]["study_domain"], "学校/考试/公司/职场/服务")
        self.assertEqual(by_expression["指揮"]["meaning_zh"], "指挥；指挥权")
        for expression in ["みんな", "皆さん", "皆"]:
            self.assertEqual(by_expression[expression]["study_domain"], "人际/沟通/情绪/态度")
            self.assertEqual(by_expression[expression]["semantic_group"], "称呼人物")
        self.assertEqual(by_expression["インタビュー"]["study_domain"], "人际/沟通/情绪/态度")
        self.assertEqual(by_expression["インタビュー"]["semantic_group"], "说话沟通")
        self.assertEqual(by_expression["インタビュー"]["meaning_zh"], "采访；访谈")

    def test_action_verbs_use_exact_semantic_overrides_before_kanji_substrings(self):
        rows_by_level = {
            "N4": [
                {"expression": "思い出す", "reading": "おもいだす", "meaning": "to recall, to remember", "tags": "", "guid": "recall"},
            ],
            "N3": [
                {"expression": "刺さる", "reading": "ささる", "meaning": "to stick, to be stuck", "tags": "", "guid": "stuck"},
            ],
        }

        entries = build_entries(rows_by_level)
        by_expression = {entry["expression"]: entry for entry in entries}

        self.assertEqual(by_expression["思い出す"]["semantic_group"], "感知认知")
        self.assertEqual(by_expression["思い出す"]["meaning_zh"], "想起；回忆起")
        self.assertEqual(by_expression["刺さる"]["meaning_zh"], "刺入；扎进；卡住")

    def test_basic_n5_concrete_words_do_not_fall_into_reading_abstract(self):
        rows_by_level = {
            "N5": [
                {"expression": "トイレ", "reading": "トイレ", "meaning": "bathroom; toilet", "tags": "", "guid": "toilet"},
                {"expression": "ベッド", "reading": "ベッド", "meaning": "bed", "tags": "", "guid": "bed"},
                {"expression": "カメラ", "reading": "カメラ", "meaning": "camera", "tags": "", "guid": "camera"},
                {"expression": "ノート", "reading": "ノート", "meaning": "notebook", "tags": "", "guid": "notebook"},
                {"expression": "コーヒー", "reading": "コーヒー", "meaning": "coffee", "tags": "", "guid": "coffee"},
                {"expression": "シャツ", "reading": "シャツ", "meaning": "shirt", "tags": "", "guid": "shirt"},
                {"expression": "タクシー", "reading": "タクシー", "meaning": "taxi", "tags": "", "guid": "taxi"},
                {"expression": "交差点", "reading": "こうさてん", "meaning": "intersection", "tags": "", "guid": "intersection"},
                {"expression": "一", "reading": "いち", "meaning": "one", "tags": "", "guid": "one"},
                {"expression": "いくら", "reading": "いくら", "meaning": "how much, how many", "tags": "", "guid": "how-much"},
                {"expression": "いつ", "reading": "いつ", "meaning": "when", "tags": "", "guid": "when"},
                {"expression": "どこ", "reading": "どこ", "meaning": "where, what place", "tags": "", "guid": "where"},
                {"expression": "あなた", "reading": "あなた", "meaning": "you", "tags": "", "guid": "you"},
                {"expression": "はい", "reading": "はい", "meaning": "yes", "tags": "", "guid": "yes"},
                {"expression": "とても", "reading": "とても", "meaning": "very (much), greatly, exceedingly", "tags": "", "guid": "very"},
                {"expression": "目", "reading": "め", "meaning": "eye(s)", "tags": "", "guid": "eye"},
                {"expression": "風邪", "reading": "かぜ", "meaning": "cold, flu", "tags": "", "guid": "cold"},
                {"expression": "朝", "reading": "あさ", "meaning": "morning", "tags": "", "guid": "morning"},
                {"expression": "本", "reading": "ほん", "meaning": "book", "tags": "", "guid": "book"},
                {"expression": "教室", "reading": "きょうしつ", "meaning": "classroom", "tags": "", "guid": "classroom"},
                {"expression": "冷蔵庫", "reading": "れいぞうこ", "meaning": "refrigerator", "tags": "", "guid": "fridge"},
                {"expression": "卵", "reading": "たまご", "meaning": "egg", "tags": "", "guid": "egg"},
                {"expression": "靴", "reading": "くつ", "meaning": "shoes, footwear", "tags": "", "guid": "shoes"},
                {"expression": "飛行機", "reading": "ひこうき", "meaning": "airplane", "tags": "", "guid": "airplane"},
                {"expression": "公園", "reading": "こうえん", "meaning": "a park", "tags": "", "guid": "park"},
                {"expression": "赤い", "reading": "あかい", "meaning": "red", "tags": "", "guid": "red-adj"},
            ]
        }

        entries = build_entries(rows_by_level)
        by_expression = {entry["expression"]: entry for entry in entries}

        self.assertEqual(by_expression["トイレ"]["study_domain"], "生活/身体/家庭/住所")
        self.assertEqual(by_expression["ベッド"]["semantic_group"], "住所房间")
        self.assertEqual(by_expression["カメラ"]["study_domain"], "自然/动物/天气/物品")
        self.assertEqual(by_expression["ノート"]["study_domain"], "学校/考试/公司/职场/服务")
        self.assertEqual(by_expression["コーヒー"]["semantic_group"], "饮食餐厅")
        self.assertEqual(by_expression["シャツ"]["semantic_group"], "衣物穿戴")
        self.assertEqual(by_expression["タクシー"]["semantic_group"], "交通移动")
        self.assertEqual(by_expression["交差点"]["semantic_group"], "交通移动")
        self.assertEqual(by_expression["一"]["study_domain"], "方位/数量/助数词")
        self.assertEqual(by_expression["いくら"]["study_domain"], "时间/数字/交通/购物/餐饮")
        self.assertEqual(by_expression["いつ"]["semantic_group"], "时间日期")
        self.assertEqual(by_expression["どこ"]["semantic_group"], "方位位置")
        self.assertEqual(by_expression["あなた"]["semantic_group"], "称呼人物")
        self.assertEqual(by_expression["はい"]["semantic_group"], "说话沟通")
        self.assertEqual(by_expression["とても"]["study_domain"], "性质/状态/形容词/副词")
        self.assertEqual(by_expression["目"]["semantic_group"], "身体部位")
        self.assertEqual(by_expression["風邪"]["semantic_group"], "医疗健康")
        self.assertEqual(by_expression["朝"]["semantic_group"], "时间日期")
        self.assertEqual(by_expression["本"]["semantic_group"], "课程学习")
        self.assertEqual(by_expression["教室"]["semantic_group"], "学校场所")
        self.assertEqual(by_expression["冷蔵庫"]["semantic_group"], "家务日用品")
        self.assertEqual(by_expression["卵"]["semantic_group"], "饮食餐厅")
        self.assertEqual(by_expression["靴"]["semantic_group"], "衣物穿戴")
        self.assertEqual(by_expression["飛行機"]["semantic_group"], "交通移动")
        self.assertEqual(by_expression["公園"]["study_domain"], "自然/动物/天气/物品")
        self.assertEqual(by_expression["赤い"]["study_domain"], "性质/状态/形容词/副词")

    def test_high_confidence_words_do_not_stay_in_other_groups(self):
        rows_by_level = {
            "N5": [
                {"expression": "お腹", "reading": "おなか", "meaning": "stomach", "tags": "", "guid": "stomach"},
                {"expression": "入口", "reading": "いりぐち", "meaning": "entrance", "tags": "", "guid": "entrance"},
                {"expression": "出口", "reading": "でぐち", "meaning": "an exit", "tags": "", "guid": "exit"},
                {"expression": "台所", "reading": "だいどころ", "meaning": "kitchen", "tags": "", "guid": "kitchen"},
                {"expression": "庭", "reading": "にわ", "meaning": "garden", "tags": "", "guid": "garden"},
                {"expression": "廊下", "reading": "ろうか", "meaning": "corridor", "tags": "", "guid": "corridor"},
                {"expression": "建物", "reading": "たてもの", "meaning": "building", "tags": "", "guid": "building"},
                {"expression": "戸", "reading": "と", "meaning": "door (Japanese style)", "tags": "", "guid": "door"},
                {"expression": "机", "reading": "つくえ", "meaning": "desk", "tags": "", "guid": "desk"},
                {"expression": "椅子", "reading": "いす", "meaning": "chair", "tags": "", "guid": "chair"},
                {"expression": "窓", "reading": "まど", "meaning": "window", "tags": "", "guid": "window"},
                {"expression": "箱", "reading": "はこ", "meaning": "box", "tags": "", "guid": "box"},
                {"expression": "鍵", "reading": "かぎ", "meaning": "a lock; a key", "tags": "", "guid": "key"},
                {"expression": "門", "reading": "もん", "meaning": "gate", "tags": "", "guid": "gate"},
                {"expression": "階段", "reading": "かいだん", "meaning": "stairs", "tags": "", "guid": "stairs"},
                {"expression": "伯母さん; 叔母さん", "reading": "おばさん", "meaning": "aunt", "tags": "", "guid": "aunt"},
                {"expression": "伯父; 叔父さん", "reading": "おじさん", "meaning": "uncle, middle-aged man", "tags": "", "guid": "uncle"},
                {"expression": "奥さん", "reading": "おくさん", "meaning": "(someone else's) wife (hon.)", "tags": "", "guid": "wife-polite"},
                {"expression": "男", "reading": "おとこ", "meaning": "man, male", "tags": "", "guid": "man"},
                {"expression": "女", "reading": "おんな", "meaning": "woman, female", "tags": "", "guid": "woman"},
                {"expression": "切符", "reading": "きっぷ", "meaning": "a ticket", "tags": "", "guid": "ticket"},
                {"expression": "お弁当", "reading": "おべんとう", "meaning": "a boxed lunch", "tags": "", "guid": "bento"},
                {"expression": "お菓子", "reading": "おかし", "meaning": "confections, sweets, snack", "tags": "", "guid": "snack"},
                {"expression": "お酒", "reading": "おさけ", "meaning": "sake; alcohol", "tags": "", "guid": "sake"},
                {"expression": "道", "reading": "みち", "meaning": "road, street; way, directions", "tags": "", "guid": "road"},
                {"expression": "貼る", "reading": "はる", "meaning": "to post; to paste; to attach", "tags": "", "guid": "paste"},
                {"expression": "遊ぶ", "reading": "あそぶ", "meaning": "to play; to spend time pleasantly; to hang out", "tags": "", "guid": "play"},
                {"expression": "降る", "reading": "ふる", "meaning": "to precipitate, to fall (e.g., rain, snow, etc.)", "tags": "", "guid": "fall-rain"},
                {"expression": "公園", "reading": "こうえん", "meaning": "a park", "tags": "", "guid": "park"},
                {"expression": "おもちゃ", "reading": "おもちゃ", "meaning": "a toy", "tags": "", "guid": "toy"},
            ],
            "N4": [
                {"expression": "お嬢さん", "reading": "おじょうさん", "meaning": "(someone's) daughter (polite)", "tags": "", "guid": "daughter"},
                {"expression": "お子さん", "reading": "おこさん", "meaning": "(someone else's) child (polite)", "tags": "", "guid": "child-polite"},
                {"expression": "アルバイト", "reading": "アルバイト", "meaning": "part-time job", "tags": "", "guid": "part-time"},
                {"expression": "復習", "reading": "ふくしゅう", "meaning": "review (of lessons), revision", "tags": "", "guid": "review"},
                {"expression": "連絡", "reading": "れんらく", "meaning": "communication, contact, connection", "tags": "", "guid": "contact"},
                {"expression": "出発", "reading": "しゅっぱつする", "meaning": "departure", "tags": "", "guid": "departure"},
                {"expression": "柔道", "reading": "じゅうどう", "meaning": "judo", "tags": "", "guid": "judo"},
                {"expression": "通り", "reading": "とおり", "meaning": "~ Street, ~ Avenue", "tags": "", "guid": "street"},
                {"expression": "道具", "reading": "どうぐ", "meaning": "tool", "tags": "", "guid": "tool"},
                {"expression": "アルコール", "reading": "アルコール", "meaning": "alcohol", "tags": "", "guid": "alcohol"},
                {"expression": "予約", "reading": "よやく", "meaning": "reservation", "tags": "", "guid": "reservation"},
                {"expression": "習慣", "reading": "しゅうかん", "meaning": "custom (in reference to culture)", "tags": "", "guid": "custom"},
                {"expression": "安心", "reading": "あんしん", "meaning": "peace of mind, relief", "tags": "", "guid": "peace"},
                {"expression": "不安", "reading": "ふあん", "meaning": "anxiety, uneasiness", "tags": "", "guid": "uneasy"},
                {"expression": "為", "reading": "ため", "meaning": "good, advantage, in order to", "tags": "", "guid": "for"},
            ],
            "N3": [
                {"expression": "スケジュール", "reading": "スケジュール", "meaning": "schedule", "tags": "", "guid": "schedule"},
                {"expression": "協議", "reading": "きょうぎ", "meaning": "conference, discussion, negotiation", "tags": "", "guid": "discussion"},
                {"expression": "図書", "reading": "としょ", "meaning": "books", "tags": "", "guid": "books"},
                {"expression": "実験", "reading": "じっけん", "meaning": "lab work; experiment", "tags": "", "guid": "experiment"},
                {"expression": "教科書", "reading": "きょうかしょ", "meaning": "textbook", "tags": "", "guid": "textbook"},
                {"expression": "書類", "reading": "しょるい", "meaning": "documents, official papers", "tags": "", "guid": "documents"},
                {"expression": "読書", "reading": "どくしょ", "meaning": "reading", "tags": "", "guid": "reading"},
                {"expression": "通勤", "reading": "つうきん", "meaning": "commuting to work", "tags": "", "guid": "commute"},
                {"expression": "歩道", "reading": "ほどう", "meaning": "walkway", "tags": "", "guid": "walkway"},
                {"expression": "道路", "reading": "どうろ", "meaning": "road", "tags": "", "guid": "road2"},
                {"expression": "鉄道", "reading": "てつどう", "meaning": "railway; railroad", "tags": "", "guid": "railway"},
                {"expression": "会計", "reading": "かいけい", "meaning": "account, finance", "tags": "", "guid": "checkout"},
                {"expression": "券", "reading": "けん", "meaning": "ticket, certificate", "tags": "", "guid": "ticket2"},
                {"expression": "注文", "reading": "ちゅうもん", "meaning": "order, request", "tags": "", "guid": "order"},
                {"expression": "酒", "reading": "さけ", "meaning": "alcohol, sake", "tags": "", "guid": "sake2"},
                {"expression": "林", "reading": "はやし", "meaning": "woods, forest", "tags": "", "guid": "woods"},
                {"expression": "森", "reading": "もり", "meaning": "forest", "tags": "", "guid": "forest"},
                {"expression": "訪問", "reading": "ほうもん", "meaning": "call, visit", "tags": "", "guid": "visit"},
                {"expression": "端", "reading": "はし", "meaning": "end (e.g., of street), edge, margin", "tags": "", "guid": "edge"},
                {"expression": "最高", "reading": "さいこう", "meaning": "highest, supreme, the most", "tags": "", "guid": "highest"},
                {"expression": "次第", "reading": "しだい", "meaning": "order; circumstances; immediate(ly)", "tags": "", "guid": "order-circumstance"},
                {"expression": "順", "reading": "じゅん", "meaning": "order, turn", "tags": "", "guid": "sequence"},
                {"expression": "高速", "reading": "こうそく", "meaning": "high speed, highway", "tags": "", "guid": "highway"},
            ],
        }

        entries = build_entries(rows_by_level)
        by_expression = {entry["expression"]: entry for entry in entries}

        self.assertEqual(by_expression["お腹"]["semantic_group"], "身体部位")
        for expression in ["入口", "出口", "台所", "庭", "廊下", "建物", "戸", "机", "椅子", "窓", "箱", "鍵", "門", "階段"]:
            self.assertEqual(by_expression[expression]["semantic_group"], "住所房间")
        for expression in ["伯母さん; 叔母さん", "伯父; 叔父さん", "奥さん", "お嬢さん", "お子さん"]:
            self.assertEqual(by_expression[expression]["study_domain"], "生活/身体/家庭/住所")
            self.assertEqual(by_expression[expression]["semantic_group"], "家族称谓")
        for expression in ["男", "女"]:
            self.assertEqual(by_expression[expression]["semantic_group"], "称呼人物")
        self.assertEqual(by_expression["アルバイト"]["semantic_group"], "职业身份")
        self.assertEqual(by_expression["復習"]["semantic_group"], "课程学习")
        self.assertEqual(by_expression["連絡"]["study_domain"], "人际/沟通/情绪/态度")
        self.assertEqual(by_expression["連絡"]["semantic_group"], "说话沟通")
        self.assertEqual(by_expression["スケジュール"]["semantic_group"], "时间日期")
        self.assertEqual(by_expression["協議"]["semantic_group"], "会议业务")
        for expression in ["図書", "実験", "教科書", "読書"]:
            self.assertEqual(by_expression[expression]["semantic_group"], "课程学习")
        self.assertEqual(by_expression["書類"]["semantic_group"], "会议业务")
        self.assertEqual(by_expression["通勤"]["semantic_group"], "交通移动")
        for expression in ["切符", "出発", "通り", "道", "歩道", "道路", "鉄道"]:
            self.assertEqual(by_expression[expression]["semantic_group"], "交通移动")
        self.assertEqual(by_expression["道具"]["study_domain"], "自然/动物/天气/物品")
        self.assertEqual(by_expression["道具"]["semantic_group"], "物品工具")
        for expression in ["お弁当", "お菓子", "お酒", "アルコール", "酒"]:
            self.assertEqual(by_expression[expression]["semantic_group"], "饮食餐厅")
        self.assertEqual(by_expression["予約"]["semantic_group"], "饮食餐厅")
        self.assertEqual(by_expression["注文"]["semantic_group"], "饮食餐厅")
        self.assertEqual(by_expression["会計"]["semantic_group"], "价格金钱")
        self.assertEqual(by_expression["券"]["semantic_group"], "交通移动")
        self.assertEqual(by_expression["柔道"]["study_domain"], "自然/动物/天气/物品")
        for expression in ["林", "森"]:
            self.assertEqual(by_expression[expression]["semantic_group"], "植物")
        self.assertEqual(by_expression["貼る"]["meaning_zh"], "贴；粘贴；张贴")
        self.assertEqual(by_expression["遊ぶ"]["meaning_zh"], "玩；游玩；出去玩")
        self.assertEqual(by_expression["降る"]["meaning_zh"], "下雨；下雪；降落")
        self.assertEqual(by_expression["公園"]["meaning_zh"], "公园")
        self.assertEqual(by_expression["おもちゃ"]["semantic_group"], "物品工具")
        self.assertEqual(by_expression["習慣"]["meaning_zh"], "习惯；习俗")
        for expression in ["安心", "不安"]:
            self.assertEqual(by_expression[expression]["study_domain"], "人际/沟通/情绪/态度")
            self.assertEqual(by_expression[expression]["semantic_group"], "情绪感受")
        self.assertEqual(by_expression["為"]["study_domain"], "阅读抽象词/因果/变化/评价/比较")
        self.assertEqual(by_expression["為"]["semantic_group"], "方法条件")
        self.assertEqual(by_expression["訪問"]["meaning_zh"], "访问；拜访")
        self.assertEqual(by_expression["端"]["study_domain"], "方位/数量/助数词")
        self.assertEqual(by_expression["端"]["semantic_group"], "方位位置")
        self.assertEqual(by_expression["最高"]["semantic_group"], "评价状态")
        for expression in ["次第", "順"]:
            self.assertEqual(by_expression[expression]["study_domain"], "方位/数量/助数词")
            self.assertEqual(by_expression[expression]["semantic_group"], "范围顺序")
        self.assertEqual(by_expression["高速"]["semantic_group"], "交通移动")

    def test_source_article_and_missing_translation_overrides(self):
        rows_by_level = {
            "N5": [
                {"expression": "電話", "reading": "でんわ", "meaning": "a telephone", "tags": "", "guid": "phone"},
                {"expression": "部屋", "reading": "へや", "meaning": "a room", "tags": "", "guid": "room"},
                {"expression": "時計", "reading": "とけい", "meaning": "a watch; a clock", "tags": "", "guid": "clock"},
                {"expression": "一度", "reading": "いちど", "meaning": "once, one time", "tags": "", "guid": "once"},
                {"expression": "夢", "reading": "ゆめ", "meaning": "a dream", "tags": "", "guid": "dream"},
                {"expression": "席", "reading": "せき", "meaning": "a seat", "tags": "", "guid": "seat"},
            ],
            "N4": [
                {"expression": "おめでとう", "reading": "おめでとう", "meaning": "Congratulations!, an auspicious occasion!", "tags": "", "guid": "congrats"},
                {"expression": "メモ", "reading": "メモ", "meaning": "memorandum, note", "tags": "", "guid": "memo"},
                {"expression": "底", "reading": "そこ", "meaning": "bottom, sole", "tags": "", "guid": "bottom"},
                {"expression": "札", "reading": "さつ", "meaning": "bill, note", "tags": "", "guid": "bill"},
                {"expression": "注", "reading": "ちゅう", "meaning": "annotation, explanatory note", "tags": "", "guid": "note"},
            ],
            "N3": [
                {"expression": "一言", "reading": "ひとこと", "meaning": "one word", "tags": "", "guid": "word"},
                {"expression": "作", "reading": "さく", "meaning": "a work, a harvest", "tags": "", "guid": "work"},
                {"expression": "癖", "reading": "くせ", "meaning": "a habit (often a bad habit), peculiarity", "tags": "", "guid": "habit"},
                {"expression": "イメージ", "reading": "イメージ", "meaning": "one's image", "tags": "", "guid": "image"},
                {"expression": "一帯", "reading": "いったい", "meaning": "a region, the whole place", "tags": "", "guid": "region"},
                {"expression": "一種", "reading": "いっしゅ", "meaning": "a species, a kind, a variety", "tags": "", "guid": "kind"},
                {"expression": "冗談", "reading": "じょうだん", "meaning": "a joke", "tags": "", "guid": "joke"},
                {"expression": "出合い", "reading": "であい", "meaning": "an encounter", "tags": "", "guid": "encounter"},
                {"expression": "生涯", "reading": "しょうがい", "meaning": "one's lifetime", "tags": "", "guid": "lifetime"},
                {"expression": "一体", "reading": "いったい", "meaning": "one object; body; what on earth?; generally", "tags": "", "guid": "whole"},
                {"expression": "唯一", "reading": "ゆいいつ", "meaning": "only, sole, unique", "tags": "", "guid": "only"},
            ],
        }

        entries = build_entries(rows_by_level)
        by_expression = {entry["expression"]: entry for entry in entries}

        expected = {
            "電話": "电话",
            "部屋": "房间",
            "時計": "手表；钟表",
            "一度": "一次；一回",
            "夢": "梦",
            "席": "座位",
            "おめでとう": "恭喜；祝贺",
            "メモ": "便条；备忘录",
            "底": "底；底部",
            "札": "纸币；票据；牌子",
            "注": "注释；注解",
            "一言": "一句话；一个词",
            "作": "作品；收获",
            "癖": "习惯；毛病；癖好",
            "イメージ": "形象；印象",
            "一帯": "一带；整个地区",
            "一種": "一种；一类",
            "冗談": "玩笑；笑话",
            "出合い": "相遇；邂逅",
            "生涯": "一生；生涯",
            "一体": "一个整体；到底",
            "唯一": "唯一",
        }
        for expression, meaning_zh in expected.items():
            self.assertEqual(by_expression[expression]["meaning_zh"], meaning_zh)
            self.assertNotIn("待补中文", by_expression[expression]["meaning_zh"])

    def test_homographs_can_be_classified_by_reading(self):
        rows_by_level = {
            "N5": [
                {
                    "expression": "方",
                    "reading": "かた",
                    "meaning": "-- honorific form for 人 (ひと) --; way of doing",
                    "tags": "",
                    "guid": "person-way",
                },
            ],
            "N3": [
                {
                    "expression": "方",
                    "reading": "ほう",
                    "meaning": "side",
                    "tags": "",
                    "guid": "direction-side",
                },
            ],
        }

        entries = build_entries(rows_by_level)
        by_key = {(entry["expression"], entry["reading"]): entry for entry in entries}

        self.assertEqual(by_key[("方", "かた")]["study_domain"], "人际/沟通/情绪/态度")
        self.assertEqual(by_key[("方", "かた")]["semantic_group"], "称呼人物")
        self.assertEqual(by_key[("方", "ほう")]["meaning_zh"], "方向；方面；一方")
        self.assertEqual(by_key[("方", "ほう")]["study_domain"], "方位/数量/助数词")
        self.assertEqual(by_key[("方", "ほう")]["semantic_group"], "方位位置")

    def test_direction_side_words_use_spatial_meanings(self):
        rows_by_level = {
            "N5": [
                {"expression": "横", "reading": "よこ", "meaning": "beside; side; width", "tags": "", "guid": "beside"},
                {"expression": "～側", "reading": "～がわ", "meaning": "~ side", "tags": "", "guid": "side-suffix"},
            ],
            "N3": [
                {"expression": "脇", "reading": "わき", "meaning": "side", "tags": "", "guid": "side"},
            ],
        }

        entries = build_entries(rows_by_level)
        by_expression = {entry["expression"]: entry for entry in entries}

        self.assertEqual(by_expression["横"]["meaning_zh"], "旁边；横向；宽度")
        self.assertEqual(by_expression["～側"]["meaning_zh"], "～侧；～一边")
        self.assertEqual(by_expression["脇"]["meaning_zh"], "腋下；旁边")
        for expression in ["横", "～側", "脇"]:
            self.assertEqual(by_expression[expression]["study_domain"], "方位/数量/助数词")
            self.assertEqual(by_expression[expression]["semantic_group"], "方位位置")

    def test_human_life_words_are_not_classified_as_people(self):
        rows_by_level = {
            "N3": [
                {
                    "expression": "人生",
                    "reading": "じんせい",
                    "meaning": "(human) life (e.g., conception to death)",
                    "tags": "",
                    "guid": "human-life",
                },
                {"expression": "人口", "reading": "じんこう", "meaning": "population", "tags": "", "guid": "population"},
                {"expression": "人形", "reading": "にんぎょう", "meaning": "doll; figure", "tags": "", "guid": "doll"},
                {"expression": "人工", "reading": "じんこう", "meaning": "artificial; man-made; human work", "tags": "", "guid": "artificial"},
                {"expression": "人気", "reading": "にんき", "meaning": "popularity", "tags": "", "guid": "popularity"},
                {"expression": "人種", "reading": "じんしゅ", "meaning": "race (of people)", "tags": "", "guid": "race"},
                {"expression": "人類", "reading": "じんるい", "meaning": "mankind; humanity", "tags": "", "guid": "humanity"},
                {"expression": "質", "reading": "しつ", "meaning": "quality, nature (of person)", "tags": "", "guid": "quality"},
            ],
        }

        entries = build_entries(rows_by_level)
        by_expression = {entry["expression"]: entry for entry in entries}

        self.assertEqual(by_expression["人生"]["meaning_zh"], "人生；人的一生")
        self.assertEqual(by_expression["人生"]["study_domain"], "阅读抽象词/因果/变化/评价/比较")
        self.assertEqual(by_expression["人生"]["semantic_group"], "抽象状态")
        self.assertEqual(by_expression["人形"]["study_domain"], "自然/动物/天气/物品")
        self.assertEqual(by_expression["人形"]["semantic_group"], "物品工具")
        for expression in ["人口", "人工", "人気", "人種", "人類", "質"]:
            self.assertEqual(by_expression[expression]["study_domain"], "阅读抽象词/因果/变化/评价/比较")
            self.assertNotEqual(by_expression[expression]["semantic_group"], "称呼人物")

    def test_audit_study_entries_groups_translation_classification_and_structure_issues(self):
        entries = [
            self.minimal_entry("テーブル", "テーブル", "table", "表", "生活/身体/家庭/住所", "住所房间"),
            self.minimal_entry("人形", "にんぎょう", "doll; figure", "人偶；玩偶", "人际/沟通/情绪/态度", "称呼人物"),
            self.minimal_entry("～個", "～こ", "counter for small items", "个；小物品量词", "阅读抽象词/因果/变化/评价/比较", "其他抽象"),
            self.minimal_entry("謎語", "なぞご", "sample", "示例", "阅读抽象词/因果/变化/评价/比较", "未配置小类"),
        ]

        issues = audit_study_entries(entries)

        self.assertTrue(any("テーブル" in issue for issue in issues["translation"]))
        self.assertTrue(any("人形" in issue for issue in issues["classification"]))
        self.assertTrue(any("～個" in issue for issue in issues["classification"]))
        self.assertTrue(any("未配置小类" in issue for issue in issues["markdown_structure"]))
        self.assertEqual(issues["lexical_family"], [])

    def test_audit_study_entries_passes_generated_fixture_entries(self):
        rows_by_level = {
            "N5": [
                {"expression": "テーブル", "reading": "テーブル", "meaning": "table", "tags": "", "guid": "table"},
                {"expression": "方", "reading": "かた", "meaning": "-- honorific form for 人 (ひと) --; way of doing", "tags": "", "guid": "person-way"},
                {"expression": "方", "reading": "ほう", "meaning": "side", "tags": "", "guid": "direction-side"},
                {"expression": "お腹", "reading": "おなか", "meaning": "stomach", "tags": "", "guid": "belly"},
                {"expression": "～個", "reading": "～こ", "meaning": "counter for small items", "tags": "", "guid": "counter"},
            ],
            "N3": [
                {"expression": "人生", "reading": "じんせい", "meaning": "(human) life (e.g., conception to death)", "tags": "", "guid": "life"},
                {"expression": "人形", "reading": "にんぎょう", "meaning": "doll; figure", "tags": "", "guid": "doll"},
                {"expression": "人口", "reading": "じんこう", "meaning": "population", "tags": "", "guid": "population"},
            ],
        }
        entries = build_entries(rows_by_level)

        issues = audit_study_entries(entries)

        self.assertFalse(any(issues.values()), issues)

    def test_check_fails_when_global_audit_finds_quality_issues(self):
        entries = [
            self.minimal_entry("テーブル", "テーブル", "table", "表", "生活/身体/家庭/住所", "住所房间"),
        ]

        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(check(entries), 1)

    def test_display_zh_replaces_unknown_english_with_review_marker(self):
        entry = {"meaning_zh": "待校对:to eat"}

        self.assertNotIn("to eat", display_zh(entry))

    def test_study_table_uses_chinese_only_columns(self):
        rows_by_level = {
            "N5": [
                {
                    "expression": "食べる",
                    "reading": "たべる",
                    "meaning": "to eat",
                    "tags": "JLPT JLPT_5",
                    "guid": "eat",
                }
            ],
            "N4": [
                {
                    "expression": "勉強",
                    "reading": "べんきょう (する)",
                    "meaning": "study",
                    "tags": "JLPT JLPT_4",
                    "guid": "study",
                },
                {
                    "expression": "学校",
                    "reading": "がっこう",
                    "meaning": "school",
                    "tags": "JLPT JLPT_4",
                    "guid": "school",
                },
            ],
            "N3": [
                {
                    "expression": "書く",
                    "reading": "かく",
                    "meaning": "to write",
                    "tags": "JLPT JLPT_3",
                    "guid": "write",
                }
            ]
        }
        entries = build_entries(rows_by_level)
        by_expression = {entry["expression"]: entry for entry in entries}
        by_expression["食べる"]["meaning_zh"] = "待校对:to eat"

        markdown = table_rows(entries)

        self.assertIn("| 日文 | 读音 | 中文 | 词性 | 类型 | 等级 | 优先级 |", markdown)
        self.assertNotIn("| 英文 |", markdown)
        self.assertIn("| 食べる | たべる | 吃 | 动词 | 一段动词 | N5 | 1 |", markdown)
        self.assertIn("| 書く | かく | 写 | 动词 | 五段动词 | N3 | 3 |", markdown)
        self.assertIn("| 勉強 | べんきょう (する) | 学习 | する名词 | する名词 | N4 | 3 |", markdown)
        self.assertIn("| 学校 | がっこう | 学校 | 名词 | - | N4 | 3 |", markdown)
        self.assertNotIn("to eat", markdown)

    def test_study_page_adds_learning_notes_for_semantic_groups(self):
        rows_by_level = {
            "N5": [
                {"expression": "お母さん", "reading": "おかあさん", "meaning": "mother", "tags": "", "guid": "mother"},
                {"expression": "お父さん", "reading": "おとうさん", "meaning": "father", "tags": "", "guid": "father"},
                {"expression": "兄", "reading": "あに", "meaning": "older brother", "tags": "", "guid": "older-brother"},
                {"expression": "お兄さん", "reading": "おにいさん", "meaning": "older brother", "tags": "", "guid": "polite-older-brother"},
            ]
        }
        entries = build_entries(rows_by_level)

        markdown = render_study_page("生活、身体、家庭、住所", "按主题背。", entries)

        self.assertIn("### 家族称谓", markdown)
        self.assertIn("#### 关键区别", markdown)
        self.assertIn("自己的家人", markdown)
        self.assertIn("别人的或礼貌称呼", markdown)
        self.assertIn("#### 记忆方法", markdown)
        self.assertIn("#### 常见考点", markdown)
        self.assertLess(markdown.index("### 家族称谓"), markdown.index("#### 关键区别"))
        self.assertLess(markdown.index("#### 关键区别"), markdown.index("#### 记忆方法"))
        self.assertLess(markdown.index("#### 记忆方法"), markdown.index("#### 常见考点"))
        self.assertLess(markdown.index("#### 常见考点"), markdown.index("| 日文 | 读音 | 中文 | 词性 | 类型 | 等级 | 优先级 |"))

    def test_study_page_clusters_same_root_words_inside_semantic_group(self):
        rows_by_level = {
            "N5": [
                {"expression": "あなた", "reading": "あなた", "meaning": "you", "tags": "", "guid": "you"},
                {"expression": "名前", "reading": "なまえ", "meaning": "name", "tags": "", "guid": "name"},
                {"expression": "女", "reading": "おんな", "meaning": "woman", "tags": "", "guid": "woman"},
                {"expression": "外国人", "reading": "がいこくじん", "meaning": "foreigner", "tags": "", "guid": "foreigner"},
                {"expression": "～さん", "reading": "～さん", "meaning": "Mr.; Mrs.; Miss; Ms.; -san", "tags": "", "guid": "san"},
            ],
            "N4": [
                {"expression": "皆", "reading": "みな", "meaning": "everyone; all", "tags": "", "guid": "everyone"},
                {"expression": "～君", "reading": "～くん", "meaning": "kun suffix", "tags": "", "guid": "kun"},
                {"expression": "～様", "reading": "～さま", "meaning": "honorific suffix", "tags": "", "guid": "sama"},
                {"expression": "～ちゃん", "reading": "～ちゃん", "meaning": "familiar suffix", "tags": "", "guid": "chan"},
            ],
            "N3": [
                {"expression": "成人", "reading": "せいじん", "meaning": "adult", "tags": "", "guid": "adult"},
                {"expression": "友人", "reading": "ゆうじん", "meaning": "friend", "tags": "", "guid": "friend"},
                {"expression": "詩人", "reading": "しじん", "meaning": "poet", "tags": "", "guid": "poet"},
            ],
        }
        entries = build_entries(rows_by_level)

        markdown = render_study_page("人际、沟通、情绪、态度", "按人物称呼背。", entries)
        section = markdown.split("### 称呼人物", 1)[1].split("\n### ", 1)[0]
        ordered_lines = [line for line in section.splitlines() if line.startswith("| ") and not line.startswith("| 日文") and not line.startswith("|---")]
        ordered_expressions = [line.split("|")[1].strip() for line in ordered_lines]
        human_root_positions = [index for index, expression in enumerate(ordered_expressions) if "人" in expression]

        self.assertEqual(human_root_positions, list(range(min(human_root_positions), max(human_root_positions) + 1)))
        for expression in ["あなた", "名前", "女"]:
            index = ordered_expressions.index(expression)
            self.assertFalse(min(human_root_positions) < index < max(human_root_positions))
        honorific_suffix_positions = [
            ordered_expressions.index(expression) for expression in ["～さん", "～君", "～様", "～ちゃん"]
        ]
        self.assertEqual(
            sorted(honorific_suffix_positions),
            list(range(min(honorific_suffix_positions), max(honorific_suffix_positions) + 1)),
        )

    def test_every_semantic_group_has_learning_notes(self):
        all_groups = {group for groups in build_vocab.SEMANTIC_GROUP_ORDER.values() for group in groups}

        self.assertEqual(set(build_vocab.SEMANTIC_GROUP_STUDY_NOTES), all_groups)

    def test_pos_pages_do_not_include_study_learning_notes(self):
        rows_by_level = {
            "N5": [
                {"expression": "お母さん", "reading": "おかあさん", "meaning": "mother", "tags": "", "guid": "mother"},
                {"expression": "食べる", "reading": "たべる", "meaning": "to eat", "tags": "", "guid": "eat"},
            ]
        }
        entries = build_entries(rows_by_level)

        markdown = render_pos_word_list(entries)

        self.assertNotIn("#### 关键区别", markdown)
        self.assertNotIn("自己的家人", markdown)

    def test_write_study_pages_uses_unified_study_directory_and_all_table(self):
        rows_by_level = {
            "N5": [
                {"expression": "食べる", "reading": "たべる", "meaning": "to eat", "tags": "", "guid": "eat"},
                {"expression": "学校", "reading": "がっこう", "meaning": "school", "tags": "", "guid": "school"},
                {"expression": "お母さん", "reading": "おかあさん", "meaning": "mother", "tags": "", "guid": "mother"},
                {"expression": "お父さん", "reading": "おとうさん", "meaning": "father", "tags": "", "guid": "father"},
                {"expression": "妹", "reading": "いもうと", "meaning": "younger sister", "tags": "", "guid": "sister"},
            ],
            "N4": [
                {"expression": "会議", "reading": "かいぎ", "meaning": "meeting, conference", "tags": "", "guid": "meeting"}
            ],
            "N3": [
                {"expression": "影響", "reading": "えいきょう", "meaning": "influence, effect", "tags": "", "guid": "effect"}
            ],
        }
        entries = build_entries(rows_by_level)

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            original_vocab_dir = build_vocab.VOCAB_DIR
            original_root = build_vocab.ROOT
            try:
                build_vocab.VOCAB_DIR = tmp / "vocab"
                build_vocab.ROOT = tmp
                build_vocab.VOCAB_DIR.mkdir()
                old_scene = build_vocab.VOCAB_DIR / "scene-school-work.md"
                old_scene.write_text("old", encoding="utf-8")
                old_level_dir = build_vocab.VOCAB_DIR / "n5"
                old_level_dir.mkdir()
                (old_level_dir / "README.md").write_text("old n5", encoding="utf-8")

                build_vocab.write_study_pages(entries)
                build_vocab.write_index(entries)

                self.assertTrue((build_vocab.VOCAB_DIR / "index.md").exists())
                self.assertTrue((build_vocab.VOCAB_DIR / "study" / "05-actions-verbs.md").exists())
                self.assertTrue((build_vocab.VOCAB_DIR / "all.md").exists())
                self.assertTrue((build_vocab.VOCAB_DIR / "by-pos" / "verbs.md").exists())
                self.assertTrue((build_vocab.VOCAB_DIR / "review" / "kanji-reading-confusions.md").exists())
                self.assertFalse(old_scene.exists())
                self.assertFalse(old_level_dir.exists())

                all_markdown = (build_vocab.VOCAB_DIR / "all.md").read_text(encoding="utf-8")
                self.assertIn("| 日文 | 读音 | 中文 | 等级 | 主题 | 小类 | 优先级 |", all_markdown)
                self.assertNotIn("| 英文 |", all_markdown)

                life_markdown = (build_vocab.VOCAB_DIR / "study" / "01-life-body-home.md").read_text(encoding="utf-8")
                self.assertIn("## 2. 小类目录", life_markdown)
                self.assertIn("### 家族称谓", life_markdown)
                self.assertIn("#### 关键区别", life_markdown)
                family_table = life_markdown[life_markdown.index("| 日文 | 读音 | 中文 | 词性 | 类型 | 等级 | 优先级 |") :]
                self.assertLess(family_table.index("お母さん"), family_table.index("お父さん"))
                self.assertLess(family_table.index("お父さん"), family_table.index("妹"))

                direct_all = render_all_words(entries)
                self.assertIn("| 日文 | 读音 | 中文 | 等级 | 主题 | 小类 | 优先级 |", direct_all)
                self.assertNotIn("| 英文 |", direct_all)

                index = (tmp / "06-vocab-kanji.md").read_text(encoding="utf-8")
                self.assertIn("vocab/index.md", index)
                self.assertIn("vocab/study/", index)
                self.assertIn("vocab/all.md", index)
                self.assertIn("vocab/by-pos/index.md", index)
                self.assertNotIn("scene-school-work.md", index)
                self.assertNotIn("vocab/n5/README.md", index)
                self.assertNotIn("vocab/n4/README.md", index)
                self.assertNotIn("vocab/n3/README.md", index)
            finally:
                build_vocab.VOCAB_DIR = original_vocab_dir
                build_vocab.ROOT = original_root


if __name__ == "__main__":
    unittest.main()
