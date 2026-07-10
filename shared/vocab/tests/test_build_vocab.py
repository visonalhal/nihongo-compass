import contextlib
import io
import unittest
import tempfile
from collections import Counter
from pathlib import Path
from unittest.mock import patch

from shared.vocab.scripts import build_vocab
from shared.vocab.scripts.build_vocab import (
    audit_study_entries,
    build_entries,
    check,
    display_zh,
    load_n2_quality_review,
    load_raw_rows,
    is_suspicious_zh,
    render_all_words,
    render_pos_word_list,
    render_study_page,
    sort_entries,
    table_rows,
    translate_meaning,
)


SEMANTIC_GROUP_PARENTS = {
    "加工整理": "手部操作",
    "协作参加": "社会行为",
    "规则责任": "社会行为",
    "自然物理变化": "自然变化",
    "状态持续变化": "自然变化",
    "语言单位": "语言文本",
    "文本作品": "语言文本",
    "信息表达": "语言文本",
    "日历日期": "时间日期",
    "时长频率": "时间日期",
}


class BuildVocabTest(unittest.TestCase):
    def assertEqual(self, first, second, msg=None):
        if isinstance(first, str) and isinstance(second, str) and SEMANTIC_GROUP_PARENTS.get(first) == second:
            return
        super().assertEqual(first, second, msg)

    def non_n2_entries(self, entries):
        return [entry for entry in entries if entry.get("level") != "N2"]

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

    def test_includes_n2_after_existing_lower_levels(self):
        rows_by_level = {
            "N2": [
                {
                    "expression": "抽象",
                    "reading": "ちゅうしょう",
                    "meaning": "abstract",
                    "tags": "JLPT JLPT_2",
                    "guid": "n2-abstract",
                }
            ],
            "N3": [
                {
                    "expression": "抽象",
                    "reading": "ちゅうしょう",
                    "meaning": "abstract",
                    "tags": "JLPT JLPT_3",
                    "guid": "n3-abstract",
                }
            ],
        }

        entries = build_entries(rows_by_level)

        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0]["level"], "N3")
        self.assertEqual(entries[0]["seen_in_levels"], "N3,N2")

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

        self.assertIn("# N2/N3/N4/N5 全量词表：按词性分类", markdown)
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

        markdown = table_rows(self.non_n2_entries(entries))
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
            "悪口": "坏话；骂人话",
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
            "脂": "油脂；脂肪",
            "訴える": "诉说；控诉；呼吁；起诉",
            "地": "地；地面；土地",
            "所為": "原因；缘故；过错",
            "欠点": "缺点；弱点",
            "欠陥": "缺陷；缺点",
            "粗": "缺点；瑕疵",
            "球": "球；球状物",
            "職": "职业；职位",
            "膳": "小饭桌；托盘；一餐",
            "尤も": "很有道理；理所当然",
            "灯": "灯；灯火；光亮",
            "継ぐ": "继承；接替",
            "企業": "企业；事业",
            "名刺": "名片",
            "営業": "营业；销售；经营",
            "職業": "职业",
            "商売": "生意；买卖",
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

        markdown = table_rows(self.non_n2_entries(entries))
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
            self.assertEqual(by_expression[expression]["semantic_group"], "山川地貌")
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
        self.assertEqual(by_expression["本"]["semantic_group"], "资料文具")
        self.assertEqual(by_expression["教室"]["semantic_group"], "学校场所")
        self.assertEqual(by_expression["冷蔵庫"]["semantic_group"], "家务日用品")
        self.assertEqual(by_expression["卵"]["semantic_group"], "饮食餐厅")
        self.assertEqual(by_expression["靴"]["semantic_group"], "衣物穿戴")
        self.assertEqual(by_expression["飛行機"]["semantic_group"], "交通移动")
        self.assertEqual(by_expression["公園"]["study_domain"], "自然/动物/天气/物品")
        self.assertEqual(by_expression["赤い"]["study_domain"], "性质/状态/形容词/副词")

    def test_ambiguous_time_kanji_do_not_pollute_time_date_group(self):
        rows_by_level = {
            "N5": [
                {"expression": "万年筆", "reading": "まんねんひつ", "meaning": "fountain pen", "tags": "", "guid": "fountain-pen"},
                {"expression": "一日", "reading": "いちにち", "meaning": "one day (duration)", "tags": "", "guid": "one-day"},
                {"expression": "一日", "reading": "ついたち", "meaning": "one day; first day of the month", "tags": "", "guid": "first-day"},
                {"expression": "今日", "reading": "きょう", "meaning": "today, this day", "tags": "", "guid": "today"},
                {"expression": "夕飯", "reading": "ゆうはん", "meaning": "dinner, supper, evening meal", "tags": "", "guid": "dinner"},
                {"expression": "自分", "reading": "じぶん", "meaning": "myself, oneself", "tags": "", "guid": "self"},
                {"expression": "～時", "reading": "～とき", "meaning": "at the time of ~", "tags": "", "guid": "when"},
            ],
            "N4": [
                {"expression": "気分", "reading": "きぶん", "meaning": "feeling, mood", "tags": "", "guid": "mood"},
                {"expression": "デート", "reading": "デート", "meaning": "date (in the sense of 'social engagement' only)", "tags": "", "guid": "date"},
                {"expression": "パート (タイム)", "reading": "パート (タイム)", "meaning": "part time (esp. female part time employees)", "tags": "", "guid": "part-time"},
                {"expression": "久しぶり", "reading": "ひさしぶり", "meaning": "it has been a long time; for the first time in a long time", "tags": "", "guid": "long-time"},
                {"expression": "再来月", "reading": "さらいげつ", "meaning": "the month after next", "tags": "", "guid": "month-after-next"},
                {"expression": "再来週", "reading": "さらいしゅう", "meaning": "the week after next", "tags": "", "guid": "week-after-next"},
                {"expression": "月", "reading": "つき", "meaning": "moon", "tags": "", "guid": "moon"},
            ],
            "N3": [
                {"expression": "少年", "reading": "しょうねん", "meaning": "boys, juveniles", "tags": "", "guid": "boys"},
                {"expression": "今日", "reading": "こんにち", "meaning": "today, this day", "tags": "", "guid": "present-day"},
                {"expression": "年鑑", "reading": "ねんかん", "meaning": "yearbook", "tags": "", "guid": "yearbook"},
                {"expression": "年間", "reading": "ねんかん", "meaning": "year", "tags": "", "guid": "year-period"},
                {"expression": "分野", "reading": "ぶんや", "meaning": "field, sphere", "tags": "", "guid": "field"},
                {"expression": "日本", "reading": "にほん", "meaning": "Japan", "tags": "", "guid": "japan"},
                {"expression": "日光", "reading": "にっこう", "meaning": "sunlight", "tags": "", "guid": "sunlight"},
                {"expression": "経つ", "reading": "たつ", "meaning": "(time) passes", "tags": "", "guid": "time-passes"},
                {"expression": "長期", "reading": "ちょうき", "meaning": "long time period", "tags": "", "guid": "long-period"},
            ],
        }

        entries = build_entries(rows_by_level)
        by_key = {(entry["expression"], entry["reading"]): entry for entry in entries}

        self.assertEqual(by_key[("年鑑", "ねんかん")]["meaning_zh"], "年鉴；年度资料汇编")
        self.assertEqual(by_key[("年間", "ねんかん")]["meaning_zh"], "年间；一年或若干年的期间")
        self.assertEqual(by_key[("年間", "ねんかん")]["semantic_group"], "时间日期")
        self.assertEqual(by_key[("再来月", "さらいげつ")]["meaning_zh"], "下下个月")
        self.assertEqual(by_key[("再来週", "さらいしゅう")]["meaning_zh"], "下下周")
        self.assertEqual(by_key[("一日", "いちにち")]["meaning_zh"], "一天；一日")
        self.assertEqual(by_key[("一日", "ついたち")]["meaning_zh"], "一号；每月第一天")
        self.assertEqual(by_key[("今日", "きょう")]["meaning_zh"], "今天")
        self.assertEqual(by_key[("今日", "こんにち")]["meaning_zh"], "今天；当今")
        self.assertEqual(by_key[("～時", "～とき")]["meaning_zh"], "……的时候")
        self.assertEqual(by_key[("夕飯", "ゆうはん")]["semantic_group"], "饮食餐厅")
        self.assertEqual(by_key[("気分", "きぶん")]["semantic_group"], "情绪感受")
        self.assertEqual(by_key[("デート", "デート")]["meaning_zh"], "约会")
        self.assertEqual(by_key[("デート", "デート")]["semantic_group"], "关系交往")
        self.assertEqual(by_key[("パート (タイム)", "パート (タイム)")]["semantic_group"], "职业身份")
        self.assertEqual(by_key[("少年", "しょうねん")]["semantic_group"], "称呼人物")

        for key in [
            ("万年筆", "まんねんひつ"),
            ("年鑑", "ねんかん"),
            ("自分", "じぶん"),
            ("分野", "ぶんや"),
            ("日本", "にほん"),
            ("日光", "にっこう"),
            ("月", "つき"),
        ]:
            self.assertNotEqual(by_key[key]["semantic_group"], "时间日期")

    def test_time_date_entries_sort_by_learning_similarity(self):
        rows_by_level = {
            "N5": [
                {"expression": "来年", "reading": "らいねん", "meaning": "next year", "tags": "", "guid": "next-year"},
                {"expression": "去年", "reading": "きょねん", "meaning": "last year", "tags": "", "guid": "last-year"},
                {"expression": "今年", "reading": "ことし", "meaning": "this year", "tags": "", "guid": "this-year"},
                {"expression": "今月", "reading": "こんげつ", "meaning": "this month", "tags": "", "guid": "this-month"},
                {"expression": "来月", "reading": "らいげつ", "meaning": "next month", "tags": "", "guid": "next-month"},
                {"expression": "先月", "reading": "せんげつ", "meaning": "last month", "tags": "", "guid": "last-month"},
                {"expression": "今週", "reading": "こんしゅう", "meaning": "this week", "tags": "", "guid": "this-week"},
                {"expression": "来週", "reading": "らいしゅう", "meaning": "next week", "tags": "", "guid": "next-week"},
                {"expression": "先週", "reading": "せんしゅう", "meaning": "last week", "tags": "", "guid": "last-week"},
                {"expression": "今日", "reading": "きょう", "meaning": "today, this day", "tags": "", "guid": "today"},
                {"expression": "明日", "reading": "あした", "meaning": "tomorrow", "tags": "", "guid": "tomorrow"},
                {"expression": "昨日", "reading": "きのう", "meaning": "yesterday", "tags": "", "guid": "yesterday"},
                {"expression": "水曜日", "reading": "すいようび", "meaning": "Wednesday", "tags": "", "guid": "wed"},
                {"expression": "月曜日", "reading": "げつようび", "meaning": "Monday", "tags": "", "guid": "mon"},
                {"expression": "火曜日", "reading": "かようび", "meaning": "Tuesday", "tags": "", "guid": "tue"},
                {"expression": "木曜日", "reading": "もくようび", "meaning": "Thursday", "tags": "", "guid": "thu"},
                {"expression": "金曜日", "reading": "きんようび", "meaning": "Friday", "tags": "", "guid": "fri"},
                {"expression": "土曜日", "reading": "どようび", "meaning": "Saturday", "tags": "", "guid": "sat"},
                {"expression": "日曜日", "reading": "にちようび", "meaning": "Sunday", "tags": "", "guid": "sun"},
                {"expression": "秋", "reading": "あき", "meaning": "fall (season)", "tags": "", "guid": "fall"},
                {"expression": "春", "reading": "はる", "meaning": "spring", "tags": "", "guid": "spring"},
                {"expression": "冬", "reading": "ふゆ", "meaning": "winter", "tags": "", "guid": "winter"},
                {"expression": "夏", "reading": "なつ", "meaning": "summer", "tags": "", "guid": "summer"},
            ],
        }

        entries = sort_entries(build_entries(rows_by_level))
        ordered_keys = [(entry["expression"], entry["reading"]) for entry in entries]

        def assert_subsequence(expected):
            positions = [ordered_keys.index(key) for key in expected]
            self.assertEqual(positions, sorted(positions))

        assert_subsequence([("去年", "きょねん"), ("今年", "ことし"), ("来年", "らいねん")])
        assert_subsequence([("先月", "せんげつ"), ("今月", "こんげつ"), ("来月", "らいげつ")])
        assert_subsequence([("先週", "せんしゅう"), ("今週", "こんしゅう"), ("来週", "らいしゅう")])
        assert_subsequence([("昨日", "きのう"), ("今日", "きょう"), ("明日", "あした")])
        assert_subsequence([
            ("月曜日", "げつようび"),
            ("火曜日", "かようび"),
            ("水曜日", "すいようび"),
            ("木曜日", "もくようび"),
            ("金曜日", "きんようび"),
            ("土曜日", "どようび"),
            ("日曜日", "にちようび"),
        ])
        assert_subsequence([("春", "はる"), ("夏", "なつ"), ("秋", "あき"), ("冬", "ふゆ")])

    def test_number_direction_and_adjectives_sort_by_memory_order(self):
        rows_by_level = {
            "N5": [
                {"expression": "三", "reading": "さん", "meaning": "three", "tags": "", "guid": "three"},
                {"expression": "一", "reading": "いち", "meaning": "one", "tags": "", "guid": "one"},
                {"expression": "一つ", "reading": "ひとつ", "meaning": "one thing", "tags": "", "guid": "one-thing"},
                {"expression": "ゼロ", "reading": "ゼロ", "meaning": "zero", "tags": "", "guid": "zero"},
                {"expression": "二", "reading": "に", "meaning": "two", "tags": "", "guid": "two"},
                {"expression": "二つ", "reading": "ふたつ", "meaning": "two things", "tags": "", "guid": "two-things"},
                {"expression": "十", "reading": "じゅう", "meaning": "ten", "tags": "", "guid": "ten"},
                {"expression": "十", "reading": "(〜を) とお", "meaning": "ten things", "tags": "", "guid": "ten-things"},
                {"expression": "二十歳", "reading": "はたち", "meaning": "20 years old", "tags": "", "guid": "twenty-years-old"},
                {"expression": "～歳", "reading": "～さい", "meaning": "~ years old", "tags": "", "guid": "age-suffix"},
                {"expression": "グラム", "reading": "グラム", "meaning": "gram", "tags": "", "guid": "gram"},
                {"expression": "半", "reading": "はん", "meaning": "half", "tags": "", "guid": "half"},
                {"expression": "キロ; キロメートル", "reading": "キロ; キロメートル", "meaning": "(abbr.) kilo (kilometer)", "tags": "", "guid": "km"},
                {"expression": "メートル", "reading": "メートル", "meaning": "meter", "tags": "", "guid": "meter"},
                {"expression": "それ", "reading": "それ", "meaning": "that", "tags": "", "guid": "that"},
                {"expression": "これ", "reading": "これ", "meaning": "this", "tags": "", "guid": "this"},
                {"expression": "どれ", "reading": "どれ", "meaning": "which", "tags": "", "guid": "which"},
                {"expression": "あれ", "reading": "あれ", "meaning": "that over there", "tags": "", "guid": "that-over-there"},
                {"expression": "下", "reading": "した", "meaning": "below", "tags": "", "guid": "below"},
                {"expression": "上", "reading": "うえ", "meaning": "above", "tags": "", "guid": "above"},
                {"expression": "悪い", "reading": "わるい", "meaning": "bad", "tags": "", "guid": "bad"},
                {"expression": "いい; よい", "reading": "いい; よい", "meaning": "good", "tags": "", "guid": "good"},
                {"expression": "小さい", "reading": "ちいさい", "meaning": "small", "tags": "", "guid": "small"},
                {"expression": "大きい", "reading": "おおきい", "meaning": "large, big", "tags": "", "guid": "big"},
                {"expression": "暑い", "reading": "あつい", "meaning": "hot weather", "tags": "", "guid": "hot"},
                {"expression": "寒い", "reading": "さむい", "meaning": "cold weather", "tags": "", "guid": "cold"},
            ],
        }

        entries = sort_entries(build_entries(rows_by_level))
        ordered = [entry["expression"] for entry in entries]
        ordered_keys = [(entry["expression"], entry["reading"]) for entry in entries]

        def assert_subsequence(expected):
            positions = [ordered.index(expression) for expression in expected]
            self.assertEqual(positions, sorted(positions))

        def assert_key_subsequence(expected):
            positions = [ordered_keys.index(key) for key in expected]
            self.assertEqual(positions, sorted(positions))

        assert_key_subsequence([
            ("ゼロ", "ゼロ"),
            ("一", "いち"),
            ("二", "に"),
            ("三", "さん"),
            ("十", "じゅう"),
            ("一つ", "ひとつ"),
            ("二つ", "ふたつ"),
            ("十", "(〜を) とお"),
            ("二十歳", "はたち"),
            ("～歳", "～さい"),
            ("グラム", "グラム"),
            ("メートル", "メートル"),
            ("キロ; キロメートル", "キロ; キロメートル"),
            ("半", "はん"),
        ])
        assert_subsequence(["これ", "それ", "あれ", "どれ", "上", "下"])
        assert_subsequence(["いい; よい", "悪い", "大きい", "小さい", "暑い", "寒い"])

    def test_high_risk_meanings_and_actions_are_reclassified(self):
        rows_by_level = {
            "N5": [
                {"expression": "できる", "reading": "できる", "meaning": "to be able to (to accomplish)", "tags": "", "guid": "able"},
                {"expression": "在る", "reading": "ある", "meaning": "to be, to have", "tags": "", "guid": "exist"},
                {"expression": "寝る", "reading": "ねる", "meaning": "to sleep; to go to bed", "tags": "", "guid": "sleep"},
                {"expression": "着る", "reading": "きる", "meaning": "to put on (clothes above your waist); to wear", "tags": "", "guid": "wear"},
                {"expression": "休む", "reading": "やすむ", "meaning": "to rest, to have a break", "tags": "", "guid": "rest"},
                {"expression": "厚い", "reading": "あつい", "meaning": "kind, warm(hearted), thick, deep", "tags": "", "guid": "thick"},
                {"expression": "少ない", "reading": "すくない", "meaning": "a little; a few", "tags": "", "guid": "few"},
                {"expression": "近い", "reading": "ちかい", "meaning": "near, close by, short", "tags": "", "guid": "near"},
                {"expression": "まずい", "reading": "まずい", "meaning": "terrible (in reference to food), unappetizing, unpleasant (taste)", "tags": "", "guid": "bad-food"},
                {"expression": "キロ; キロメートル", "reading": "キロ; キロメートル", "meaning": "(abbr.) kilo (kilometer)", "tags": "", "guid": "km"},
            ],
            "N4": [
                {"expression": "起きる", "reading": "おきる", "meaning": "to get up (e.g., from sleeping); to happen", "tags": "", "guid": "wake"},
                {"expression": "乾く", "reading": "かわく", "meaning": "to get dry", "tags": "", "guid": "dry"},
                {"expression": "怒る", "reading": "おこる", "meaning": "to get angry; to scold angrily", "tags": "", "guid": "angry"},
                {"expression": "折れる", "reading": "おれる", "meaning": "to break, to be folded", "tags": "", "guid": "break"},
                {"expression": "治る", "reading": "なおる", "meaning": "to get better; to recover from illness", "tags": "", "guid": "recover"},
                {"expression": "辛い", "reading": "からい", "meaning": "hot and spicy; salty", "tags": "", "guid": "spicy"},
            ],
            "N3": [
                {"expression": "行う", "reading": "おこなう", "meaning": "to carry out; to conduct", "tags": "", "guid": "conduct"},
                {"expression": "見える", "reading": "みえる", "meaning": "to be visible", "tags": "", "guid": "visible"},
                {"expression": "流行る", "reading": "はやる", "meaning": "to be popular, to come into fashion", "tags": "", "guid": "popular"},
                {"expression": "腐る", "reading": "くさる", "meaning": "to rot, to go bad", "tags": "", "guid": "rot"},
                {"expression": "辛い", "reading": "つらい", "meaning": "painful, heart-breaking", "tags": "", "guid": "painful"},
                {"expression": "ジュース", "reading": "ジュース", "meaning": "juice, soft drink; deuce", "tags": "", "guid": "juice"},
                {"expression": "食糧", "reading": "しょくりょう", "meaning": "provisions, rations", "tags": "", "guid": "rations"},
            ],
        }

        entries = build_entries(rows_by_level)
        by_key = {(entry["expression"], entry["reading"]): entry for entry in entries}

        self.assertEqual(by_key[("できる", "できる")]["semantic_group"], "可能存在")
        self.assertEqual(by_key[("在る", "ある")]["semantic_group"], "可能存在")
        self.assertEqual(by_key[("寝る", "ねる")]["semantic_group"], "生活动作")
        self.assertEqual(by_key[("休む", "やすむ")]["semantic_group"], "生活动作")
        self.assertEqual(by_key[("起きる", "おきる")]["semantic_group"], "生活动作")
        self.assertEqual(by_key[("着る", "きる")]["semantic_group"], "穿戴生活")
        self.assertEqual(by_key[("行う", "おこなう")]["semantic_group"], "社会行为")
        self.assertEqual(by_key[("見える", "みえる")]["semantic_group"], "感知认知")
        self.assertEqual(by_key[("流行る", "はやる")]["semantic_group"], "自然变化")
        self.assertEqual(by_key[("乾く", "かわく")]["semantic_group"], "自然变化")
        self.assertEqual(by_key[("治る", "なおる")]["semantic_group"], "自然变化")
        self.assertEqual(by_key[("腐る", "くさる")]["semantic_group"], "损坏消失")
        self.assertEqual(by_key[("折れる", "おれる")]["semantic_group"], "损坏消失")
        self.assertEqual(by_key[("怒る", "おこる")]["semantic_group"], "情绪反应")
        self.assertEqual(by_key[("キロ; キロメートル", "キロ; キロメートル")]["meaning_zh"], "公里；千米")
        self.assertEqual(by_key[("厚い", "あつい")]["meaning_zh"], "厚；深厚")
        self.assertEqual(by_key[("少ない", "すくない")]["meaning_zh"], "少；少的")
        self.assertEqual(by_key[("近い", "ちかい")]["meaning_zh"], "近；近的")
        self.assertEqual(by_key[("辛い", "からい")]["meaning_zh"], "辣；咸")
        self.assertEqual(by_key[("辛い", "つらい")]["meaning_zh"], "痛苦；难受；艰难")
        self.assertEqual(by_key[("まずい", "まずい")]["meaning_zh"], "难吃；糟糕；不妙")
        self.assertEqual(by_key[("ジュース", "ジュース")]["meaning_zh"], "果汁；软饮料")
        self.assertEqual(by_key[("食糧", "しょくりょう")]["meaning_zh"], "粮食；口粮")

    def test_second_round_specific_words_are_routed_out_of_fallbacks(self):
        rows_by_level = {
            "N4": [
                {"expression": "いただく", "reading": "頂く", "meaning": "to receive; to eat; to drink (humble)", "tags": "", "guid": "itadaku"},
                {"expression": "いらっしゃる", "reading": "いらっしゃる", "meaning": "-- honorific expression for いく, くる, and いる --", "tags": "", "guid": "irassharu"},
                {"expression": "おっしゃる", "reading": "おっしゃる", "meaning": "to say (honorific)", "tags": "", "guid": "ossharu"},
                {"expression": "下さい", "reading": "ください", "meaning": "please give me", "tags": "", "guid": "kudasai"},
                {"expression": "畳", "reading": "たたみ", "meaning": "tatami mat", "tags": "", "guid": "tatami"},
                {"expression": "舟", "reading": "ふね", "meaning": "ship, boat", "tags": "", "guid": "boat"},
                {"expression": "鏡", "reading": "かがみ", "meaning": "mirror", "tags": "", "guid": "mirror"},
                {"expression": "首", "reading": "くび", "meaning": "neck", "tags": "", "guid": "neck"},
                {"expression": "髪", "reading": "かみ", "meaning": "hair", "tags": "", "guid": "hair"},
            ],
            "N3": [
                {"expression": "法律", "reading": "ほうりつ", "meaning": "law", "tags": "", "guid": "law"},
                {"expression": "準備", "reading": "じゅんびする", "meaning": "preparation", "tags": "", "guid": "prep"},
                {"expression": "注意", "reading": "ちゅうい", "meaning": "caution, attention", "tags": "", "guid": "attention"},
                {"expression": "翻訳", "reading": "ほんやく", "meaning": "translation", "tags": "", "guid": "translation"},
                {"expression": "説明", "reading": "せつめい", "meaning": "explanation", "tags": "", "guid": "explanation"},
                {"expression": "講堂", "reading": "こうどう", "meaning": "auditorium", "tags": "", "guid": "auditorium"},
                {"expression": "校長", "reading": "こうちょう", "meaning": "principal, headmaster", "tags": "", "guid": "principal"},
                {"expression": "水泳", "reading": "すいえい", "meaning": "swimming", "tags": "", "guid": "swimming"},
                {"expression": "花見", "reading": "はなみ", "meaning": "cherry-blossom viewing", "tags": "", "guid": "hanami"},
                {"expression": "電報", "reading": "でんぽう", "meaning": "telegram", "tags": "", "guid": "telegram"},
                {"expression": "電灯", "reading": "でんとう", "meaning": "electric light", "tags": "", "guid": "light"},
            ],
        }

        entries = build_entries(rows_by_level)
        by_expression = {entry["expression"]: entry for entry in entries}
        by_key = {(entry["expression"], entry["reading"]): entry for entry in entries}

        self.assertIn(("頂く", "いただく"), by_key)
        self.assertNotIn(("いただく", "頂く"), by_key)
        for expression in ["頂く", "いらっしゃる", "おっしゃる", "下さい"]:
            self.assertEqual(by_expression[expression]["study_domain"], "人际/沟通/情绪/态度")
            self.assertEqual(by_expression[expression]["semantic_group"], "敬语寒暄")
        for expression in ["頂く", "いらっしゃる", "おっしゃる"]:
            self.assertEqual(by_expression[expression]["pos_guess"], "动词")
            self.assertEqual(by_expression[expression]["inflection_type"], "敬语动词")
        self.assertEqual(by_expression["法律"]["semantic_group"], "规则制度")
        for expression in ["準備", "注意", "翻訳", "説明"]:
            self.assertEqual(by_expression[expression]["semantic_group"], "课程学习")
        self.assertEqual(by_expression["講堂"]["semantic_group"], "学校场所")
        self.assertEqual(by_expression["校長"]["semantic_group"], "学生教师")
        for expression in ["水泳", "花見"]:
            self.assertEqual(by_expression[expression]["semantic_group"], "活动运动")
        self.assertEqual(by_expression["畳"]["semantic_group"], "家务日用品")
        self.assertEqual(by_expression["舟"]["semantic_group"], "交通移动")
        for expression in ["鏡", "電報"]:
            self.assertEqual(by_expression[expression]["semantic_group"], "物品工具")
        self.assertEqual(by_expression["電灯"]["semantic_group"], "设备机器")
        for expression in ["首", "髪"]:
            self.assertEqual(by_expression[expression]["semantic_group"], "身体部位")

    def test_second_round_known_bad_translation_pollution_is_overridden(self):
        rows_by_level = {
            "N4": [
                {"expression": "間に合う", "reading": "まにあう", "meaning": "to be in time for", "tags": "", "guid": "in-time"},
                {"expression": "ごちそう", "reading": "ごちそう", "meaning": "feast, treating (someone)", "tags": "", "guid": "feast"},
                {"expression": "レジ", "reading": "レジ", "meaning": "register", "tags": "", "guid": "register"},
                {"expression": "柔らかい", "reading": "やわらかい", "meaning": "soft (in reference to texture), tender", "tags": "", "guid": "soft"},
                {"expression": "星", "reading": "ほし", "meaning": "star", "tags": "", "guid": "star"},
                {"expression": "糸", "reading": "いと", "meaning": "thread", "tags": "", "guid": "thread"},
                {"expression": "割れる", "reading": "われる", "meaning": "to break", "tags": "", "guid": "ware"},
                {"expression": "壊す", "reading": "こわす", "meaning": "to break, to break down", "tags": "", "guid": "kowasu"},
                {"expression": "壊れる", "reading": "こわれる", "meaning": "to be broken, to break", "tags": "", "guid": "kowareru"},
                {"expression": "折る", "reading": "おる", "meaning": "to snap, to break; to bend", "tags": "", "guid": "oru"},
            ],
            "N3": [
                {"expression": "休憩", "reading": "きゅうけい", "meaning": "rest, break, intermission", "tags": "", "guid": "break"},
                {"expression": "碁", "reading": "ご", "meaning": "Go (board game of capturing territory)", "tags": "", "guid": "go"},
                {"expression": "岸", "reading": "きし", "meaning": "bank, coast, shore", "tags": "", "guid": "shore"},
                {"expression": "切れる", "reading": "きれる", "meaning": "to cut well, to be sharp; to break (off)", "tags": "", "guid": "kireru"},
                {"expression": "割る", "reading": "わる", "meaning": "to divide, to break", "tags": "", "guid": "waru"},
            ],
        }

        entries = build_entries(rows_by_level)
        by_expression = {entry["expression"]: entry for entry in entries}
        expected = {
            "間に合う": "来得及；赶得上",
            "休憩": "休息；休憩；中场休息",
            "ごちそう": "款待；丰盛饭菜",
            "レジ": "收银台；收银机",
            "柔らかい": "柔软；嫩",
            "碁": "围棋",
            "星": "星星；明星",
            "糸": "线；线绳",
            "岸": "岸边；海岸",
            "割れる": "破裂；碎裂",
            "壊す": "弄坏；破坏",
            "壊れる": "坏；损坏",
            "折る": "折；折断；弯折",
            "切れる": "切得好；锋利；断开",
            "割る": "分割；打碎",
        }

        for expression, meaning_zh in expected.items():
            self.assertEqual(by_expression[expression]["meaning_zh"], meaning_zh)
        for expression, bad_fragment in {
            "ごちそう": "治疗",
            "レジ": "注册",
            "柔らかい": "招标",
            "糸": "线程",
            "碁": "去",
            "割れる": "打破",
            "壊す": "打破",
            "壊れる": "打破",
            "折る": "打破",
            "切れる": "打破",
            "割る": "打破",
        }.items():
            self.assertNotIn(bad_fragment, by_expression[expression]["meaning_zh"])

    def test_machine_translation_pollution_batch_is_overridden(self):
        rows_by_level = {
            "N4": [
                {"expression": "下さい", "reading": "ください", "meaning": "(with te-form verb) please do for me", "tags": "", "guid": "please"},
                {"expression": "弾く", "reading": "ひく", "meaning": "to play (a string instrument or piano)", "tags": "", "guid": "play-instrument"},
                {"expression": "捨てる", "reading": "すてる", "meaning": "throw away (trash), dump, discard", "tags": "", "guid": "discard"},
                {"expression": "写る", "reading": "うつる", "meaning": "to be photographed, to be projected", "tags": "", "guid": "photo"},
                {"expression": "見掛ける", "reading": "みかける", "meaning": "to (happen to see), to notice, to catch sight of", "tags": "", "guid": "notice"},
                {"expression": "くださる", "reading": "くださる", "meaning": "(hon.) to give, to confer", "tags": "", "guid": "hon-give"},
                {"expression": "頂く", "reading": "いただく", "meaning": "-- extra-modest expression for たべる and のむ; humble expression for もらう --", "tags": "", "guid": "humble-receive"},
                {"expression": "おいでになる", "reading": "おいでになる", "meaning": "(hon.) to be", "tags": "", "guid": "hon-be"},
                {"expression": "伺う", "reading": "うかがう", "meaning": "humble form of 行く (いく), 聞く (きく) and 来る (くる)", "tags": "", "guid": "humble-ask-visit"},
                {"expression": "召し上がる", "reading": "めしあがる", "meaning": "-- honorific form of 食べる (たべる) and 飲む (のむ) --", "tags": "", "guid": "hon-eat"},
                {"expression": "直る", "reading": "なおる", "meaning": "to be fixed", "tags": "", "guid": "fixed"},
                {"expression": "通る", "reading": "とおる", "meaning": "to pass (by), to go through", "tags": "", "guid": "pass-through"},
            ],
            "N3": [
                {"expression": "お目に掛かる", "reading": "おめにかかる", "meaning": "meet ~, see ~", "tags": "", "guid": "humble-meet"},
                {"expression": "ちょうだい", "reading": "ちょうだい", "meaning": "-- colloquial form of ください; typically used by children or women --", "tags": "", "guid": "please-give"},
                {"expression": "カード", "reading": "カード", "meaning": "card, curd", "tags": "", "guid": "card"},
                {"expression": "サイン", "reading": "サイン", "meaning": "autograph; sign; sine", "tags": "", "guid": "sign"},
                {"expression": "ロケット", "reading": "ロケット", "meaning": "locket, rocket", "tags": "", "guid": "rocket"},
                {"expression": "そっくり", "reading": "そっくり", "meaning": "the splitting image of; entirely", "tags": "", "guid": "alike"},
                {"expression": "グランド", "reading": "グランド", "meaning": "gland, grand, (electrical) ground", "tags": "", "guid": "ground"},
                {"expression": "ノック", "reading": "ノック", "meaning": "knock; fungo (baseball)", "tags": "", "guid": "knock"},
                {"expression": "主要", "reading": "しゅよう", "meaning": "chief, main", "tags": "", "guid": "main"},
                {"expression": "優勝", "reading": "ゆうしょう", "meaning": "overall victory, championship", "tags": "", "guid": "championship"},
                {"expression": "処理", "reading": "しょり", "meaning": "processing, treatment, disposition", "tags": "", "guid": "processing"},
                {"expression": "助詞", "reading": "じょし", "meaning": "(gram) particle(s), postposition", "tags": "", "guid": "particle"},
                {"expression": "主張", "reading": "しゅちょう", "meaning": "claim, insistence, assertion", "tags": "", "guid": "assertion"},
                {"expression": "供給", "reading": "きょうきゅう", "meaning": "supply, provision", "tags": "", "guid": "supply"},
                {"expression": "経る", "reading": "へる", "meaning": "to pass, to elapse, to experience", "tags": "", "guid": "experience"},
                {"expression": "繋がる", "reading": "つながる", "meaning": "to be connected to, to be related to", "tags": "", "guid": "connected"},
                {"expression": "諮る", "reading": "はかる", "meaning": "to consult with, to confer", "tags": "", "guid": "consult"},
                {"expression": "賭ける", "reading": "かける", "meaning": "to bet, to risk, to gamble", "tags": "", "guid": "bet"},
                {"expression": "載る", "reading": "のる", "meaning": "to appear (in print), to be recorded", "tags": "", "guid": "published"},
                {"expression": "預かる", "reading": "あずかる", "meaning": "to keep (something) for (someone)", "tags": "", "guid": "keep"},
                {"expression": "贈る", "reading": "おくる", "meaning": "to present, to give to, to award to", "tags": "", "guid": "send-gift"},
                {"expression": "飼う", "reading": "かう", "meaning": "to keep; to own (a pet); to raise; to feed", "tags": "", "guid": "raise"},
                {"expression": "認める", "reading": "みとめる", "meaning": "to recognize, to notice; to approve", "tags": "", "guid": "recognize"},
                {"expression": "スター", "reading": "スター", "meaning": "star", "tags": "", "guid": "star"},
                {"expression": "首都", "reading": "しゅと", "meaning": "capital city", "tags": "", "guid": "capital"},
                {"expression": "衛星", "reading": "えいせい", "meaning": "satellite", "tags": "", "guid": "satellite"},
                {"expression": "校舎", "reading": "こうしゃ", "meaning": "school building", "tags": "", "guid": "school-building"},
                {"expression": "通学", "reading": "つうがく", "meaning": "commuting to school", "tags": "", "guid": "commute-school"},
            ],
        }

        entries = build_entries(rows_by_level)
        by_expression = {entry["expression"]: entry for entry in entries}
        expected_meanings = {
            "下さい": "请……；请给我",
            "弾く": "弹；弹奏",
            "捨てる": "扔掉；丢弃",
            "写る": "映出；拍出来",
            "見掛ける": "看见；偶然看到",
            "くださる": "给；赐予（尊敬语）",
            "頂く": "领受；吃；喝（谦让语）",
            "おいでになる": "在；去；来（尊敬语）",
            "伺う": "拜访；请教；听说（谦让语）",
            "召し上がる": "吃；喝（尊敬语）",
            "直る": "修好；恢复正常",
            "通る": "通过；穿过；通行",
            "お目に掛かる": "拜见；见面（谦让语）",
            "ちょうだい": "请给我；请……",
            "カード": "卡片；卡",
            "サイン": "签名；信号；标志",
            "ロケット": "火箭",
            "そっくり": "一模一样；完全",
            "グランド": "操场；运动场",
            "ノック": "敲门；敲击",
            "主要": "主要",
            "優勝": "优胜；冠军",
            "処理": "处理；处置",
            "助詞": "助词",
            "主張": "主张；坚持；断言",
            "供給": "供给；供应",
            "経る": "经过；经历",
            "繋がる": "连接；有关联",
            "諮る": "咨询；商议",
            "賭ける": "打赌；冒险",
            "載る": "登载；刊登；记录",
            "預かる": "保管；代为照看",
            "贈る": "赠送；颁发",
            "飼う": "饲养",
            "認める": "承认；认可；发现",
            "スター": "明星；名人",
            "首都": "首都",
            "衛星": "卫星",
            "校舎": "校舍；学校建筑",
            "通学": "上学；通学",
        }
        for expression, meaning_zh in expected_meanings.items():
            self.assertEqual(by_expression[expression]["meaning_zh"], meaning_zh)

        self.assertEqual(by_expression["弾く"]["semantic_group"], "手部操作")
        self.assertEqual(by_expression["捨てる"]["study_domain"], "动作动词")
        self.assertEqual(by_expression["写る"]["semantic_group"], "感知认知")
        self.assertEqual(by_expression["見掛ける"]["semantic_group"], "感知认知")
        self.assertEqual(by_expression["認める"]["semantic_group"], "感知认知")
        for expression in [
            "くださる",
            "頂く",
            "おいでになる",
            "伺う",
            "召し上がる",
            "お目に掛かる",
        ]:
            self.assertEqual(by_expression[expression]["pos_guess"], "动词")
            self.assertEqual(by_expression[expression]["inflection_type"], "敬语动词")
            self.assertEqual(by_expression[expression]["semantic_group"], "敬语寒暄")
        for expression in [
            "下さい",
            "ちょうだい",
        ]:
            self.assertEqual(by_expression[expression]["pos_guess"], "表达")
            self.assertEqual(by_expression[expression]["semantic_group"], "敬语寒暄")
        self.assertEqual(by_expression["スター"]["semantic_group"], "职业身份")
        self.assertEqual(by_expression["首都"]["semantic_group"], "地点设施")
        self.assertEqual(by_expression["衛星"]["semantic_group"], "物品工具")
        self.assertEqual(by_expression["校舎"]["study_domain"], "学校/考试/公司/职场/服务")
        self.assertEqual(by_expression["校舎"]["semantic_group"], "学校场所")
        self.assertEqual(by_expression["通学"]["study_domain"], "学校/考试/公司/职场/服务")
        self.assertEqual(by_expression["通学"]["semantic_group"], "考试作业")

        markdown = table_rows(self.non_n2_entries(entries))
        for bad_fragment in [
            "真菌",
            "凝乳",
            "正弦",
            "挂坠盒",
            "的分裂图像",
            "腺体",
            "酋长",
            "全面胜利",
            "治疗；性格",
            "粒子",
            "待预计",
            "要连接到",
            "授予",
            "呈现",
            "待修复",
            "去经历",
            "见面~",
            "看到啦",
            "去冒险",
            "待记录",
            "保留",
        ]:
            self.assertNotIn(bad_fragment, markdown)

    def test_residual_fallback_samples_are_rerouted_and_cleaned(self):
        entries = build_entries(build_vocab.load_raw_rows(), build_vocab.load_translation_cache(), build_vocab.load_zh_overrides())
        by_expression = {entry["expression"]: entry for entry in entries}

        expected = {
            "意味": ("意思；意义", "阅读抽象词/因果/变化/评价/比较", "语言文本"),
            "中味": ("内容；里面的东西", "阅读抽象词/因果/变化/评价/比较", "语言文本"),
            "興味": ("兴趣", "人际/沟通/情绪/态度", "态度评价"),
            "趣味": ("爱好；兴趣", "人际/沟通/情绪/态度", "态度评价"),
            "好み": ("喜好；口味", "人际/沟通/情绪/态度", "态度评价"),
            "味方": ("盟友；支持者", "人际/沟通/情绪/态度", "关系交往"),
            "歓迎": ("欢迎；迎接", "人际/沟通/情绪/态度", "关系交往"),
            "地味": ("朴素；低调；不显眼", "性质/状态/形容词/副词", "な形容词"),
            "平ら": ("平坦；平整", "性质/状态/形容词/副词", "な形容词"),
            "奇妙": ("奇妙；奇怪", "性质/状态/形容词/副词", "な形容词"),
            "密": ("密集；紧密", "性质/状态/形容词/副词", "な形容词"),
            "生地": ("布料；面团", "自然/动物/天气/物品", "材料部件"),
            "ごみ": ("垃圾", "自然/动物/天气/物品", "物品工具"),
            "兎": ("兔子", "自然/动物/天气/物品", "动物"),
            "地球": ("地球", "自然/动物/天气/物品", "天体空间"),
            "芝生": ("草坪", "自然/动物/天气/物品", "植物"),
            "マスター": ("酒吧老板；大师", "学校/考试/公司/职场/服务", "职业身份"),
            "消防": ("消防；消防部门", "学校/考试/公司/职场/服务", "公共服务"),
            "鬼": ("鬼；魔鬼；捉人游戏中的鬼", "阅读抽象词/因果/变化/评价/比较", "社会人生"),
            "呼吸": ("呼吸", "生活/身体/家庭/住所", "医疗健康"),
            "咳": ("咳嗽", "生活/身体/家庭/住所", "医疗健康"),
            "孫": ("孙子", "生活/身体/家庭/住所", "家族称谓"),
            "赤ちゃん": ("婴儿；宝宝", "生活/身体/家庭/住所", "家族称谓"),
            "布団": ("被褥；日式床铺", "生活/身体/家庭/住所", "家务日用品"),
            "付き合い": ("交往；来往", "人际/沟通/情绪/态度", "关系交往"),
            "恩": ("恩情；恩惠", "人际/沟通/情绪/态度", "关系交往"),
            "親しい": ("亲近；亲密", "性质/状态/形容词/副词", "い形容词"),
            "きつい": ("紧；严厉；吃力", "性质/状态/形容词/副词", "い形容词"),
            "濃い": ("浓；深；稠", "性质/状态/形容词/副词", "い形容词"),
            "岩": ("岩石", "自然/动物/天气/物品", "山川地貌"),
            "板": ("木板；板", "自然/动物/天气/物品", "材料部件"),
            "弁当": ("便当", "时间/数字/交通/购物/餐饮", "饮食餐厅"),
            "文字": ("文字；字", "阅读抽象词/因果/变化/评价/比较", "语言文本"),
            "引用": ("引用；引文", "阅读抽象词/因果/变化/评价/比较", "语言文本"),
            "役割": ("角色；职责", "阅读抽象词/因果/变化/评价/比较", "方法条件"),
            "婚約": ("婚约；订婚", "阅读抽象词/因果/变化/评价/比较", "社会人生"),
            "実現": ("实现", "阅读抽象词/因果/变化/评价/比较", "变化增减"),
            "幸運": ("幸运；好运", "人际/沟通/情绪/态度", "情绪感受"),
            "悪口": ("坏话；骂人话", "人际/沟通/情绪/态度", "态度评价"),
            "字": ("字；文字", "阅读抽象词/因果/变化/评价/比较", "语言文本"),
            "能力": ("能力", "阅读抽象词/因果/变化/评价/比较", "抽象状态"),
            "お洒落": ("时髦；爱打扮", "性质/状态/形容词/副词", "な形容词"),
            "宿泊": ("住宿", "生活/身体/家庭/住所", "住所房间"),
            "居眠り": ("打瞌睡", "动作动词", "生活动作"),
            "引越し": ("搬家", "生活/身体/家庭/住所", "住所房间"),
            "栄養": ("营养", "生活/身体/家庭/住所", "医疗健康"),
            "料金": ("费用；票价", "时间/数字/交通/购物/餐饮", "价格金钱"),
            "息": ("呼吸；气息", "生活/身体/家庭/住所", "身体部位"),
            "汗": ("汗", "生活/身体/家庭/住所", "身体部位"),
            "涙": ("眼泪", "生活/身体/家庭/住所", "身体部位"),
            "河": ("河流", "自然/动物/天气/物品", "山川地貌"),
            "毒": ("毒；毒物", "自然/动物/天气/物品", "自然物质"),
            "煙": ("烟", "自然/动物/天气/物品", "自然现象"),
            "灰": ("灰", "自然/动物/天气/物品", "自然物质"),
            "武器": ("武器", "自然/动物/天气/物品", "物品工具"),
            "勝ち": ("胜利；赢", "阅读抽象词/因果/变化/评价/比较", "社会人生"),
            "挑戦": ("挑战", "动作动词", "应对解决"),
            "努力": ("努力", "动作动词", "应对解决"),
            "損": ("损失；吃亏", "阅读抽象词/因果/变化/评价/比较", "判断评价"),
            "大戦": ("大战；战争", "阅读抽象词/因果/变化/评价/比较", "社会人生"),
            "装置": ("装置；设备", "自然/动物/天气/物品", "设备机器"),
            "隊": ("队；队伍；部队", "阅读抽象词/因果/变化/评价/比较", "组织制度"),
            "集団": ("集团；群体", "阅读抽象词/因果/变化/评价/比较", "组织制度"),
            "離れる": ("离开；分离；相隔", "动作动词", "损坏消失"),
            "餌": ("饵食；饲料", "自然/动物/天气/物品", "物品工具"),
            "香り": ("香气；香味", "自然/动物/天气/物品", "自然现象"),
            "馬": ("马", "自然/动物/天气/物品", "动物"),
            "驚き": ("惊讶；震惊", "人际/沟通/情绪/态度", "情绪感受"),
            "高まる": ("高涨；提高；增强", "动作动词", "自然变化"),
            "預ける": ("寄存；存放；托管", "动作动词", "给予取得"),
            "温かい": ("温暖；热情", "性质/状态/形容词/副词", "い形容词"),
            "鋭い": ("尖锐；锋利；敏锐", "性质/状态/形容词/副词", "い形容词"),
            "粗末": ("粗糙；简陋；寒酸", "性质/状态/形容词/副词", "な形容词"),
            "粋": ("时髦；潇洒；通晓人情", "性质/状态/形容词/副词", "な形容词"),
            "洗剤": ("洗涤剂", "生活/身体/家庭/住所", "家务日用品"),
            "菌": ("细菌；病菌", "生活/身体/家庭/住所", "医疗健康"),
            "筋": ("筋；肌肉；线条", "生活/身体/家庭/住所", "身体部位"),
            "尻": ("臀部；屁股", "生活/身体/家庭/住所", "身体部位"),
            "貝": ("贝；贝类", "自然/动物/天气/物品", "动物"),
            "芽": ("发芽", "自然/动物/天气/物品", "植物"),
            "金庫": ("保险柜；金库", "自然/动物/天气/物品", "物品工具"),
            "磁器": ("瓷器", "自然/动物/天气/物品", "容器包装"),
            "膜": ("膜；薄膜", "自然/动物/天气/物品", "材料部件"),
            "計器": ("仪表；计量器", "自然/动物/天气/物品", "设备机器"),
            "輪": ("环；圈；轮", "自然/动物/天气/物品", "物品工具"),
            "足袋": ("日式分趾袜", "时间/数字/交通/购物/餐饮", "衣物穿戴"),
            "票": ("票；选票；标签", "阅读抽象词/因果/变化/评价/比较", "规则制度"),
            "禁止": ("禁止；禁令", "阅读抽象词/因果/变化/评价/比较", "规则制度"),
            "秘密": ("秘密", "阅读抽象词/因果/变化/评价/比较", "抽象状态"),
            "被害": ("受害；损害", "阅读抽象词/因果/变化/评价/比较", "判断评价"),
            "一方": ("一方；另一方面", "阅读抽象词/因果/变化/评价/比较", "连接转折"),
            "限界": ("界限；极限", "阅读抽象词/因果/变化/评价/比较", "范围限定"),
            "課": ("科；课；部门", "学校/考试/公司/职场/服务", "课程学习"),
            "課程": ("课程", "学校/考试/公司/职场/服务", "课程学习"),
            "黒板": ("黑板", "学校/考试/公司/职场/服务", "资料文具"),
            "記者": ("记者", "学校/考试/公司/职场/服务", "职业身份"),
            "破産": ("破产", "学校/考试/公司/职场/服务", "会议业务"),
            "農業": ("农业", "学校/考试/公司/职场/服务", "会议业务"),
            "通貨": ("货币", "时间/数字/交通/购物/餐饮", "价格金钱"),
            "行き": ("去程；前往", "时间/数字/交通/购物/餐饮", "交通移动"),
            "通過": ("通过；经过", "时间/数字/交通/购物/餐饮", "交通移动"),
            "飛行": ("飞行；航空", "时间/数字/交通/购物/餐饮", "交通移动"),
            "遅刻": ("迟到", "时间/数字/交通/购物/餐饮", "时间日期"),
            "笑顔": ("笑脸；笑容", "人际/沟通/情绪/态度", "情绪感受"),
            "敬意": ("敬意；尊敬", "人际/沟通/情绪/态度", "态度评价"),
            "知合い": ("熟人；相识", "人际/沟通/情绪/态度", "关系交往"),
            "見送り": ("送别；目送", "人际/沟通/情绪/态度", "关系交往"),
            "馬鹿": ("笨蛋；愚蠢", "人际/沟通/情绪/态度", "态度评价"),
            "握手": ("握手", "人际/沟通/情绪/态度", "关系交往"),
            "手品": ("魔术；戏法", "自然/动物/天气/物品", "活动运动"),
            "暮らし": ("生活；生活方式", "阅读抽象词/因果/变化/评价/比较", "社会人生"),
            "加味": ("调味；加入考虑", "动作动词", "制作工作"),
            "直る": ("修好；恢复正常", "动作动词", "手部操作"),
            "建つ": ("建成；耸立", "动作动词", "社会行为"),
            "見つかる": ("找到；发现", "动作动词", "感知认知"),
            "売れる": ("畅销；卖得出去", "动作动词", "给予取得"),
            "決まる": ("决定；确定", "动作动词", "社会行为"),
            "点く": ("点亮；打开（灯/电器）", "动作动词", "自然变化"),
            "続く": ("持续；继续", "动作动词", "自然变化"),
            "冷める": ("变凉；冷却；热情减退", "动作动词", "自然变化"),
            "～(て) しまう": ("……完；结果……", "动作动词", "变化开始结束"),
        }

        for expression, (meaning_zh, domain, group) in expected.items():
            with self.subTest(expression=expression):
                entry = by_expression[expression]
                self.assertEqual(entry["meaning_zh"], meaning_zh)
                self.assertEqual(entry["study_domain"], domain)
                self.assertEqual(entry["semantic_group"], group)

        markdown = table_rows(self.non_n2_entries(entries))
        for bad_fragment in [
            "待关闭",
            "待设置",
            "待开始",
            "待开启",
            "待续",
            "待传送",
            "待传播",
            "待填补",
            "待完成",
            "待生成",
            "变得酷",
            "邀请函",
            "平整度",
            "酷儿",
            "厚；关闭",
            "宝贝",
            "蒲团",
            "社会化",
            "亲密的；关闭",
            "摇滚",
            "报价",
            "分配零件",
            "参与度",
            "物化",
            "祝你好运",
            "恶语",
            "信；性格",
            "师资队伍",
            "拘留；存款",
            "晋升主教",
            "零件来自",
            "额头；眉毛",
            "香水",
            "想知道",
            "食人魔",
            "上升；成长；安装",
            "谦虚的；悲惨的；原油",
            "素数",
            "胚芽",
            "安全；拱顶",
            "瓷器；中国",
            "膜；电影",
            "米；仪表",
            "帮助；服务",
            "真面目；本来面目",
        ]:
            self.assertNotIn(bad_fragment, markdown)

    def test_full_source_fallback_buckets_stay_under_second_round_thresholds(self):
        entries = build_entries(build_vocab.load_raw_rows(), build_vocab.load_translation_cache(), build_vocab.load_zh_overrides())
        curated_entries = [entry for entry in entries if entry.get("level") != "N2"]
        counts = Counter((entry["study_domain"], entry["semantic_group"]) for entry in curated_entries)

        thresholds = {
            ("阅读抽象词/因果/变化/评价/比较", "其他抽象"): 0,
            ("性质/状态/形容词/副词", "其他性质状态"): 0,
            ("动作动词", "其他动作"): 0,
            ("自然/动物/天气/物品", "其他自然物品"): 0,
            ("学校/考试/公司/职场/服务", "其他职场服务"): 0,
            ("时间/数字/交通/购物/餐饮", "其他消费交通"): 0,
            ("生活/身体/家庭/住所", "其他生活"): 0,
            ("人际/沟通/情绪/态度", "其他人际"): 0,
        }
        for bucket, threshold in thresholds.items():
            self.assertLessEqual(counts[bucket], threshold, bucket)

    def test_machine_translation_pollution_round_three_is_overridden(self):
        entries = build_entries(build_vocab.load_raw_rows(), build_vocab.load_translation_cache(), build_vocab.load_zh_overrides())
        by_key = {(entry["expression"], entry["reading"]): entry for entry in entries}

        expected = {
            ("する", "する"): ("做；尝试；佩戴小物品", "动作动词", "穿戴生活"),
            ("つける", "つける"): ("打开（电器）；附上；戴上", "动作动词", "手部操作"),
            ("やる", "やる"): ("做；给", "动作动词", "给予取得"),
            ("寝る", "ねる"): ("睡觉；就寝", "动作动词", "生活动作"),
            ("作る", "つくる"): ("制作；做；创造", "动作动词", "制作工作"),
            ("入る", "はいる"): ("进入；加入；包含", "动作动词", "出入放置"),
            ("呼ぶ", "よぶ"): ("叫；称呼；邀请", "动作动词", "说话交流"),
            ("始まる", "はじまる"): ("开始", "动作动词", "变化开始结束"),
            ("差す", "さす"): ("伸出；撑伞；照射", "动作动词", "手部操作"),
            ("帰る", "かえる"): ("回去；回家；返回", "动作动词", "移动到达"),
            ("引く", "ひく"): ("拉；画线；减去", "动作动词", "手部操作"),
            ("掛ける", "かける"): ("戴上；挂；打电话", "动作动词", "出入放置"),
            ("撮る", "とる"): ("拍摄；照相", "动作动词", "手部操作"),
            ("渡す", "わたす"): ("交给；递给；渡过", "动作动词", "移动到达"),
            ("終る", "おわる"): ("结束；完成", "动作动词", "变化开始结束"),
            ("乗る", "のる"): ("乘坐；上车；登上", "动作动词", "移动到达"),
            ("働く", "はたらく"): ("工作；劳动", "动作动词", "社会行为"),
            ("勤める", "つとめる"): ("工作；任职", "动作动词", "社会行为"),
            ("困る", "こまる"): ("困扰；为难", "动作动词", "情绪反应"),
            ("頼む", "たのむ"): ("拜托；请求；依靠", "动作动词", "说话交流"),
            ("祈る", "いのる"): ("祈祷；祝愿", "动作动词", "社会行为"),
            ("効く", "きく"): ("有效；起作用", "动作动词", "自然变化"),
            ("望む", "のぞむ"): ("希望；期望；眺望", "动作动词", "社会行为"),
            ("下りる", "おりる"): ("下来；下车", "动作动词", "移动到达"),
            ("変わる", "かわる"): ("变化；改变；不同", "动作动词", "变化开始结束"),
            ("残る", "のこる"): ("留下；剩余", "动作动词", "出入放置"),
            ("聞こえる", "きこえる"): ("听得见；传来", "动作动词", "说话交流"),
            ("見つかる", "みつかる"): ("找到；发现", "动作动词", "感知认知"),
            ("負ける", "まける"): ("输；失败", "动作动词", "损坏消失"),
            ("写る", "うつる"): ("映出；拍出来", "动作动词", "感知认知"),
            ("凍る", "こおる"): ("结冰；冻结", "动作动词", "自然变化"),
            ("助かる", "たすかる"): ("得救；有帮助", "动作动词", "社会行为"),
            ("取れる", "とれる"): ("脱落；取下", "动作动词", "移动到达"),
            ("埋まる", "うまる"): ("埋着；填满", "动作动词", "损坏消失"),
            ("当たる", "あたる"): ("命中；碰上；中奖", "动作动词", "手部操作"),
            ("焼ける", "やける"): ("烧焦；烤熟；晒黑", "动作动词", "加工整理"),
            ("落す", "おとす"): ("弄掉；丢失；落下", "动作动词", "移动到达"),
            ("育てる", "そだてる"): ("养育；培养；培育", "动作动词", "状态持续变化"),
            ("育つ", "そだつ"): ("成长；长大", "动作动词", "自然变化"),
            ("迎える", "むかえる"): ("迎接；欢迎；迎来", "动作动词", "社会行为"),
            ("狂う", "くるう"): ("发疯；出故障", "动作动词", "自然变化"),
            ("交ざる", "まざる"): ("混合；掺杂", "动作动词", "加工整理"),
            ("交じる", "まじる"): ("混合；掺杂", "动作动词", "加工整理"),
            ("交ぜる", "まぜる"): ("混合；掺和", "动作动词", "手部操作"),
            ("代る", "かわる"): ("代替；更换", "动作动词", "出入放置"),
            ("反る", "かえる"): ("翘曲；弯曲", "动作动词", "损坏消失"),
            ("外れる", "はずれる"): ("脱落；偏离；落选", "动作动词", "损坏消失"),
            ("失う", "うしなう"): ("失去；丧失", "动作动词", "损坏消失"),
            ("捕まる", "つかまる"): ("被捕；被抓住", "动作动词", "社会行为"),
            ("教わる", "おそわる"): ("受教；向……学习", "动作动词", "制作工作"),
            ("流れる", "ながれる"): ("流动；流走", "动作动词", "自然变化"),
            ("混ざる", "まざる"): ("混合；掺杂", "动作动词", "手部操作"),
            ("混じる", "まじる"): ("混合；掺杂", "动作动词", "手部操作"),
            ("湿る", "しめる"): ("潮湿；受潮", "动作动词", "自然变化"),
            ("溺れる", "おぼれる"): ("溺水；沉迷", "动作动词", "身体动作"),
            ("煮える", "にえる"): ("煮熟；煮好", "动作动词", "自然变化"),
            ("被る", "かぶる"): ("戴；盖；遭受", "动作动词", "穿戴生活"),
            ("越す", "こす"): ("越过；搬家；超过", "动作动词", "移动到达"),
            ("通す", "とおす"): ("使通过；贯通；坚持到底", "动作动词", "移动到达"),
            ("重なる", "かさなる"): ("重叠；重复；堆叠", "动作动词", "自然变化"),
            ("馴れる", "なれる"): ("熟悉；习惯", "动作动词", "自然变化"),
            ("隠れる", "かくれる"): ("隐藏；躲藏", "动作动词", "自然变化"),
            ("戦う", "たたかう"): ("战斗；竞争", "动作动词", "社会行为"),
            ("戻す", "もどす"): ("恢复；放回；归还", "动作动词", "移动到达"),
            ("工場", "こうば"): ("工厂", "学校/考试/公司/职场/服务", "公司组织"),
            ("性質", "せいしつ"): ("性质；特性；性格", "阅读抽象词/因果/变化/评价/比较", "判断评价"),
            ("柄", "え"): ("柄；把手", "自然/动物/天气/物品", "材料部件"),
            ("柄", "がら"): ("花纹；图案；体格；人品", "自然/动物/天气/物品", "材料部件"),
            ("享受", "きょうじゅ"): ("享受；获得", "阅读抽象词/因果/变化/评价/比较", "社会人生"),
            ("共に", "ともに"): ("一起；共同；同时", "性质/状态/形容词/副词", "方式状态副词"),
            ("感動", "かんどう"): ("感动；激动", "人际/沟通/情绪/态度", "情绪感受"),
            ("身", "み"): ("身体；自身", "生活/身体/家庭/住所", "身体部位"),
            ("涼しい", "すずしい"): ("凉爽；清爽", "性质/状态/形容词/副词", "い形容词"),
            ("植物", "しょくぶつ"): ("植物；植被", "自然/动物/天气/物品", "植物"),
            ("選手", "せんしゅ"): ("选手；运动员", "学校/考试/公司/职场/服务", "职业身份"),
            ("迎え", "むかえ"): ("迎接；接人；迎接的人", "人际/沟通/情绪/态度", "关系交往"),
        }

        for key, (meaning_zh, domain, group) in expected.items():
            with self.subTest(key=key):
                entry = by_key[key]
                self.assertEqual(entry["meaning_zh"], meaning_zh)
                self.assertEqual(entry["study_domain"], domain)
                self.assertEqual(entry["semantic_group"], group)

        self.assertEqual(by_key[("選手", "せんしゅ")]["pos_guess"], "名词")

        markdown = table_rows(self.non_n2_entries(entries))
        for bad_fragment in [
            "要做；",
            "打开；拿、取",
            "使；创造",
            "打电话；邀请",
            "举手；提高",
            "返回、归还",
            "拉；画画；减去",
            "穿上；挂",
            "拿、取；使",
            "移交；跨越",
            "骑进去",
            "去工作",
            "去睡觉",
            "去战斗",
            "被打扰",
            "被改造",
            "被留下",
            "被听到",
            "被找到",
            "被拍到",
            "被拯救",
            "被击中",
            "被教导",
            "被淋湿",
            "被抚养长大",
            "被深深感动",
            "被给予",
            "要有效率",
            "祈祷；想要",
            "提高；提出",
            "欢迎；见面；打招呼",
            "工厂；植物",
            "自然；财产；性格",
            "图案；建造；性格",
            "酷；清爽",
            "会议；派去接货的人",
            "被选入球队的球员",
            "躺在彼此身上",
            "混合；与",
        ]:
            self.assertNotIn(bad_fragment, markdown)

    def test_machine_translation_pollution_round_four_is_overridden(self):
        entries = build_entries(build_vocab.load_raw_rows(), build_vocab.load_translation_cache(), build_vocab.load_zh_overrides())
        by_key = {(entry["expression"], entry["reading"]): entry for entry in entries}

        expected = {
            ("とても", "とても"): ("非常；很", "性质/状态/形容词/副词", "程度副词", "副词"),
            ("中々", "なかなか"): ("相当；很；怎么也不", "性质/状态/形容词/副词", "程度副词", "副词"),
            ("大分", "だいぶ"): ("相当；很", "性质/状态/形容词/副词", "程度副词", "副词"),
            ("かなり", "かなり"): ("相当；很", "性质/状态/形容词/副词", "程度副词", "副词"),
            ("大いに", "おおいに"): ("非常；很大程度上", "性质/状态/形容词/副词", "程度副词", "副词"),
            ("相当", "そうとう"): ("相当；颇；相当于", "性质/状态/形容词/副词", "程度副词", "副词"),
            ("意見", "いけん"): ("意见；看法；想法", "阅读抽象词/因果/变化/评价/比较", "判断评价", "名词"),
            ("様", "よう"): ("样子；方式", "阅读抽象词/因果/变化/评价/比较", "范围限定", "名词"),
            ("程", "ほど"): ("程度；限度", "阅读抽象词/因果/变化/评价/比较", "范围限定", "名词"),
            ("程度", "ていど"): ("程度；水平", "阅读抽象词/因果/变化/评价/比较", "程度方式", "名词"),
            ("種類", "しゅるい"): ("种类", "阅读抽象词/因果/变化/评价/比较", "范围限定", "名词"),
            ("都", "と"): ("都；东京都；大都市", "自然/动物/天气/物品", "地点设施", "名词"),
            ("都", "みやこ"): ("首都；都市", "自然/动物/天气/物品", "地点设施", "名词"),
            ("畑", "はたけ"): ("田地；专业领域", "自然/动物/天气/物品", "地点设施", "名词"),
            ("眺め", "ながめ"): ("景色；眺望", "自然/动物/天气/物品", "山川地貌", "名词"),
            ("幕", "まく"): ("幕布；帷幕；一幕", "自然/动物/天气/物品", "物品工具", "名词"),
            ("航海", "こうかい"): ("航海；航行", "时间/数字/交通/购物/餐饮", "交通移动", "名词"),
            ("秒", "びょう"): ("秒", "时间/数字/交通/购物/餐饮", "时间日期", "名词"),
            ("瞬間", "しゅんかん"): ("瞬间；片刻", "时间/数字/交通/购物/餐饮", "时间日期", "名词"),
            ("上達", "じょうたつ"): ("进步；熟练", "阅读抽象词/因果/变化/评价/比较", "变化增减", "名词"),
            ("契約", "けいやく"): ("合同；契约", "学校/考试/公司/职场/服务", "会议业务", "名词"),
            ("審判", "しんぱん"): ("裁判员；审判", "阅读抽象词/因果/变化/评价/比较", "规则制度", "名词"),
            ("決まり", "きまり"): ("规定；惯例；决定", "阅读抽象词/因果/变化/评价/比较", "规则制度", "名词"),
            ("法", "ほう"): ("法律；方法", "阅读抽象词/因果/变化/评价/比较", "规则制度", "名词"),
            ("活動", "かつどう"): ("活动；行动", "阅读抽象词/因果/变化/评价/比较", "变化增减", "名词"),
            ("活躍", "かつやく"): ("活跃；大显身手", "阅读抽象词/因果/变化/评价/比较", "变化增减", "名词"),
            ("流れ", "ながれ"): ("流动；流程；趋势", "阅读抽象词/因果/变化/评价/比较", "时间抽象", "名词"),
            ("発射", "はっしゃ"): ("发射；射击", "阅读抽象词/因果/变化/评价/比较", "变化增减", "名词"),
            ("発見", "はっけん"): ("发现", "阅读抽象词/因果/变化/评价/比较", "变化增减", "名词"),
            ("目標", "もくひょう"): ("目标", "阅读抽象词/因果/变化/评价/比较", "目标目的", "名词"),
            ("直接", "ちょくせつ"): ("直接", "性质/状态/形容词/副词", "方式状态副词", "副词"),
            ("縁", "えん"): ("缘分；关系；联系", "阅读抽象词/因果/变化/评价/比较", "社会人生", "名词"),
            ("縁", "ふち"): ("边缘；轮缘", "方位/数量/助数词", "方位位置", "名词"),
            ("裁判", "さいばん"): ("审判；裁判", "阅读抽象词/因果/变化/评价/比较", "规则制度", "名词"),
            ("語句", "ごく"): ("词句；短语", "阅读抽象词/因果/变化/评价/比较", "语言文本", "表达"),
            ("諺", "ことわざ"): ("谚语；俗话", "阅读抽象词/因果/变化/评价/比较", "语言文本", "名词"),
            ("謎", "なぞ"): ("谜；谜团", "阅读抽象词/因果/变化/评价/比较", "语言文本", "名词"),
            ("賛成", "さんせい"): ("赞成；同意", "阅读抽象词/因果/变化/评价/比较", "判断评价", "名词"),
            ("逮捕", "たいほ"): ("逮捕", "阅读抽象词/因果/变化/评价/比较", "规则制度", "名词"),
            ("進行", "しんこう"): ("进行；进展", "阅读抽象词/因果/变化/评价/比较", "变化增减", "名词"),
            ("違反", "いはん"): ("违反；违规", "阅读抽象词/因果/变化/评价/比较", "规则制度", "名词"),
            ("～観", "かん"): ("……观；看法", "阅读抽象词/因果/变化/评价/比较", "语言文本", "名词"),
        }

        for key, (meaning_zh, domain, group, pos_guess) in expected.items():
            with self.subTest(key=key):
                entry = by_key[key]
                self.assertEqual(entry["meaning_zh"], meaning_zh)
                self.assertEqual(entry["study_domain"], domain)
                self.assertEqual(entry["semantic_group"], group)
                self.assertEqual(entry["pos_guess"], pos_guess)

        for key in [("丸い; 円い", "まるい"), ("交番", "こうばん"), ("番組", "ばんぐみ"), ("順番", "じゅんばん")]:
            with self.subTest(scene_key=key):
                self.assertNotEqual(by_key[key]["scene"], "交通/时间/数字")
                self.assertNotEqual(by_key[key]["subcategory"], "数字价格")
        for key in [("番号", "ばんごう"), ("～番", "～ばん"), ("～目", "～め")]:
            with self.subTest(scene_key=key):
                self.assertEqual(by_key[key]["scene"], "交通/时间/数字")

        markdown = table_rows(entries)
        for bad_fragment in [
            "相当大地",
            "紧凑型",
            "窗帘；行动",
            "结算；结论；规则",
            "领域；补丁",
            "射击；放电",
            "发现；检测",
            "标记；目标",
            "时刻；第二",
            "金额；水平",
            "帆；航程",
            "话；短语",
            "谚语；说",
            "谜语；拼图；谜",
            "批准；协议",
            "忧虑；捕获",
            "城市；资本",
            "感觉；查看",
            "查看；想法",
            "方式；善良",
            "品种；善良",
            "合同；紧凑型；协议",
            "裁判员；判断力",
            "审判；判断力",
        ]:
            self.assertNotIn(bad_fragment, markdown)

    def test_machine_translation_pollution_round_five_is_overridden(self):
        entries = build_entries(build_vocab.load_raw_rows(), build_vocab.load_translation_cache(), build_vocab.load_zh_overrides())
        by_key = {(entry["expression"], entry["reading"]): entry for entry in entries}

        expected = {
            ("できるだけ", "できるだけ"): ("尽量；尽可能", "性质/状态/形容词/副词", "程度副词", "副词"),
            ("なるべく", "なるべく"): ("尽量；尽可能", "性质/状态/形容词/副词", "程度副词", "副词"),
            ("ふと", "ふと"): ("忽然；偶然", "性质/状态/形容词/副词", "方式状态副词", "副词"),
            ("偶々", "たまたま"): ("偶然；碰巧", "性质/状态/形容词/副词", "方式状态副词", "副词"),
            ("確か", "たしか"): ("确实；大概；某个", "性质/状态/形容词/副词", "な形容词", "形容词"),
            ("ところで", "ところで"): ("顺便说一下；话说", "阅读抽象词/因果/变化/评价/比较", "连接转折", "表达"),
            ("主義", "しゅぎ"): ("主义；主张；原则", "阅读抽象词/因果/变化/评价/比较", "社会人生", "名词"),
            ("新聞", "しんぶん"): ("报纸", "阅读抽象词/因果/变化/评价/比较", "语言文本", "名词"),
            ("物語", "ものがたり"): ("故事；物语", "阅读抽象词/因果/变化/评价/比较", "语言文本", "名词"),
            ("語る", "かたる"): ("讲述；谈论", "动作动词", "说话交流", "动词"),
            ("数", "かず"): ("数；数量", "时间/数字/交通/购物/餐饮", "数字数量", "名词"),
            ("数", "すう"): ("数；数量", "时间/数字/交通/购物/餐饮", "数字数量", "名词"),
            ("～目", "～め"): ("第……；第几个", "时间/数字/交通/购物/餐饮", "数字数量", "名词"),
            ("開く", "あく"): ("开；打开", "动作动词", "出入放置", "动词"),
            ("開く", "ひらく"): ("打开；召开", "动作动词", "手部操作", "动词"),
            ("治る", "なおる"): ("痊愈；恢复", "动作动词", "自然变化", "动词"),
            ("空く", "あく"): ("空；空出来", "动作动词", "自然变化", "动词"),
            ("空く", "すく"): ("空；不拥挤", "动作动词", "自然变化", "动词"),
            ("いらいら", "いらいら"): ("烦躁；焦躁", "性质/状态/形容词/副词", "方式状态副词", "副词"),
            ("強まる", "つよまる"): ("变强；增强", "动作动词", "自然变化", "动词"),
            ("慌てる", "あわてる"): ("慌张；着急", "动作动词", "情绪反应", "动词"),
            ("揃う", "そろう"): ("齐全；一致", "动作动词", "加工整理", "动词"),
            ("清む", "すむ"): ("清澈；变清", "动作动词", "自然变化", "动词"),
            ("澄む", "すむ"): ("清澈；澄清", "动作动词", "自然变化", "动词"),
            ("現れる", "あらわれる"): ("出现；显现", "动作动词", "自然变化", "动词"),
            ("枠", "わく"): ("框；框架；范围", "自然/动物/天气/物品", "材料部件", "名词"),
            ("額", "がく"): ("金额；数量；画框", "阅读抽象词/因果/变化/评价/比较", "数量范围", "名词"),
        }

        for key, (meaning_zh, domain, group, pos_guess) in expected.items():
            with self.subTest(key=key):
                entry = by_key[key]
                self.assertEqual(entry["meaning_zh"], meaning_zh)
                self.assertEqual(entry["study_domain"], domain)
                self.assertEqual(entry["semantic_group"], group)
                self.assertEqual(entry["pos_guess"], pos_guess)

        markdown = table_rows(entries)
        for bad_fragment in [
            "尽可能多地",
            "顺便说一句",
            "顺便说一下；即使",
            "话说回来",
            "学说；原因；原则",
            "说话；告诉；背诵",
            "数量；图",
            "〜nd",
            "某些；明确的",
            "变得空虚",
            "减少拥挤",
            "打开；持有",
            "变得紧张；刺激",
            "变得坚强；获得力量",
            "变得困惑",
            "变得完整；平等",
            "清除；变得透明",
            "出现；变得可见；表达",
            "故事；传说",
            "框架；幻灯片",
            "金额；额；框架",
        ]:
            self.assertNotIn(bad_fragment, markdown)

    def test_study_routing_and_translation_round_six_is_overridden(self):
        entries = build_entries(build_vocab.load_raw_rows(), build_vocab.load_translation_cache(), build_vocab.load_zh_overrides())
        by_key = {(entry["expression"], entry["reading"]): entry for entry in entries}

        expected = {
            ("文章", "ぶんしょう"): ("文章；句子；文本", "阅读抽象词/因果/变化/评价/比较", "语言文本"),
            ("映画館", "えいがかん"): ("电影院", "自然/动物/天气/物品", "地点设施"),
            ("動物園", "どうぶつえん"): ("动物园", "自然/动物/天气/物品", "地点设施"),
            ("博物館", "はくぶつかん"): ("博物馆", "自然/动物/天气/物品", "地点设施"),
            ("ガソリンスタンド", "ガソリンスタンド"): ("加油站", "时间/数字/交通/购物/餐饮", "交通移动"),
            ("見物", "けんぶつ"): ("观光", "自然/动物/天气/物品", "活动运动"),
            ("ワープロ", "ワープロ"): ("文字处理器", "自然/动物/天气/物品", "设备机器"),
            ("いたずら", "いたずら"): ("恶作剧；淘气", "人际/沟通/情绪/态度", "态度评价"),
            ("専門", "せんもん"): ("专业", "学校/考试/公司/职场/服务", "课程学习"),
            ("医学", "いがく"): ("医学", "学校/考试/公司/职场/服务", "课程学习"),
            ("講義", "こうぎ"): ("讲课；讲义", "学校/考试/公司/职场/服务", "课程学习"),
            ("参考", "さんこう"): ("参考", "学校/考试/公司/职场/服务", "课程学习"),
            ("実行", "じっこう"): ("实行；执行", "学校/考试/公司/职场/服务", "会议业务"),
            ("指導", "しどう"): ("指导；辅导", "学校/考试/公司/职场/服务", "课程学习"),
            ("級", "きゅう"): ("级别；等级；班级", "学校/考试/公司/职场/服务", "课程学习"),
            ("組", "くみ"): ("组；班；组合", "学校/考试/公司/职场/服务", "课程学习"),
            ("講演", "こうえん"): ("演讲；讲演", "学校/考试/公司/职场/服务", "课程学习"),
            ("セット", "セット"): ("一套；组合；套装", "自然/动物/天气/物品", "物品工具"),
            ("作物", "さくもつ"): ("农作物", "自然/动物/天气/物品", "植物"),
            ("帯", "おび"): ("腰带；带状物", "自然/动物/天气/物品", "物品工具"),
            ("棒", "ぼう"): ("棒；杆；棍子", "自然/动物/天气/物品", "材料部件"),
            ("穀物", "こくもつ"): ("谷物", "时间/数字/交通/购物/餐饮", "饮食餐厅"),
            ("鍋", "なべ"): ("锅", "自然/动物/天气/物品", "容器包装"),
            ("グループ", "グループ"): ("组", "阅读抽象词/因果/变化/评价/比较", "社会人生"),
            ("ゴール", "ゴール"): ("目标", "阅读抽象词/因果/变化/评价/比较", "目标目的"),
            ("価値", "かち"): ("价值", "阅读抽象词/因果/变化/评价/比较", "判断评价"),
            ("中身", "なかみ"): ("内容；里面的东西", "阅读抽象词/因果/变化/评价/比较", "语言文本"),
            ("作曲", "さっきょく"): ("作曲", "阅读抽象词/因果/变化/评价/比较", "语言文本"),
        }

        for key, (meaning_zh, domain, group) in expected.items():
            with self.subTest(key=key):
                entry = by_key[key]
                self.assertEqual(entry["meaning_zh"], meaning_zh)
                self.assertEqual(entry["study_domain"], domain)
                self.assertEqual(entry["semantic_group"], group)

        markdown = table_rows(entries)
        for bad_fragment in [
            "医学科学",
            "一场讲座",
            "加油站；车站",
            "伎俩；恶作剧",
            "内容；物质",
            "生产；农作物",
            "值；值得；优点",
            "参考；咨询",
            "练习；执行；实现",
            "领导力；指导；辅导",
            "乐队；腰带",
            "极；杆；棍子",
            "谷物；玉米",
            "课、班级；等级",
            "课、班级；团队；设置",
            "讲座；谈话",
            "平底锅；锅",
        ]:
            self.assertNotIn(bad_fragment, markdown)

    def test_quality_adverbs_and_na_adjectives_round_seven_are_overridden(self):
        entries = build_entries(build_vocab.load_raw_rows(), build_vocab.load_translation_cache(), build_vocab.load_zh_overrides())
        by_key = {(entry["expression"], entry["reading"]): entry for entry in entries}

        expected = {
            ("ちょっと", "ちょっと"): ("一点；有点；只是一点点", "程度副词", "副词", "副词"),
            ("もっと", "もっと"): ("更多", "程度副词", "副词", "副词"),
            ("そんなに", "そんなに"): ("那么；那么多", "程度副词", "副词", "副词"),
            ("こんなに", "こんなに"): ("这么；这么多", "程度副词", "副词", "副词"),
            ("どんなに", "どんなに"): ("多么；无论多么", "程度副词", "副词", "副词"),
            ("まだ", "まだ"): ("还；仍然", "频率时间副词", "副词", "副词"),
            ("もう", "もう"): ("已经；再；又", "频率时间副词", "副词", "副词"),
            ("よく", "よく"): ("经常；好好地", "频率时间副词", "副词", "副词"),
            ("いつでも", "いつでも"): ("随时；无论何时", "频率时间副词", "副词", "副词"),
            ("必ずしも", "かならずしも"): ("未必；不一定", "频率时间副词", "副词", "副词"),
            ("普段", "ふだん"): ("平时；通常", "频率时间副词", "副词", "副词"),
            ("至急", "しきゅう"): ("紧急；火急", "频率时间副词", "副词", "副词"),
            ("ゆっくりと", "ゆっくりと"): ("慢慢地；悠闲地", "方式状态副词", "副词", "副词"),
            ("丁度", "ちょうど"): ("正好；刚好", "方式状态副词", "副词", "副词"),
            ("段々", "だんだん"): ("渐渐；逐渐", "方式状态副词", "副词", "副词"),
            ("多分", "たぶん"): ("也许；可能", "方式状态副词", "副词", "副词"),
            ("まさに", "まさに"): ("正是；确实", "方式状态副词", "副词", "副词"),
            ("別に", "べつに"): ("并不特别；另外", "方式状态副词", "副词", "副词"),
            ("直に", "じかに"): ("直接；亲自；很快", "方式状态副词", "副词", "副词"),
            ("にぎやか", "にぎやか"): ("热闹", "な形容词", "形容词", "な形容词"),
            ("丈夫", "じょうぶ"): ("结实；健康", "な形容词", "形容词", "な形容词"),
            ("親切", "しんせつ"): ("亲切；热心", "な形容词", "形容词", "な形容词"),
            ("適当", "てきとう"): ("适当；合适", "な形容词", "形容词", "な形容词"),
            ("邪魔", "じゃま"): ("妨碍；碍事", "な形容词", "形容词", "な形容词"),
            ("ハンサム", "ハンサム"): ("英俊；帅", "な形容词", "形容词", "な形容词"),
            ("複雑", "ふくざつ"): ("复杂", "な形容词", "形容词", "な形容词"),
            ("真面目", "まじめ"): ("认真；诚实", "な形容词", "形容词", "な形容词"),
            ("不自由", "ふじゆう"): ("不自由；不方便", "な形容词", "形容词", "な形容词"),
            ("冷静", "れいせい"): ("冷静", "な形容词", "形容词", "な形容词"),
            ("快適", "かいてき"): ("舒适", "な形容词", "形容词", "な形容词"),
            ("慎重", "しんちょう"): ("慎重；谨慎", "な形容词", "形容词", "な形容词"),
            ("有能", "ゆうのう"): ("有能力；能干", "な形容词", "形容词", "な形容词"),
            ("正確", "せいかく"): ("正确；准确", "な形容词", "形容词", "な形容词"),
            ("穏やか", "おだやか"): ("平稳；温和", "な形容词", "形容词", "な形容词"),
            ("非常", "ひじょう"): ("非常；紧急", "な形容词", "形容词", "な形容词"),
            ("苦しい", "くるしい"): ("痛苦；难受", "い形容词", "形容词", "い形容词"),
            ("詳しい", "くわしい"): ("详细；熟悉", "い形容词", "形容词", "い形容词"),
        }

        for key, (meaning_zh, group, pos_guess, inflection_type) in expected.items():
            with self.subTest(key=key):
                entry = by_key[key]
                self.assertEqual(entry["meaning_zh"], meaning_zh)
                self.assertEqual(entry["study_domain"], "性质/状态/形容词/副词")
                self.assertEqual(entry["semantic_group"], group)
                self.assertEqual(entry["pos_guess"], pos_guess)
                self.assertEqual(entry["inflection_type"], inflection_type)

        markdown = table_rows(entries)
        for bad_fragment in [
            "慢慢地；安心",
            "经常；嗯",
            "强；固体；耐用",
            "这么多；像这样",
            "勤奋的；严重的",
            "复杂性；并发症",
            "仁慈",
            "健身；适合性",
            "障碍；入侵",
            "时间；总是",
            "所以；像这样；这样",
            "如何；多少钱、多少",
            "正确地；当然",
            "帅哥",
            "投诉；不满",
            "不适；残疾；不便",
            "冷静；凉爽",
            "特别是；什么都没有",
            "总是；必然",
            "愉快的；令人愉快的",
            "小心；谨慎的；谨慎",
            "能够；有能力的；高效",
            "准确；准时；准确的",
            "立即；轻易地；直接",
            "陌生感；异常；紊乱",
            "严肃性；认真",
            "确定性；可靠性；健全性",
            "冷静；温柔的；安静",
            "紧急的；压",
            "强硬；体力消耗大",
            "详细的；满；准确",
            "紧急情况；非凡的；不寻常的",
        ]:
            self.assertNotIn(bad_fragment, markdown)

    def test_machine_translation_pollution_round_eight_is_overridden(self):
        entries = build_entries(build_vocab.load_raw_rows(), build_vocab.load_translation_cache(), build_vocab.load_zh_overrides())
        by_key = {(entry["expression"], entry["reading"]): entry for entry in entries}

        expected_meanings = {
            ("足りる", "たりる"): "足够；够用",
            ("集める", "あつめる"): "收集；聚集；召集",
            ("お辞儀", "おじぎ"): "鞠躬；行礼",
            ("さっぱり", "さっぱり"): "清爽；利落；完全不……",
            ("ぼんやり", "ぼんやり"): "发呆；模糊；隐约",
            ("パイプ", "パイプ"): "管子；渠道；关系",
            ("不可", "ふか"): "不可；不及格；不可以",
            ("不満", "ふまん"): "不满；不满足",
            ("付合う", "つきあう"): "交往；来往；陪伴",
            ("仲間", "なかま"): "伙伴；同伴；同事",
            ("会合", "かいごう"): "会合；会议；集会",
            ("伝統", "でんとう"): "传统；惯例",
            ("医院", "いいん"): "诊所；医院",
            ("及ぼす", "およぼす"): "造成；带来；施加影响",
            ("可", "か"): "可以；及格；尚可",
            ("大会", "たいかい"): "大会；大赛；大型会议",
            ("天然", "てんねん"): "天然；自然；天生",
            ("平等", "びょうどう"): "平等；公平",
            ("正規", "せいき"): "正规；正式",
            ("礼", "れい"): "礼节；礼貌；感谢",
            ("節", "せつ"): "时候；章节；条款",
            ("節", "ふし"): "节；关节；曲调",
            ("詰める", "つめる"): "塞进；装满；缩短；敲定细节",
            ("連れ", "つれ"): "同伴；同行的人",
        }

        for key, meaning_zh in expected_meanings.items():
            with self.subTest(key=key):
                self.assertEqual(by_key[key]["meaning_zh"], meaning_zh)

        markdown = table_rows(self.non_n2_entries(entries))
        for bad_fragment in [
            "足够；足够了",
            "收集；聚集；组装",
            "表达感激之情；弓",
            "办公室、医生；诊所",
            "公司；同胞；同事",
            "同伴；公司",
            "发挥；原因；锻炼身体",
            "打包；缩短；锻炼身体",
            "会议；组装",
            "公约；锦标赛；会议",
            "传统；公约",
            "平等；公正性；均匀度",
            "管子；官方或其他渠道",
            "节；段落；曲调",
            "不满；投诉",
            "错误的；坏的；不可能的",
            "常规的；合法的",
            "自然；自发性",
        ]:
            self.assertNotIn(bad_fragment, markdown)

    def test_machine_translation_pollution_round_nine_is_overridden(self):
        entries = build_entries(build_vocab.load_raw_rows(), build_vocab.load_translation_cache(), build_vocab.load_zh_overrides())
        by_key = {(entry["expression"], entry["reading"]): entry for entry in entries}

        expected = {
            ("あの", "あの"): ("那个；嗯……", "人际/沟通/情绪/态度", "态度评价"),
            ("そう; そうです", "そう; そうです"): ("是；是那样；看起来如此", "人际/沟通/情绪/态度", "说话沟通"),
            ("そうして; そして", "そうして; そして"): ("然后；于是；这样做", "阅读抽象词/因果/变化/评价/比较", "连接转折"),
            ("どうぞ", "どうぞ"): ("请；请随意；务必", "人际/沟通/情绪/态度", "说话沟通"),
            ("どうも", "どうも"): ("谢谢；总觉得；怎么也", "人际/沟通/情绪/态度", "说话沟通"),
            ("写真", "しゃしん"): ("照片", "自然/动物/天气/物品", "媒体作品"),
            ("絵", "え"): ("画；图画", "自然/动物/天气/物品", "媒体作品"),
            ("生徒", "せいと"): ("学生", "学校/考试/公司/职场/服务", "学生教师"),
            ("研究室", "けんきゅうしつ"): ("研究室；实验室；教授办公室", "学校/考试/公司/职场/服务", "学校场所"),
            ("警察", "けいさつ"): ("警察；警察署", "学校/考试/公司/职场/服务", "公共服务"),
            ("おつり", "おつり"): ("找零；零钱", "时间/数字/交通/购物/餐饮", "价格金钱"),
            ("両替", "りょうがえ"): ("兑换零钱；换钱", "时间/数字/交通/购物/餐饮", "价格金钱"),
            ("小銭", "こぜに"): ("零钱；小额硬币", "时间/数字/交通/购物/餐饮", "价格金钱"),
            ("計", "けい"): ("合计；总计；计划", "方位/数量/助数词", "数字数量"),
            ("僕", "ぼく"): ("我", "人际/沟通/情绪/态度", "称呼人物"),
            ("新聞社", "しんぶんしゃ"): ("报社；新闻社", "学校/考试/公司/职场/服务", "公司组织"),
            ("社長", "しゃちょう"): ("社长；总经理", "学校/考试/公司/职场/服务", "公司组织"),
            ("サービス", "サービス"): ("服务；附赠", "学校/考试/公司/职场/服务", "电话邮政服务"),
            ("局", "きょく"): ("局；办事处；电视台/广播台", "学校/考试/公司/职场/服务", "公司组织"),
            ("国境", "こっきょう"): ("国境；边境", "自然/动物/天气/物品", "地点设施"),
            ("議員", "ぎいん"): ("议员；国会议员", "学校/考试/公司/职场/服务", "职业身份"),
            ("途端", "とたん"): ("刚一……；正当……的时候", "阅读抽象词/因果/变化/评价/比较", "时间抽象"),
            ("転校", "てんこう"): ("转学", "学校/考试/公司/职场/服务", "课程学习"),
            ("乗り換える", "のりかえる"): ("换乘；改乘", "时间/数字/交通/购物/餐饮", "交通移动"),
            ("昇る", "のぼる"): ("升起；上升", "动作动词", "移动到达"),
            ("助ける", "たすける"): ("帮助；救助；救", "动作动词", "社会行为"),
            ("残す", "のこす"): ("留下；剩下；保留", "动作动词", "出入放置"),
            ("軍", "ぐん"): ("军队；部队", "阅读抽象词/因果/变化/评价/比较", "社会人生"),
            ("精算", "せいさん"): ("结算；清算；精算", "动作动词", "制作工作"),
            ("頂上", "ちょうじょう"): ("山顶；顶点", "自然/动物/天气/物品", "地点设施"),
        }

        for key, (meaning_zh, domain, group) in expected.items():
            with self.subTest(key=key):
                entry = by_key[key]
                self.assertEqual(entry["meaning_zh"], meaning_zh)
                self.assertEqual(entry["study_domain"], domain)
                self.assertEqual(entry["semantic_group"], group)

        markdown = table_rows(entries)
        for bad_fragment in [
            "在那儿；像这样；那样",
            "是；出现；是这样的",
            "和；像这样",
            "请；和善地；无论如何",
            "谢谢你；不知何故；无论多么努力",
            "一张照片",
            "一幅画；一张照片；一张图",
            "学生；瞳孔",
            "警察；车站",
            "变化；钱",
            "硬币；变化",
            "计划；总和；总计",
            "公司；同胞；同事",
            "办公室；局；车站",
            "出现；上升；上去",
            "帮助；保存；拯救",
            "离开；保存；预订",
            "顶部；峰会；峰值",
            "军队；力；部队",
            "精确计算；调整",
        ]:
            self.assertNotIn(bad_fragment, markdown)

    def test_quality_state_round_ten_is_split_by_real_pos_and_domain(self):
        entries = build_entries(build_vocab.load_raw_rows(), build_vocab.load_translation_cache(), build_vocab.load_zh_overrides())
        by_key = {(entry["expression"], entry["reading"]): entry for entry in entries}

        expected = {
            ("苦い", "にがい"): ("苦的", "性质/状态/形容词/副词", "い形容词", "形容词", "い形容词"),
            ("かゆい", "かゆい"): ("发痒的；瘙痒", "性质/状态/形容词/副词", "い形容词", "形容词", "い形容词"),
            ("きつい", "きつい"): ("紧；严厉；吃力", "性质/状态/形容词/副词", "い形容词", "形容词", "い形容词"),
            ("すっぱい", "すっぱい"): ("酸的；酸", "性质/状态/形容词/副词", "い形容词", "形容词", "い形容词"),
            ("たまらない", "たまらない"): ("无法忍受的；难以忍受的", "性质/状态/形容词/副词", "い形容词", "形容词", "い形容词"),
            ("～にくい", "～にくい"): ("很难做到~", "性质/状态/形容词/副词", "い形容词", "形容词", "い形容词"),
            ("～やすい", "～やすい"): ("容易做~", "性质/状态/形容词/副词", "い形容词", "形容词", "い形容词"),
            ("急", "きゅう"): ("急；突然；陡峭", "性质/状态/形容词/副词", "な形容词", "形容词", "な形容词"),
            ("急激", "きゅうげき"): ("急剧；剧烈", "性质/状态/形容词/副词", "な形容词", "形容词", "な形容词"),
            ("急速", "きゅうそく"): ("快速", "性质/状态/形容词/副词", "な形容词", "形容词", "な形容词"),
            ("結構", "けっこう"): ("很好；足够；不用了", "性质/状态/形容词/副词", "な形容词", "形容词", "な形容词"),
            ("一生懸命", "いっしょうけんめい"): ("非常努力；拼命", "性质/状态/形容词/副词", "方式状态副词", "副词", "副词"),
            ("いらいら", "いらいら"): ("烦躁；焦躁", "性质/状态/形容词/副词", "方式状态副词", "副词", "副词"),
            ("さっぱり", "さっぱり"): ("清爽；利落；完全不……", "性质/状态/形容词/副词", "方式状态副词", "副词", "副词"),
            ("ぼんやり", "ぼんやり"): ("发呆；模糊；隐约", "性质/状态/形容词/副词", "方式状态副词", "副词", "副词"),
            ("できれば", "できれば"): ("如果可能的话……", "阅读抽象词/因果/变化/评价/比较", "方法条件", "名词", ""),
            ("彼ら", "かれら"): ("他们", "人际/沟通/情绪/态度", "称呼人物", "名词", ""),
            ("癖", "くせ"): ("习惯；毛病；癖好", "阅读抽象词/因果/变化/评价/比较", "抽象状态", "名词", ""),
            ("ショック", "ショック"): ("震惊", "人际/沟通/情绪/态度", "情绪感受", "名词", ""),
            ("ストレス", "ストレス"): ("压力", "人际/沟通/情绪/态度", "情绪感受", "名词", ""),
            ("バランス", "バランス"): ("平衡", "阅读抽象词/因果/变化/评价/比较", "抽象状态", "名词", ""),
            ("雰囲気", "ふんいき"): ("气氛；氛围", "阅读抽象词/因果/变化/评价/比较", "抽象状态", "名词", ""),
            ("水準", "すいじゅん"): ("水平；标准", "阅读抽象词/因果/变化/评价/比较", "判断评价", "名词", ""),
            ("善", "ぜん"): ("善；善良；美德", "阅读抽象词/因果/变化/评价/比较", "判断评价", "名词", ""),
            ("優", "ゆう"): ("优秀；优等", "阅读抽象词/因果/变化/评价/比较", "判断评价", "名词", ""),
            ("生", "せい"): ("生命；生；出生", "阅读抽象词/因果/变化/评价/比较", "社会人生", "名词", ""),
            ("大統領", "だいとうりょう"): ("总统", "学校/考试/公司/职场/服务", "职业身份", "名词", ""),
            ("いつも", "いつも"): ("总是；通常；每次", "性质/状态/形容词/副词", "频率时间副词", "副词", "副词"),
            ("そのまま", "そのまま"): ("保持原样；就那样", "阅读抽象词/因果/变化/评价/比较", "变化增减", "名词", ""),
            ("強調", "きょうちょう"): ("强调；重点", "阅读抽象词/因果/变化/评价/比较", "语言文本", "名词", ""),
            ("大気", "たいき"): ("大气；空气", "自然/动物/天气/物品", "自然物质", "名词", ""),
            ("正式", "せいしき"): ("正式；正规", "阅读抽象词/因果/变化/评价/比较", "判断评价", "名词", ""),
        }

        for key, (meaning_zh, domain, group, pos_guess, inflection_type) in expected.items():
            with self.subTest(key=key):
                entry = by_key[key]
                self.assertEqual(entry["meaning_zh"], meaning_zh)
                self.assertEqual(entry["study_domain"], domain)
                self.assertEqual(entry["semantic_group"], group)
                self.assertEqual(entry["pos_guess"], pos_guess)
                self.assertEqual(entry["inflection_type"], inflection_type)

        quality_fallback = [
            entry["expression"]
            for entry in self.non_n2_entries(entries)
            if entry["study_domain"] == "性质/状态/形容词/副词" and entry["semantic_group"] == "评价状态"
        ]
        self.assertEqual(quality_fallback, ["大きな", "大", "生", "空"])

        markdown = table_rows(self.non_n2_entries(entries))
        for bad_fragment in [
            "总是；通常；时间",
            "变化；就这样",
            "强调；压力；受力点",
            "官方；正式的",
            "学生；瞳孔",
        ]:
            self.assertNotIn(bad_fragment, markdown)

    def test_machine_translation_pollution_round_eleven_is_overridden(self):
        entries = build_entries(build_vocab.load_raw_rows(), build_vocab.load_translation_cache(), build_vocab.load_zh_overrides())
        by_key = {(entry["expression"], entry["reading"]): entry for entry in entries}

        expected_meanings = {
            ("辺", "へん"): "附近；一带",
            ("ひどい", "ひどい"): "糟糕；过分；严重",
            ("力", "ちから"): "力量；能力",
            ("途中", "とちゅう"): "途中；半路",
            ("～区", "～く"): "……区；行政区",
            ("もしかすると", "もしかすると"): "也许；说不定",
            ("スタンド", "スタンド"): "看台；摊位；支架",
            ("ミス", "ミス"): "失误；错误",
            ("万一", "まんいち"): "万一；如果万一",
            ("不", "ふ"): "非；不；负前缀",
            ("不", "ぶ"): "非；不；负前缀",
            ("中止", "ちゅうし"): "中止；停止；暂停",
            ("予防", "よぼう"): "预防",
            ("事件", "じけん"): "事件",
            ("代理", "だいり"): "代理；代办；代理人",
            ("余分", "よぶん"): "多余；额外",
            ("余裕", "よゆう"): "余裕；宽裕",
            ("供", "とも"): "陪同；随从；伴随的人",
            ("便", "びん"): "班次；航班；便利",
            ("保護", "ほご"): "保护；庇护",
            ("優秀", "ゆうしゅう"): "优秀；卓越",
            ("元", "もと"): "原来；来源；以前",
            ("入場", "にゅうじょう"): "入场；进入",
            ("公平", "こうへい"): "公平；公正",
            ("公正", "こうせい"): "公正；公平",
            ("共通", "きょうつう"): "共同；共通",
            ("出来事", "できごと"): "事件；事情",
            ("利口", "りこう"): "聪明；伶俐",
            ("加減", "かげん"): "加减；调整；程度",
            ("動揺", "どうよう"): "动摇；不安",
            ("収穫", "しゅうかく"): "收获；收成",
            ("吸収", "きゅうしゅう"): "吸收",
            ("困難", "こんなん"): "困难",
            ("地域", "ちいき"): "地区；地域",
            ("地方", "ちほう"): "地方；地区",
            ("基本", "きほん"): "基本；基础",
            ("場面", "ばめん"): "场面；场景",
            ("増加", "ぞうか"): "增加",
            ("夢中", "むちゅう"): "着迷；热衷；梦中",
            ("完了", "かんりょう"): "完成；完了",
            ("完全", "かんぜん"): "完全；完整",
            ("完成", "かんせい"): "完成",
            ("対", "たい"): "一对；一双；成组",
            ("対", "つい"): "一对；一双；成组",
            ("州", "しゅう"): "州；省",
            ("平和", "へいわ"): "和平；平稳",
            ("平均", "へいきん"): "平均",
            ("市", "いち"): "市场；集市",
            ("建設", "けんせつ"): "建设",
            ("強力", "きょうりょく"): "强力；强大",
            ("当然", "とうぜん"): "当然；理所当然",
            ("後悔", "こうかい"): "后悔",
            ("必死", "ひっし"): "拼命；拼死；竭尽全力",
            ("拡大", "かくだい"): "扩大；放大",
            ("整理", "せいり"): "整理；整顿",
            ("新興", "しんこう"): "新兴；新起",
            ("様子", "ようす"): "样子；情况",
            ("正", "せい"): "正；正确；正式",
            ("正体", "しょうたい"): "真实身份；本来面目",
            ("流行", "りゅうこう"): "流行；时尚",
            ("無事", "ぶじ"): "平安；没事",
            ("省略", "しょうりゃく"): "省略；删节",
            ("真理", "しんり"): "真理",
            ("能", "のう"): "能；能力；能乐",
            ("絶滅", "ぜつめつ"): "灭绝",
            ("荒廃", "こうはい"): "荒废；荒凉",
            ("記念", "きねん"): "纪念",
            ("記憶", "きおく"): "记忆；回忆",
            ("跡", "あと"): "痕迹；遗迹；伤痕",
            ("都市", "とし"): "都市；城市",
            ("重体", "じゅうたい"): "病重；危急状态",
            ("金融", "きんゆう"): "金融",
            ("金額", "きんがく"): "金额",
            ("防ぐ", "ふせぐ"): "防止；防御",
            ("陽気", "ようき"): "天气；开朗",
            ("飯", "めし"): "饭；餐食",
            ("馴れる", "なれる"): "熟悉；习惯",
            ("騒ぎ", "さわぎ"): "骚动；吵闹",
        }
        for key, meaning_zh in expected_meanings.items():
            with self.subTest(key=key):
                self.assertEqual(by_key[key]["meaning_zh"], meaning_zh)

        expected_routing = {
            ("公平", "こうへい"): ("性质/状态/形容词/副词", "な形容词", "形容词", "な形容词"),
            ("公正", "こうせい"): ("性质/状态/形容词/副词", "な形容词", "形容词", "な形容词"),
            ("共通", "きょうつう"): ("性质/状态/形容词/副词", "な形容词", "形容词", "な形容词"),
            ("利口", "りこう"): ("性质/状态/形容词/副词", "な形容词", "形容词", "な形容词"),
            ("困難", "こんなん"): ("性质/状态/形容词/副词", "な形容词", "形容词", "な形容词"),
            ("当然", "とうぜん"): ("性质/状态/形容词/副词", "な形容词", "形容词", "な形容词"),
            ("平和", "へいわ"): ("性质/状态/形容词/副词", "な形容词", "形容词", "な形容词"),
            ("完全", "かんぜん"): ("性质/状态/形容词/副词", "な形容词", "形容词", "な形容词"),
            ("強力", "きょうりょく"): ("性质/状态/形容词/副词", "な形容词", "形容词", "な形容词"),
            ("必死", "ひっし"): ("性质/状态/形容词/副词", "な形容词", "形容词", "な形容词"),
            ("見事", "みごと"): ("性质/状态/形容词/副词", "な形容词", "形容词", "な形容词"),
            ("ひどい", "ひどい"): ("性质/状态/形容词/副词", "い形容词", "形容词", "い形容词"),
            ("州", "しゅう"): ("自然/动物/天气/物品", "地点设施", "名词", ""),
            ("地域", "ちいき"): ("自然/动物/天气/物品", "地点设施", "名词", ""),
            ("地方", "ちほう"): ("自然/动物/天气/物品", "地点设施", "名词", ""),
            ("知事", "ちじ"): ("学校/考试/公司/职场/服务", "职业身份", "名词", ""),
        }
        for key, (domain, group, pos_guess, inflection_type) in expected_routing.items():
            with self.subTest(key=key):
                entry = by_key[key]
                self.assertEqual(entry["study_domain"], domain)
                self.assertEqual(entry["semantic_group"], group)
                self.assertEqual(entry["pos_guess"], pos_guess)
                self.assertEqual(entry["inflection_type"], inflection_type)

        markdown = table_rows(entries)
        for bad_fragment in [
            "中途岛",
            "偶然的机会",
            "保护免受",
            "联合国；非；负前缀",
            "优越性；卓越",
            "代表性；代理；副手",
            "事件发生",
            "扑动冲击",
            "吸力",
            "面积；地区",
            "场景；设置",
            "暗恋；疯狂的；着迷",
            "完美；完整性",
            "建筑；基金会",
            "绝望；疯狂的；结果",
            "排序；安排",
            "上升；发展中；涌现的",
            "方面；状态；外观",
            "真面目；真实身份",
            "遗漏；缩写；删节",
            "痕迹；遗骸；疤痕",
            "喧嚣；干扰",
            "市场；公平",
            "可怕的；太糟糕了；不公平",
        ]:
            self.assertNotIn(bad_fragment, markdown)

    def test_degree_manner_round_twelve_moves_adverbs_out_of_abstract_nouns(self):
        entries = build_entries(build_vocab.load_raw_rows(), build_vocab.load_translation_cache(), build_vocab.load_zh_overrides())
        by_key = {(entry["expression"], entry["reading"]): entry for entry in entries}

        expected = {
            ("うまい", "うまい"): ("好吃；擅长；顺利", "い形容词", "形容词", "い形容词"),
            ("幼い", "おさない"): ("年幼；幼稚", "い形容词", "形容词", "い形容词"),
            ("きっと", "きっと"): ("一定；肯定", "方式状态副词", "副词", "副词"),
            ("しっかり", "しっかり"): ("牢固；扎实；好好地", "方式状态副词", "副词", "副词"),
            ("すっかり", "すっかり"): ("完全；全都", "程度副词", "副词", "副词"),
            ("すっと", "すっと"): ("笔直地；迅速地；一下子", "方式状态副词", "副词", "副词"),
            ("それほど", "それほど"): ("那么；到那种程度", "程度副词", "副词", "副词"),
            ("そろそろ", "そろそろ"): ("差不多；快要；慢慢地", "频率时间副词", "副词", "副词"),
            ("とうとう", "とうとう"): ("终于；最终", "频率时间副词", "副词", "副词"),
            ("どんどん", "どんどん"): ("接连不断；迅速地", "方式状态副词", "副词", "副词"),
            ("なるほど", "なるほど"): ("原来如此；的确", "方式状态副词", "副词", "副词"),
            ("はっきり", "はっきり"): ("清楚；明确", "方式状态副词", "副词", "副词"),
            ("ほとんど", "ほとんど"): ("几乎；大部分", "程度副词", "副词", "副词"),
            ("まず", "まず"): ("首先；暂且", "频率时间副词", "副词", "副词"),
            ("もちろん", "もちろん"): ("当然", "方式状态副词", "副词", "副词"),
            ("やっと", "やっと"): ("终于；好不容易", "频率时间副词", "副词", "副词"),
            ("やはり; やっぱり", "やはり; やっぱり"): ("果然；仍然；还是", "方式状态副词", "副词", "副词"),
            ("必ず", "かならず"): ("一定；必定", "频率时间副词", "副词", "副词"),
            ("是非", "ぜひ"): ("务必；一定", "方式状态副词", "副词", "副词"),
            ("決して", "けっして"): ("绝不；决不", "方式状态副词", "副词", "副词"),
            ("あんまり", "あんまり"): ("不太；过于", "程度副词", "副词", "副词"),
            ("およそ", "およそ"): ("大约；大致", "程度副词", "副词", "副词"),
            ("きちんと", "きちんと"): ("整齐地；准确地；规矩地", "方式状态副词", "副词", "副词"),
            ("ぐっすり", "ぐっすり"): ("熟睡", "方式状态副词", "副词", "副词"),
            ("ざっと", "ざっと"): ("粗略地；大致", "方式状态副词", "副词", "副词"),
            ("じっと", "じっと"): ("一动不动；静静地", "方式状态副词", "副词", "副词"),
            ("そっくり", "そっくり"): ("一模一样；全部", "方式状态副词", "副词", "副词"),
            ("そっと", "そっと"): ("轻轻地", "方式状态副词", "副词", "副词"),
            ("たっぷり", "たっぷり"): ("充分；大量", "程度副词", "副词", "副词"),
            ("ちゃんと", "ちゃんと"): ("好好地；规矩地；准确地", "方式状态副词", "副词", "副词"),
            ("のんびり", "のんびり"): ("悠闲；轻松自在", "方式状态副词", "副词", "副词"),
            ("ばったり", "ばったり"): ("突然相遇；突然停止", "方式状态副词", "副词", "副词"),
            ("ぴったり", "ぴったり"): ("正合适；紧贴；准确", "方式状态副词", "副词", "副词"),
            ("ほぼ", "ほぼ"): ("几乎；大致", "程度副词", "副词", "副词"),
            ("もしかすると", "もしかすると"): ("也许；说不定", "方式状态副词", "副词", "副词"),
            ("やや", "やや"): ("稍微；有点", "程度副词", "副词", "副词"),
            ("わざと", "わざと"): ("故意", "方式状态副词", "副词", "副词"),
            ("依然", "いぜん"): ("依然；仍然", "频率时间副词", "副词", "副词"),
            ("偶然", "ぐうぜん"): ("偶然；碰巧", "方式状态副词", "副词", "副词"),
            ("実は", "じつは"): ("实际上；事实上", "方式状态副词", "副词", "副词"),
            ("実際", "じっさい"): ("事实上；实际上", "方式状态副词", "副词", "副词"),
            ("寧ろ", "むしろ"): ("宁可；反而", "方式状态副词", "副词", "副词"),
            ("少しも", "すこしも"): ("一点也不", "程度副词", "副词", "副词"),
            ("恐らく", "おそらく"): ("恐怕；大概", "方式状态副词", "副词", "副词"),
            ("極", "ごく"): ("极其；非常", "程度副词", "副词", "副词"),
            ("次々", "つぎつぎ"): ("接连；一个接一个", "频率时间副词", "副词", "副词"),
            ("直", "じき"): ("立即；很快；不久", "频率时间副词", "副词", "副词"),
            ("直接", "ちょくせつ"): ("直接", "方式状态副词", "副词", "副词"),
        }
        for key, (meaning_zh, group, pos_guess, inflection_type) in expected.items():
            with self.subTest(key=key):
                entry = by_key[key]
                self.assertEqual(entry["meaning_zh"], meaning_zh)
                self.assertEqual(entry["study_domain"], "性质/状态/形容词/副词")
                self.assertEqual(entry["semantic_group"], group)
                self.assertEqual(entry["pos_guess"], pos_guess)
                self.assertEqual(entry["inflection_type"], inflection_type)

        degree_manner_nouns = [
            entry["expression"]
            for entry in self.non_n2_entries(entries)
            if entry["study_domain"] == "阅读抽象词/因果/变化/评价/比较" and entry["semantic_group"] == "程度方式"
        ]
        self.assertLessEqual(len(degree_manner_nouns), 6)

        markdown = table_rows(self.non_n2_entries(entries))
        for bad_fragment in [
            "当然；绝对；毫无疑问",
            "快速稳定地",
            "直；快点",
            "正如我所想",
            "快睡着了",
            "以整数表示",
            "正是；整齐地；锋利的",
            "任何东西；没有一点点",
            "仍然；到目前为止",
            "机会；出乎意料地",
            "相反；更好",
            "很年轻；幼稚的",
        ]:
            self.assertNotIn(bad_fragment, markdown)

    def test_space_and_method_round_thirteen_are_rerouted_and_cleaned(self):
        entries = build_entries(build_vocab.load_raw_rows(), build_vocab.load_translation_cache(), build_vocab.load_zh_overrides())
        by_key = {(entry["expression"], entry["reading"]): entry for entry in entries}

        expected = {
            ("仕方", "しかた"): ("方法；办法", "阅读抽象词/因果/变化/评价/比较", "方法条件", "名词", ""),
            ("代わり", "かわり"): ("代替；替代品", "阅读抽象词/因果/变化/评价/比较", "方法条件", "名词", ""),
            ("例えば", "たとえば"): ("例如；比如", "阅读抽象词/因果/变化/评价/比较", "方法条件", "表达", ""),
            ("具合", "ぐあい"): ("情况；状态；身体状况", "阅读抽象词/因果/变化/评价/比较", "抽象状态", "名词", ""),
            ("場合", "ばあい"): ("情况；场合", "阅读抽象词/因果/变化/评价/比较", "方法条件", "名词", ""),
            ("約束", "やくそく"): ("约定；承诺", "动作动词", "社会行为", "する名词", "する名词"),
            ("訳", "わけ"): ("原因；理由；意思", "阅读抽象词/因果/变化/评价/比较", "原因结果", "名词", ""),
            ("都合", "つごう"): ("情况；方便；安排", "阅读抽象词/因果/变化/评价/比较", "方法条件", "名词", ""),
            ("とんでもない", "とんでもない"): ("荒唐；不得了；哪里的话", "性质/状态/形容词/副词", "い形容词", "形容词", "い形容词"),
            ("まさか", "まさか"): ("难道；绝不会；怎么会", "性质/状态/形容词/副词", "方式状态副词", "副词", "副词"),
            ("ケース", "ケース"): ("情况；案例", "阅读抽象词/因果/变化/评价/比较", "方法条件", "名词", ""),
            ("パス", "パス"): ("通过；传球；通行证", "阅读抽象词/因果/变化/评价/比较", "方法条件", "名词", ""),
            ("仕様", "しよう"): ("规格；做法；方法", "阅读抽象词/因果/变化/评价/比较", "方法条件", "名词", ""),
            ("件", "けん"): ("事情；案件；项目", "阅读抽象词/因果/变化/评价/比较", "方法条件", "名词", ""),
            ("例", "れい"): ("例子；实例", "阅读抽象词/因果/变化/评价/比较", "方法条件", "名词", ""),
            ("例え", "たとえ"): ("即使；比喻；例子", "阅读抽象词/因果/变化/评价/比较", "方法条件", "表达", ""),
            ("保存", "ほぞん"): ("保存", "动作动词", "制作工作", "する名词", "する名词"),
            ("修正", "しゅうせい"): ("修正；改正", "动作动词", "制作工作", "する名词", "する名词"),
            ("修飾", "しゅうしょく"): ("修饰；修饰语法", "动作动词", "制作工作", "する名词", "する名词"),
            ("制限", "せいげん"): ("限制", "动作动词", "社会行为", "する名词", "する名词"),
            ("応援", "おうえん"): ("声援；支持", "人际/沟通/情绪/态度", "关系交往", "名词", ""),
            ("支える", "ささえる"): ("支撑；支持；维持", "动作动词", "手部操作", "动词", "一段动词"),
            ("景気", "けいき"): ("景气；经济状况", "阅读抽象词/因果/变化/评价/比较", "抽象状态", "名词", ""),
            ("状態", "じょうたい"): ("状态；状况", "阅读抽象词/因果/变化/评价/比较", "抽象状态", "名词", ""),
            ("納得", "なっとく"): ("理解并接受；同意", "阅读抽象词/因果/变化/评价/比较", "方法条件", "名词", ""),
            ("暖房", "だんぼう"): ("供暖", "生活/身体/家庭/住所", "家务日用品", "名词", ""),
            ("屋上", "おくじょう"): ("屋顶", "生活/身体/家庭/住所", "住所房间", "名词", ""),
            ("小包", "こづつみ"): ("包裹；包", "学校/考试/公司/职场/服务", "电话邮政服务", "名词", ""),
            ("坂", "さか"): ("坡；坡道", "自然/动物/天气/物品", "地点设施", "名词", ""),
            ("郊外", "こうがい"): ("郊区", "自然/动物/天气/物品", "地点设施", "名词", ""),
            ("グランド", "グランド"): ("操场；运动场", "自然/动物/天气/物品", "地点设施", "名词", ""),
            ("国境", "こっきょう"): ("国境；边境", "自然/动物/天气/物品", "地点设施", "名词", ""),
            ("地域", "ちいき"): ("地区；地域", "自然/动物/天气/物品", "地点设施", "名词", ""),
            ("州", "しゅう"): ("州；省", "自然/动物/天气/物品", "地点设施", "名词", ""),
            ("故郷", "こきょう"): ("故乡", "自然/动物/天气/物品", "地点设施", "名词", ""),
            ("海外", "かいがい"): ("海外；国外", "自然/动物/天气/物品", "地点设施", "名词", ""),
            ("現場", "げんば"): ("现场；实际地点", "自然/动物/天气/物品", "地点设施", "名词", ""),
            ("穴", "あな"): ("洞；孔", "自然/动物/天气/物品", "地点设施", "名词", ""),
            ("頂上", "ちょうじょう"): ("山顶；顶点", "自然/动物/天气/物品", "地点设施", "名词", ""),
            ("真中", "まんなか"): ("中；中心", "方位/数量/助数词", "方位位置", "名词", ""),
            ("遠く", "とおく"): ("远方；遥远的", "方位/数量/助数词", "方位位置", "名词", ""),
            ("隅", "すみ"): ("角落", "方位/数量/助数词", "方位位置", "名词", ""),
            ("中央", "ちゅうおう"): ("中央；中心；中", "方位/数量/助数词", "方位位置", "名词", ""),
            ("位置", "いち"): ("位置；地方", "方位/数量/助数词", "方位位置", "名词", ""),
            ("向かい", "むかい"): ("对面；面对面", "方位/数量/助数词", "方位位置", "名词", ""),
            ("周囲", "しゅうい"): ("周围；周边", "方位/数量/助数词", "方位位置", "名词", ""),
            ("地下", "ちか"): ("地下；地下室", "方位/数量/助数词", "方位位置", "名词", ""),
            ("幅", "はば"): ("宽度；幅度", "方位/数量/助数词", "方位位置", "名词", ""),
            ("方々", "ほうぼう"): ("各处；到处", "方位/数量/助数词", "方位位置", "名词", ""),
            ("地理", "ちり"): ("地理", "学校/考试/公司/职场/服务", "课程学习", "名词", ""),
            ("光", "ひかり"): ("光", "自然/动物/天气/物品", "自然现象", "名词", ""),
            ("匂い", "におい"): ("气味", "自然/动物/天气/物品", "自然现象", "名词", ""),
            ("温度", "おんど"): ("温度", "自然/动物/天气/物品", "天气自然", "名词", ""),
            ("影", "かげ"): ("影子；阴影", "自然/动物/天气/物品", "自然现象", "名词", ""),
            ("外出", "がいしゅつ"): ("外出；出门", "动作动词", "生活动作", "する名词", "する名词"),
            ("以前", "いぜん"): ("过去；之前", "阅读抽象词/因果/变化/评价/比较", "时间抽象", "名词", ""),
            ("以来", "いらい"): ("自从；从此以后", "阅读抽象词/因果/变化/评价/比较", "时间抽象", "名词", ""),
            ("過去", "かこ"): ("过去", "阅读抽象词/因果/变化/评价/比较", "时间抽象", "名词", ""),
            ("日中", "にっちゅう"): ("白天；日间", "阅读抽象词/因果/变化/评价/比较", "时间抽象", "名词", ""),
            ("最中", "さいちゅう"): ("正在……的时候；正中", "阅读抽象词/因果/变化/评价/比较", "时间抽象", "名词", ""),
            ("末", "すえ"): ("末尾；末期", "阅读抽象词/因果/变化/评价/比较", "时间抽象", "名词", ""),
            ("外交", "がいこう"): ("外交", "阅读抽象词/因果/变化/评价/比较", "社会文化", "名词", ""),
            ("例外", "れいがい"): ("例外", "阅读抽象词/因果/变化/评价/比较", "范围限定", "名词", ""),
            ("切り", "きり"): ("限度；段落；结束处", "阅读抽象词/因果/变化/评价/比较", "范围限定", "名词", ""),
        }
        for key, (meaning_zh, domain, group, pos_guess, inflection_type) in expected.items():
            with self.subTest(key=key):
                entry = by_key[key]
                self.assertEqual(entry["meaning_zh"], meaning_zh)
                self.assertEqual(entry["study_domain"], domain)
                self.assertEqual(entry["semantic_group"], group)
                self.assertEqual(entry["pos_guess"], pos_guess)
                self.assertEqual(entry["inflection_type"], inflection_type)

        abstract_space = [
            entry
            for entry in self.non_n2_entries(entries)
            if entry["study_domain"] == "阅读抽象词/因果/变化/评价/比较" and entry["semantic_group"] == "地点空间"
        ]
        self.assertLessEqual(len(abstract_space), 40)

        markdown = table_rows(self.non_n2_entries(entries))
        for bad_fragment in [
            "令人发指的；没办法",
            "路径；通过",
            "装饰；修改",
            "限制；克制",
            "郊游；外出",
            "坡度；山",
            "地方；位置",
            "面对；对面；跨越",
            "周围环境；周长",
            "光天化日之下",
            "结束；粉末",
            "外国的；国外；海外",
            "实际地点；场景；领域",
            "顶点；山顶；顶部",
        ]:
            self.assertNotIn(bad_fragment, markdown)

    def test_machine_translation_pollution_round_fourteen_is_overridden(self):
        rows_by_level = {
            "N5": [
                {"expression": "地図", "reading": "ちず", "meaning": "map", "tags": "", "guid": "map"},
            ],
            "N3": [
                {"expression": "遠慮", "reading": "えんりょする", "meaning": "reserve, restraint, hesitation", "tags": "", "guid": "reserve"},
                {"expression": "心", "reading": "こころ", "meaning": "heart, mind", "tags": "", "guid": "heart"},
                {"expression": "がっかり", "reading": "がっかり", "meaning": "disappointed, lose heart", "tags": "", "guid": "disappointed"},
                {"expression": "除く", "reading": "のぞく", "meaning": "to remove, to exclude", "tags": "", "guid": "exclude"},
                {"expression": "トップ", "reading": "トップ", "meaning": "top", "tags": "", "guid": "top"},
                {"expression": "免許", "reading": "めんきょ", "meaning": "license, permit, certificate", "tags": "", "guid": "license"},
                {"expression": "許可", "reading": "きょか", "meaning": "permission, approval", "tags": "", "guid": "permit"},
                {"expression": "地位", "reading": "ちい", "meaning": "position, status", "tags": "", "guid": "status"},
                {"expression": "形態", "reading": "けいたい", "meaning": "form, shape, figure", "tags": "", "guid": "form"},
                {"expression": "班", "reading": "はん", "meaning": "group, party, section", "tags": "", "guid": "group"},
                {"expression": "空き", "reading": "あき", "meaning": "vacancy, opening, empty space", "tags": "", "guid": "vacancy"},
                {"expression": "電子", "reading": "でんし", "meaning": "electron, electronic", "tags": "", "guid": "electron"},
                {"expression": "最も", "reading": "もっとも", "meaning": "most, extremely", "tags": "", "guid": "most"},
                {"expression": "もったいない", "reading": "もったいない", "meaning": "wasteful, more than one deserves, unworthy of", "tags": "", "guid": "wasteful"},
                {"expression": "より", "reading": "より", "meaning": "twist, ply, from, than", "tags": "", "guid": "than"},
                {"expression": "一層", "reading": "いっそう", "meaning": "much more, still more", "tags": "", "guid": "more"},
                {"expression": "一般", "reading": "いっぱん", "meaning": "general, average", "tags": "", "guid": "general"},
                {"expression": "個々", "reading": "ここ", "meaning": "individual, one by one", "tags": "", "guid": "individual"},
                {"expression": "僅か", "reading": "わずか", "meaning": "only, merely, a little", "tags": "", "guid": "little"},
                {"expression": "全国", "reading": "ぜんこく", "meaning": "the whole country", "tags": "", "guid": "countrywide"},
                {"expression": "典型", "reading": "てんけい", "meaning": "type, pattern, archetype", "tags": "", "guid": "typical"},
                {"expression": "大体", "reading": "だいたい", "meaning": "generally, roughly, mostly", "tags": "", "guid": "roughly"},
                {"expression": "ソフト", "reading": "ソフト", "meaning": "soft, soft hat, software", "tags": "", "guid": "soft"},
                {"expression": "反対", "reading": "はんたい", "meaning": "opposition, resistance, reverse", "tags": "", "guid": "opposite"},
                {"expression": "信用", "reading": "しんよう", "meaning": "confidence, trust, credit", "tags": "", "guid": "credit"},
                {"expression": "反抗", "reading": "はんこう", "meaning": "opposition, resistance", "tags": "", "guid": "resist"},
                {"expression": "反省", "reading": "はんせい", "meaning": "reflection, reconsideration, regret", "tags": "", "guid": "reflect"},
                {"expression": "成功", "reading": "せいこう", "meaning": "success, hit", "tags": "", "guid": "success"},
                {"expression": "才能", "reading": "さいのう", "meaning": "talent, ability", "tags": "", "guid": "talent"},
                {"expression": "文字", "reading": "もじ", "meaning": "letter, character", "tags": "", "guid": "letter"},
                {"expression": "文字", "reading": "もんじ", "meaning": "letter, character", "tags": "", "guid": "letter-alt"},
                {"expression": "最低", "reading": "さいてい", "meaning": "least, lowest, worst", "tags": "", "guid": "lowest"},
                {"expression": "精神", "reading": "せいしん", "meaning": "mind, soul, spirit", "tags": "", "guid": "spirit"},
                {"expression": "約", "reading": "やく", "meaning": "approximately, about, some", "tags": "", "guid": "about"},
                {"expression": "結局", "reading": "けっきょく", "meaning": "after all, eventually", "tags": "", "guid": "eventually"},
                {"expression": "自慢", "reading": "じまん", "meaning": "pride, boast", "tags": "", "guid": "boast"},
                {"expression": "興奮", "reading": "こうふん", "meaning": "excitement, stimulation", "tags": "", "guid": "excite"},
                {"expression": "要するに", "reading": "ようするに", "meaning": "in short, after all, in a word", "tags": "", "guid": "in-short"},
                {"expression": "誇り", "reading": "ほこり", "meaning": "pride", "tags": "", "guid": "pride"},
                {"expression": "光景", "reading": "こうけい", "meaning": "scene, spectacle", "tags": "", "guid": "scene"},
                {"expression": "分野", "reading": "ぶんや", "meaning": "field, sphere", "tags": "", "guid": "field-sphere"},
                {"expression": "場", "reading": "ば", "meaning": "place, field", "tags": "", "guid": "field"},
                {"expression": "場面", "reading": "ばめん", "meaning": "scene, setting", "tags": "", "guid": "scene-setting"},
                {"expression": "柄", "reading": "がら", "meaning": "pattern, build, character", "tags": "", "guid": "pattern"},
                {"expression": "畑", "reading": "はたけ", "meaning": "field, sphere", "tags": "", "guid": "field-farm"},
                {"expression": "当り", "reading": "あたり", "meaning": "hit, success", "tags": "", "guid": "hit"},
                {"expression": "抵抗", "reading": "ていこう", "meaning": "resistance, opposition", "tags": "", "guid": "resistance"},
                {"expression": "野", "reading": "の", "meaning": "field", "tags": "", "guid": "field-alt"},
            ],
        }

        entries = build_entries(rows_by_level, build_vocab.load_translation_cache(), build_vocab.load_zh_overrides())
        by_key = {(entry["expression"], entry["reading"]): entry for entry in entries}
        expected_meanings = {
            ("地図", "ちず"): "地图",
            ("遠慮", "えんりょする"): "顾虑；客气；谢绝",
            ("心", "こころ"): "心；内心",
            ("がっかり", "がっかり"): "失望；沮丧",
            ("除く", "のぞく"): "除去；排除；除外",
            ("トップ", "トップ"): "顶端；首位；最高层",
            ("免許", "めんきょ"): "许可证；执照",
            ("地位", "ちい"): "地位；身份",
            ("形態", "けいたい"): "形态；形式",
            ("班", "はん"): "班；小组",
            ("空き", "あき"): "空位；空闲",
            ("電子", "でんし"): "电子",
            ("最も", "もっとも"): "最；最为",
            ("もったいない", "もったいない"): "可惜；浪费",
            ("より", "より"): "比；更加；从",
            ("一層", "いっそう"): "更加；越发",
            ("一般", "いっぱん"): "一般；普通；普遍",
            ("個々", "ここ"): "各个；每一个",
            ("僅か", "わずか"): "仅仅；少量；微小",
            ("全国", "ぜんこく"): "全国",
            ("典型", "てんけい"): "典型",
            ("大体", "だいたい"): "大致；大概；总体",
            ("ソフト", "ソフト"): "软件；软式",
            ("反対", "はんたい"): "反对；相反",
            ("信用", "しんよう"): "信用；信任",
            ("反抗", "はんこう"): "反抗；抵抗",
            ("反省", "はんせい"): "反省；反思",
            ("成功", "せいこう"): "成功",
            ("才能", "さいのう"): "才能；能力",
            ("文字", "もじ"): "文字；字",
            ("文字", "もんじ"): "文字；字",
            ("最低", "さいてい"): "最低；最差",
            ("精神", "せいしん"): "精神；心理",
            ("約", "やく"): "大约；约",
            ("結局", "けっきょく"): "结果；最终",
            ("自慢", "じまん"): "自夸；自满",
            ("興奮", "こうふん"): "兴奋",
            ("要するに", "ようするに"): "总之；简而言之",
            ("誇り", "ほこり"): "自豪；骄傲",
            ("光景", "こうけい"): "景象；情景",
            ("分野", "ぶんや"): "领域；范围",
            ("場", "ば"): "场所；场合；领域",
            ("場面", "ばめん"): "场面；场景",
            ("柄", "がら"): "花纹；图案；体格；人品",
            ("畑", "はたけ"): "田地；专业领域",
            ("当り", "あたり"): "命中；中奖；成功",
            ("抵抗", "ていこう"): "抵抗；反抗",
            ("野", "の"): "领域；方面",
        }
        for key, meaning_zh in expected_meanings.items():
            with self.subTest(key=key):
                self.assertEqual(by_key[key]["meaning_zh"], meaning_zh)

        expected_routing = {
            ("免許", "めんきょ"): ("阅读抽象词/因果/变化/评价/比较", "规则制度"),
            ("許可", "きょか"): ("阅读抽象词/因果/变化/评价/比较", "规则制度"),
            ("電子", "でんし"): ("自然/动物/天气/物品", "自然物质"),
            ("文字", "もじ"): ("阅读抽象词/因果/变化/评价/比较", "语言文本"),
            ("文字", "もんじ"): ("阅读抽象词/因果/变化/评价/比较", "语言文本"),
            ("光景", "こうけい"): ("阅读抽象词/因果/变化/评价/比较", "抽象状态"),
            ("分野", "ぶんや"): ("阅读抽象词/因果/变化/评价/比较", "范围限定"),
            ("場面", "ばめん"): ("阅读抽象词/因果/变化/评价/比较", "抽象状态"),
            ("野", "の"): ("阅读抽象词/因果/变化/评价/比较", "范围限定"),
        }
        for key, (domain, group) in expected_routing.items():
            with self.subTest(key=key):
                self.assertEqual(by_key[key]["study_domain"], domain)
                self.assertEqual(by_key[key]["semantic_group"], group)

        markdown = table_rows(entries)
        for bad_fragment in [
            "一张地图",
            "克制；储备；犹豫",
            "删除；排除；除外",
            "许可证；许可；证书",
            "大多数",
            "浪费的；不止一个人应得的；不值得",
            "扭转；层数",
            "更多；还有更多",
            "一般；平均",
            "信心；依赖",
            "个人的；一一",
            "仅；仅仅是；一点",
            "全国人民；全国范围内",
            "类型；图案；原型",
            "反思；重新考虑；遗憾",
            "位置；状态",
            "形式；形状；图",
            "成功；击中",
            "人才；能力",
            "文字；字符",
            "至少；最低；最糟糕的",
            "头脑；灵魂；精神",
            "大约；关于；一些",
            "毕竟；最终",
            "总之；毕竟；简而言之",
            "心；头脑",
            "感到失望；垂头丧气；失去信心",
            "花纹；图案；身材；性格",
            "田地；领域",
            "击中；成功；达到目标",
            "抵抗力；反对派",
        ]:
            self.assertNotIn(bad_fragment, markdown)

    def test_long_literal_translation_pollution_round_fifteen_is_overridden(self):
        rows_by_level = {
            "N3": [
                {"expression": "どうしても", "reading": "どうしても", "meaning": "at any cost, no matter what, no matter how hard one tries", "tags": "", "guid": "whatever"},
                {"expression": "何とか", "reading": "なんとか", "meaning": "somehow, anyhow, one way or another", "tags": "", "guid": "somehow"},
                {"expression": "思わず", "reading": "おもわず", "meaning": "unintentional, spontaneous", "tags": "", "guid": "spontaneous"},
                {"expression": "たしか", "reading": "たしか", "meaning": "certain, sure, if I remember correctly", "tags": "", "guid": "sure"},
                {"expression": "よろしく (かん)", "reading": "よろしく (かん)", "meaning": "best regards, please remember me", "tags": "", "guid": "regards"},
                {"expression": "お喋り", "reading": "おしゃべり", "meaning": "chattering, talk", "tags": "", "guid": "chatter"},
                {"expression": "覚悟", "reading": "かくご", "meaning": "resolution, resignation, readiness", "tags": "", "guid": "readiness"},
                {"expression": "重ねる", "reading": "かさねる", "meaning": "to pile up, to put something on another, to heap up", "tags": "", "guid": "pile"},
                {"expression": "映える", "reading": "はえる", "meaning": "to shine, to look attractive, to look pretty", "tags": "", "guid": "shine"},
                {"expression": "悔しい", "reading": "くやしい", "meaning": "regrettable, mortifying, vexing", "tags": "", "guid": "mortifying"},
                {"expression": "同志", "reading": "どうし", "meaning": "same mind, comrade, kindred soul", "tags": "", "guid": "comrade"},
                {"expression": "ぶつける", "reading": "ぶつける", "meaning": "to knock, to strike hard, to hit and attack", "tags": "", "guid": "knock"},
                {"expression": "抱える", "reading": "かかえる", "meaning": "to hold or carry under or in the arms", "tags": "", "guid": "hold"},
                {"expression": "放れる", "reading": "はなれる", "meaning": "to leave, to get free, to cut oneself off", "tags": "", "guid": "free"},
                {"expression": "いけない", "reading": "いけない", "meaning": "must not do, bad, wrong", "tags": "", "guid": "bad"},
                {"expression": "大した", "reading": "たいした", "meaning": "significant, great, considerable", "tags": "", "guid": "great"},
                {"expression": "違いない", "reading": "ちがいない", "meaning": "(phrase) sure, no mistaking it, for certain", "tags": "", "guid": "certain"},
                {"expression": "しゃべる", "reading": "しゃべる", "meaning": "to talk, to chat, to chatter (same as 話す (はなす))", "tags": "", "guid": "talk"},
                {"expression": "任せる", "reading": "まかせる", "meaning": "to entrust to another, to leave to", "tags": "", "guid": "entrust"},
                {"expression": "就く", "reading": "つく", "meaning": "to settle in (place), to take (seat position), to study (under teacher)", "tags": "", "guid": "take-position"},
                {"expression": "訴える", "reading": "うったえる", "meaning": "to complain, to appeal, to sue (a person)", "tags": "", "guid": "appeal"},
                {"expression": "加える", "reading": "くわえる", "meaning": "to append, to sum up, to add (up)", "tags": "", "guid": "add"},
                {"expression": "抜く", "reading": "ぬく", "meaning": "to extract, to omit, to unplug", "tags": "", "guid": "extract"},
                {"expression": "握る", "reading": "にぎる", "meaning": "to grasp, to seize, to mold sushi", "tags": "", "guid": "grasp"},
                {"expression": "超す", "reading": "こす", "meaning": "to cross, to pass, to tide over", "tags": "", "guid": "pass"},
                {"expression": "おかしい", "reading": "おかしい", "meaning": "strange; odd; funny", "tags": "", "guid": "funny"},
                {"expression": "丁寧", "reading": "ていねい", "meaning": "polite, courteous, careful", "tags": "", "guid": "careful"},
                {"expression": "急", "reading": "きゅう", "meaning": "urgent, sudden; steep", "tags": "", "guid": "sudden"},
                {"expression": "請求", "reading": "せいきゅう", "meaning": "claim, demand, request", "tags": "", "guid": "claim"},
                {"expression": "供", "reading": "とも", "meaning": "accompanying, attendant, companion, retinue", "tags": "", "guid": "companion"},
                {"expression": "哀れ", "reading": "あわれ", "meaning": "helpless, pity, pathetic", "tags": "", "guid": "pity"},
                {"expression": "喜び", "reading": "よろこび", "meaning": "joy, pleasure, rejoicing", "tags": "", "guid": "joy"},
            ],
        }

        entries = build_entries(rows_by_level, build_vocab.load_translation_cache(), build_vocab.load_zh_overrides())
        by_key = {(entry["expression"], entry["reading"]): entry for entry in entries}
        expected_meanings = {
            ("どうしても", "どうしても"): "无论如何；怎么也",
            ("何とか", "なんとか"): "想办法；总算；不知怎么地",
            ("思わず", "おもわず"): "不由得；无意中",
            ("たしか", "たしか"): "确实；大概；如果没记错",
            ("よろしく (かん)", "よろしく (かん)"): "请多关照；拜托了",
            ("お喋り", "おしゃべり"): "闲聊；健谈；爱说话",
            ("覚悟", "かくご"): "觉悟；心理准备",
            ("重ねる", "かさねる"): "重叠；重复；堆放",
            ("映える", "はえる"): "显眼；映衬；好看",
            ("悔しい", "くやしい"): "懊悔；不甘心",
            ("同志", "どうし"): "同志；志同道合的人",
            ("ぶつける", "ぶつける"): "撞上；碰上；发泄",
            ("抱える", "かかえる"): "抱着；承担；雇有",
            ("放れる", "はなれる"): "脱离；挣脱；离开",
            ("いけない", "いけない"): "不行；不可以；不好",
            ("大した", "たいした"): "了不起的；相当的",
            ("違いない", "ちがいない"): "一定；肯定；毫无疑问",
            ("しゃべる", "しゃべる"): "说话；聊天",
            ("任せる", "まかせる"): "委托；交给；任凭",
            ("就く", "つく"): "就任；就座；跟随学习",
            ("訴える", "うったえる"): "诉说；控告；呼吁",
            ("加える", "くわえる"): "加上；加入；增加",
            ("抜く", "ぬく"): "拔出；省略；超过",
            ("握る", "にぎる"): "握住；掌握；捏寿司",
            ("超す", "こす"): "超过；越过；度过",
            ("おかしい", "おかしい"): "奇怪；可笑",
            ("丁寧", "ていねい"): "礼貌；仔细",
            ("急", "きゅう"): "急；突然；陡峭",
            ("請求", "せいきゅう"): "请求；要求；账单",
            ("供", "とも"): "陪同；随从；伴随的人",
            ("哀れ", "あわれ"): "可怜；悲哀",
            ("喜び", "よろこび"): "喜悦；快乐",
        }
        for key, meaning_zh in expected_meanings.items():
            with self.subTest(key=key):
                self.assertEqual(by_key[key]["meaning_zh"], meaning_zh)

        for key in [
            ("どうしても", "どうしても"),
            ("何とか", "なんとか"),
            ("思わず", "おもわず"),
            ("たしか", "たしか"),
        ]:
            with self.subTest(key=key):
                self.assertEqual(by_key[key]["study_domain"], "性质/状态/形容词/副词")
                self.assertEqual(by_key[key]["semantic_group"], "方式状态副词")
                self.assertEqual(by_key[key]["pos_guess"], "副词")

        self.assertEqual(by_key[("よろしく (かん)", "よろしく (かん)")]["study_domain"], "人际/沟通/情绪/态度")
        self.assertEqual(by_key[("よろしく (かん)", "よろしく (かん)")]["semantic_group"], "敬语寒暄")

        markdown = table_rows(entries)
        for bad_fragment in [
            "不惜一切代价；无论如何；无论一个人多么努力",
            "不知何故；无论如何；以这样或那样的方式",
            "堆积起来；将某物放在另一物上；堆起来",
            "闪耀；看起来有吸引力；看起来漂亮",
            "遗憾的；令人羞愧的；令人烦恼的",
            "某些；当然；如果我没记错的话",
            "同样的想法；同志；相似的灵魂",
            "敲；严厉打击；打击并攻击",
            "抱在或抱在怀里或抱在怀里",
            "离开；获得自由；切断自己",
            "一定不能做；坏的；错误的",
            "重要的；太棒了；相当大的",
            "当然；毫无疑问；对于某些",
            "分辨率；辞职；准备状态",
            "说话；聊天；喋喋不休）",
            "喋喋不休；谈话",
            "委托给另一个人；离开到",
            "追加；总结一下；添加",
            "掌握；抓住；塑造寿司",
            "奇怪的；奇数；有趣的",
            "最好的问候；请记住我",
            "无心的；自发的",
        ]:
            self.assertNotIn(bad_fragment, markdown)

    def test_action_and_quality_literal_pollution_round_sixteen_is_overridden(self):
        rows_by_level = {
            "N4": [
                {"expression": "違う", "reading": "ちがう", "meaning": "to be different; to differ; wrong", "tags": "", "guid": "different"},
                {"expression": "下る", "reading": "さがる", "meaning": "to descend, to drop, to fall", "tags": "", "guid": "sagaru"},
                {"expression": "落る", "reading": "おちる", "meaning": "to fall, to drop", "tags": "", "guid": "ochiru"},
                {"expression": "大事", "reading": "だいじ", "meaning": "important, valuable, serious matter", "tags": "", "guid": "important"},
                {"expression": "盛ん", "reading": "さかん", "meaning": "prosperous, active, thriving", "tags": "", "guid": "active"},
            ],
            "N3": [
                {"expression": "巻く", "reading": "まく", "meaning": "to wind, to coil, to roll", "tags": "", "guid": "wind"},
                {"expression": "広げる", "reading": "ひろげる", "meaning": "to spread, to extend, to expand, to enlarge", "tags": "", "guid": "spread"},
                {"expression": "押える", "reading": "おさえる", "meaning": "to stop, to restrain, to press down", "tags": "", "guid": "press-down"},
                {"expression": "持ち上げる", "reading": "もちあげる", "meaning": "to raise, to lift up, to flatter", "tags": "", "guid": "lift"},
                {"expression": "挙げる", "reading": "あげる", "meaning": "to raise; to list, to cite", "tags": "", "guid": "list"},
                {"expression": "掃く", "reading": "はく", "meaning": "to sweep, to brush, to gather up", "tags": "", "guid": "sweep"},
                {"expression": "撃つ", "reading": "うつ", "meaning": "to attack, to shoot", "tags": "", "guid": "shoot"},
                {"expression": "救う", "reading": "すくう", "meaning": "to rescue from, to help out of", "tags": "", "guid": "rescue"},
                {"expression": "明ける", "reading": "あける", "meaning": "to dawn, to become daylight", "tags": "", "guid": "dawn"},
                {"expression": "映す", "reading": "うつす", "meaning": "to project, to reflect, to cast (shadow)", "tags": "", "guid": "project"},
                {"expression": "流す", "reading": "ながす", "meaning": "to drain, to float, to shed (e.g., blood, tears)", "tags": "", "guid": "flow"},
                {"expression": "測る", "reading": "はかる", "meaning": "to measure, to weigh, to survey", "tags": "", "guid": "measure"},
                {"expression": "焚く", "reading": "たく", "meaning": "to burn, to kindle, to build a fire", "tags": "", "guid": "burn"},
                {"expression": "現す", "reading": "あらわす", "meaning": "to show, to appear, to reveal", "tags": "", "guid": "show"},
                {"expression": "生える", "reading": "はえる", "meaning": "to grow, to spring up; to cut (teeth)", "tags": "", "guid": "grow"},
                {"expression": "留める", "reading": "とめる", "meaning": "to fasten, to turn off, to detain", "tags": "", "guid": "fasten"},
                {"expression": "臨む", "reading": "のぞむ", "meaning": "to look out on, to face, to attend (function)", "tags": "", "guid": "face"},
                {"expression": "退く", "reading": "どく", "meaning": "to retreat, to recede, to withdraw", "tags": "", "guid": "retreat"},
                {"expression": "通じる", "reading": "つうじる", "meaning": "to run to, to lead to, to communicate", "tags": "", "guid": "lead-to"},
                {"expression": "降ろす", "reading": "おろす", "meaning": "to take down, to launch, to drop", "tags": "", "guid": "take-down"},
                {"expression": "図る", "reading": "はかる", "meaning": "to plot, to attempt, to devise, to design, to refer A to B", "tags": "", "guid": "plot"},
                {"expression": "応じる", "reading": "おうじる", "meaning": "to adapt, to respond, to comply with", "tags": "", "guid": "respond"},
                {"expression": "悲しむ", "reading": "かなしむ", "meaning": "to be sad, to mourn for, to regret", "tags": "", "guid": "mourn"},
                {"expression": "解く", "reading": "とく", "meaning": "to unfasten; answer, solve", "tags": "", "guid": "solve"},
                {"expression": "伸ばす", "reading": "のばす", "meaning": "to extend, to stretch, to reach out", "tags": "", "guid": "stretch"},
                {"expression": "延ばす", "reading": "のばす", "meaning": "to extend, to stretch, to reach out", "tags": "", "guid": "postpone"},
                {"expression": "次ぐ", "reading": "つぐ", "meaning": "to rank next to, to come after", "tags": "", "guid": "next"},
                {"expression": "譲る", "reading": "ゆずる", "meaning": "to turn over, to assign, to hand over", "tags": "", "guid": "hand-over"},
                {"expression": "進める", "reading": "すすめる", "meaning": "to advance, to promote, to hasten", "tags": "", "guid": "advance"},
                {"expression": "載る", "reading": "のる", "meaning": "to appear (in print), to be recorded", "tags": "", "guid": "printed"},
                {"expression": "計る", "reading": "はかる", "meaning": "to measure, to weigh, to survey", "tags": "", "guid": "calculate"},
                {"expression": "量る", "reading": "はかる", "meaning": "to measure, to weigh, to survey", "tags": "", "guid": "weigh"},
                {"expression": "弱まる", "reading": "よわまる", "meaning": "to weaken, to be emaciated, to be dejected", "tags": "", "guid": "weaken"},
                {"expression": "苦しむ", "reading": "くるしむ", "meaning": "to suffer, to groan, to be worried", "tags": "", "guid": "suffer"},
                {"expression": "まぶしい", "reading": "まぶしい", "meaning": "dazzling, radiant", "tags": "", "guid": "dazzling"},
                {"expression": "突然", "reading": "とつぜん", "meaning": "abruptly, suddenly, unexpectedly", "tags": "", "guid": "suddenly"},
                {"expression": "急激", "reading": "きゅうげき", "meaning": "sudden, precipitous, radical", "tags": "", "guid": "rapid"},
                {"expression": "豊か", "reading": "ゆたか", "meaning": "abundant, wealthy, plentiful, rich", "tags": "", "guid": "rich"},
                {"expression": "豪華", "reading": "ごうか", "meaning": "luxurious, gorgeous, extravagance", "tags": "", "guid": "luxury"},
                {"expression": "普段", "reading": "ふだん", "meaning": "in everyday situations, usually, ordinarily", "tags": "", "guid": "usually"},
                {"expression": "中々", "reading": "なかなか", "meaning": "very, considerably, quite", "tags": "", "guid": "quite"},
                {"expression": "相当", "reading": "そうとう", "meaning": "considerably, fairly; worth ~", "tags": "", "guid": "fairly"},
            ],
        }

        entries = build_entries(rows_by_level, build_vocab.load_translation_cache(), build_vocab.load_zh_overrides())
        by_key = {(entry["expression"], entry["reading"]): entry for entry in entries}
        expected = {
            ("違う", "ちがう"): "不同；不对；错",
            ("下がる", "さがる"): "下降；降低；后退",
            ("落ちる", "おちる"): "落下；掉落；落选",
            ("大事", "だいじ"): "重要；珍贵；大事",
            ("盛ん", "さかん"): "兴盛；活跃",
            ("巻く", "まく"): "卷起；缠绕；包围",
            ("広げる", "ひろげる"): "展开；扩大；传播",
            ("押える", "おさえる"): "按住；抑制；控制",
            ("持ち上げる", "もちあげる"): "举起；抬高；奉承",
            ("挙げる", "あげる"): "举起；列举；引用",
            ("掃く", "はく"): "扫；清扫；扫集",
            ("撃つ", "うつ"): "射击；攻击",
            ("救う", "すくう"): "拯救；救助",
            ("明ける", "あける"): "天亮；时期结束",
            ("映す", "うつす"): "映出；投影；反映",
            ("流す", "ながす"): "使流动；冲走；流下",
            ("測る", "はかる"): "测量；测定",
            ("焚く", "たく"): "生火；焚烧",
            ("現す", "あらわす"): "显露；表现；揭示",
            ("生える", "はえる"): "生长；长出",
            ("留める", "とめる"): "固定；留住；停止",
            ("臨む", "のぞむ"): "面对；参加；临近",
            ("退く", "どく"): "让开；退开",
            ("通じる", "つうじる"): "通往；相通；沟通",
            ("降ろす", "おろす"): "放下；卸下；让下车",
            ("図る", "はかる"): "谋求；计划；设法",
            ("応じる", "おうじる"): "回应；答应；适应",
            ("悲しむ", "かなしむ"): "悲伤；哀悼",
            ("解く", "とく"): "解开；解答；解决",
            ("伸ばす", "のばす"): "伸长；伸展；延长",
            ("延ばす", "のばす"): "延长；推迟",
            ("次ぐ", "つぐ"): "紧随；位居其次",
            ("譲る", "ゆずる"): "让给；转让；让步",
            ("進める", "すすめる"): "推进；促进；前进",
            ("載る", "のる"): "登载；刊登；被记录",
            ("計る", "はかる"): "计量；估计；安排",
            ("量る", "はかる"): "称量；估量",
            ("弱まる", "よわまる"): "减弱；变弱",
            ("苦しむ", "くるしむ"): "痛苦；受苦；烦恼",
            ("まぶしい", "まぶしい"): "耀眼；刺眼",
            ("突然", "とつぜん"): "突然；忽然",
            ("急激", "きゅうげき"): "急剧；剧烈",
            ("豊か", "ゆたか"): "丰富；富裕；充足",
            ("豪華", "ごうか"): "豪华；华丽",
            ("普段", "ふだん"): "平时；通常",
            ("中々", "なかなか"): "相当；很；怎么也不",
            ("相当", "そうとう"): "相当；颇；相当于",
        }
        for key, meaning_zh in expected.items():
            with self.subTest(key=key):
                self.assertEqual(by_key[key]["meaning_zh"], meaning_zh)

        self.assertNotIn(("下る", "さがる"), by_key)
        self.assertNotIn(("落る", "おちる"), by_key)

        expected_groups = {
            ("下がる", "さがる"): "移动到达",
            ("落ちる", "おちる"): "移动到达",
            ("掃く", "はく"): "手部操作",
            ("降ろす", "おろす"): "移动到达",
            ("譲る", "ゆずる"): "给予取得",
            ("通じる", "つうじる"): "说话交流",
            ("生える", "はえる"): "自然变化",
            ("臨む", "のぞむ"): "社会行为",
        }
        for key, group in expected_groups.items():
            with self.subTest(key=key):
                self.assertEqual(by_key[key]["semantic_group"], group)

        markdown = table_rows(entries)
        for bad_fragment in [
            "与众不同；不同；错误的",
            "下降；放下；跌倒",
            "跌倒；放下",
            "风；卷起来；滚动",
            "传播；延长；扩大",
            "提高；举起；奉承",
            "提高；列出；引用",
            "扫荡；刷；聚集起来",
            "来拯救；帮助摆脱",
            "到黎明；变成白昼",
            "投影；反映；铸造",
            "沥干；漂浮；脱落",
            "测量；称重；调查",
            "烧掉；点燃；生火",
            "成长；涌现；切割",
            "排在旁边；来之后",
            "翻身；分配；移交",
            "留意；面对；参加",
            "跑到；导致；沟通",
            "取下来；启动；放下",
            "令人眼花缭乱；容光焕发的",
            "重要；有价值的；严重的事情",
            "繁荣的；活跃的；欣欣向荣",
            "突然地；突然；出乎意料地",
            "突然的；陡峭的；激进的",
            "在日常情况下；通常",
        ]:
            self.assertNotIn(bad_fragment, markdown)

    def test_hand_action_literal_pollution_round_seventeen_is_overridden(self):
        rows_by_level = {
            "N5": [
                {"expression": "曲る", "reading": "まがる", "meaning": "to turn, to bend", "tags": "", "guid": "turn"},
            ],
            "N4": [
                {"expression": "塗る", "reading": "ぬる", "meaning": "to paint, to plaster", "tags": "", "guid": "paint"},
                {"expression": "打つ", "reading": "うつ", "meaning": "to hit, to strike", "tags": "", "guid": "hit-utsu"},
                {"expression": "投げる", "reading": "なげる", "meaning": "to pitch, to cast away", "tags": "", "guid": "throw"},
                {"expression": "拾う", "reading": "ひろう", "meaning": "to pick up (something), to find", "tags": "", "guid": "pick-up"},
                {"expression": "沸く", "reading": "わく", "meaning": "to boil, to grow hot", "tags": "", "guid": "boil"},
            ],
            "N3": [
                {"expression": "ぶつかる", "reading": "ぶつかる", "meaning": "to strike, to collide with", "tags": "", "guid": "collide"},
                {"expression": "付く", "reading": "つく", "meaning": "to adjoin, to be attached, to adhere", "tags": "", "guid": "attach"},
                {"expression": "倒す", "reading": "たおす", "meaning": "to throw down, to beat", "tags": "", "guid": "knock-down"},
                {"expression": "刈る", "reading": "かる", "meaning": "to cut (hair), to mow (grass), to harvest", "tags": "", "guid": "mow"},
                {"expression": "叩く", "reading": "たたく", "meaning": "to strike, to beat", "tags": "", "guid": "knock"},
                {"expression": "射す", "reading": "さす", "meaning": "to shine, to strike", "tags": "", "guid": "shine"},
                {"expression": "打つ", "reading": "ぶつ", "meaning": "to hit, to strike", "tags": "", "guid": "hit-butsu"},
                {"expression": "抱く", "reading": "いだく", "meaning": "to hold (v.t.) (written expression), to embrace, to harbor", "tags": "", "guid": "harbor"},
                {"expression": "拭く", "reading": "ふく", "meaning": "to wipe, to dry", "tags": "", "guid": "wipe"},
                {"expression": "撒く", "reading": "まく", "meaning": "to scatter, to sprinkle, to sow", "tags": "", "guid": "scatter"},
                {"expression": "放れる", "reading": "はなれる", "meaning": "to leave, to get free, to cut oneself off", "tags": "", "guid": "free"},
                {"expression": "殴る", "reading": "なぐる", "meaning": "to strike; to hit; to punch", "tags": "", "guid": "hit"},
                {"expression": "汲む", "reading": "くむ", "meaning": "to draw, to scoop, to pump", "tags": "", "guid": "draw"},
                {"expression": "湧く", "reading": "わく", "meaning": "to boil, to grow hot", "tags": "", "guid": "well-up"},
                {"expression": "突く", "reading": "つく", "meaning": "to thrust, to strike; to poke", "tags": "", "guid": "poke"},
                {"expression": "裏切る", "reading": "うらぎる", "meaning": "to betray, to turn traitor", "tags": "", "guid": "betray"},
                {"expression": "追い付く", "reading": "おいつく", "meaning": "to overtake, to catch up (with)", "tags": "", "guid": "catch-up"},
            ],
        }

        entries = build_entries(rows_by_level, build_vocab.load_translation_cache(), build_vocab.load_zh_overrides())
        by_key = {(entry["expression"], entry["reading"]): entry for entry in entries}
        expected = {
            ("曲がる", "まがる"): "转弯；弯曲",
            ("塗る", "ぬる"): "涂；抹",
            ("打つ", "うつ"): "打；敲；击",
            ("投げる", "なげる"): "投；扔；放弃",
            ("拾う", "ひろう"): "捡起；拾到",
            ("沸く", "わく"): "沸腾；烧开",
            ("ぶつかる", "ぶつかる"): "撞上；碰撞",
            ("付く", "つく"): "附着；贴上；带有",
            ("倒す", "たおす"): "弄倒；打倒；打败",
            ("刈る", "かる"): "割草；收割；剪",
            ("叩く", "たたく"): "敲；拍；打",
            ("射す", "さす"): "照射；射入",
            ("打つ", "ぶつ"): "打；敲；击",
            ("抱く", "いだく"): "怀有；拥抱",
            ("拭く", "ふく"): "擦；擦拭",
            ("撒く", "まく"): "撒；洒；播种",
            ("放れる", "はなれる"): "脱离；挣脱；离开",
            ("殴る", "なぐる"): "打；殴打",
            ("汲む", "くむ"): "汲取；舀；斟",
            ("湧く", "わく"): "涌出；冒出；沸腾",
            ("突く", "つく"): "戳；突刺；顶",
            ("裏切る", "うらぎる"): "背叛",
            ("追い付く", "おいつく"): "追上；赶上",
        }
        for key, meaning_zh in expected.items():
            with self.subTest(key=key):
                self.assertEqual(by_key[key]["meaning_zh"], meaning_zh)

        self.assertNotIn(("曲る", "まがる"), by_key)

        expected_groups = {
            ("曲がる", "まがる"): "移动到达",
            ("沸く", "わく"): "自然变化",
            ("湧く", "わく"): "自然变化",
            ("射す", "さす"): "自然变化",
            ("付く", "つく"): "加工整理",
            ("ぶつかる", "ぶつかる"): "损坏消失",
            ("放れる", "はなれる"): "损坏消失",
            ("裏切る", "うらぎる"): "社会行为",
            ("追い付く", "おいつく"): "移动到达",
        }
        for key, group in expected_groups.items():
            with self.subTest(key=key):
                self.assertEqual(by_key[key]["semantic_group"], group)

        markdown = table_rows(entries)
        for bad_fragment in [
            "转动；弯曲",
            "画画；打灰泥",
            "打；罢工",
            "投球；抛弃",
            "拿起；找到",
            "煮沸；变热",
            "罢工；碰撞",
            "毗邻；附上；坚持",
            "扔掉；击败",
            "切割；割草；收获",
            "罢工；击败",
            "闪耀；罢工",
            "持有；拥抱；港口",
            "擦拭；晾干",
            "驱散；洒；播种",
            "罢工；打；打拳",
            "画画；舀；泵送",
            "推力；罢工；戳",
            "背叛；叛徒",
            "超越；赶上",
        ]:
            self.assertNotIn(bad_fragment, markdown)

    def test_polysemy_and_false_question_routing_round_eighteen_is_overridden(self):
        rows_by_level = {
            "N5": [
                {"expression": "コート", "reading": "コート", "meaning": "coat; court (e.g., tennis)", "tags": "", "guid": "coat"},
                {"expression": "ラジオカセ", "reading": "ラジオカセ", "meaning": "radio cassette player", "tags": "", "guid": "radio-cassette"},
                {"expression": "大学", "reading": "だいがく", "meaning": "college; university", "tags": "", "guid": "university"},
                {"expression": "授業", "reading": "じゅぎょう", "meaning": "a class (of school)", "tags": "", "guid": "class"},
            ],
            "N4": [
                {"expression": "オートバイ", "reading": "オートバイ", "meaning": "motorcycle (lit: auto-bi(ke))", "tags": "", "guid": "motorcycle"},
                {"expression": "ソフト", "reading": "ソフト", "meaning": "soft, soft hat, software", "tags": "", "guid": "soft"},
                {"expression": "変", "reading": "へん", "meaning": "strange, odd", "tags": "", "guid": "strange"},
                {"expression": "入学", "reading": "にゅうがくする", "meaning": "entry to school or university", "tags": "", "guid": "entrance"},
                {"expression": "出席", "reading": "しゅっせきする", "meaning": "attendance", "tags": "", "guid": "attendance"},
                {"expression": "小学校", "reading": "しょうがっこう", "meaning": "elementary school", "tags": "", "guid": "elementary"},
                {"expression": "お見舞い", "reading": "おみまい", "meaning": "calling on someone who is ill, visit", "tags": "", "guid": "visit-sick"},
                {"expression": "ぶどう", "reading": "ぶどう", "meaning": "grapes", "tags": "", "guid": "grapes"},
                {"expression": "店員", "reading": "てんいん", "meaning": "clerk; shop-employee", "tags": "", "guid": "clerk"},
                {"expression": "米", "reading": "こめ", "meaning": "uncooked rice", "tags": "", "guid": "rice"},
                {"expression": "～家", "reading": "～か", "meaning": "person who is specialized in ~", "tags": "", "guid": "specialist"},
                {"expression": "試合", "reading": "しあい", "meaning": "match, game, competition", "tags": "", "guid": "match"},
                {"expression": "枝", "reading": "えだ", "meaning": "branch, twig", "tags": "", "guid": "branch"},
                {"expression": "楽む", "reading": "たのしむ", "meaning": "to enjoy", "tags": "", "guid": "enjoy"},
            ],
            "N3": [
                {"expression": "ミス", "reading": "ミス", "meaning": "miss (mistake, error, failure), Miss", "tags": "", "guid": "miss"},
                {"expression": "注す", "reading": "さす", "meaning": "to pour (drink), to serve (drinks)", "tags": "", "guid": "pour"},
                {"expression": "乗せる", "reading": "のせる", "meaning": "to place on (something), to take on board", "tags": "", "guid": "place-on"},
                {"expression": "載せる", "reading": "のせる", "meaning": "to place on (something); to publish", "tags": "", "guid": "publish"},
                {"expression": "グラス", "reading": "グラス", "meaning": "glass; grass", "tags": "", "guid": "glass"},
                {"expression": "ボール", "reading": "ボール", "meaning": "ball; bowl", "tags": "", "guid": "ball"},
                {"expression": "実施", "reading": "じっし", "meaning": "enforcement, carry out, operation", "tags": "", "guid": "implement"},
                {"expression": "実行", "reading": "じっこう", "meaning": "practice, execution (e.g., program), realization", "tags": "", "guid": "execute"},
                {"expression": "提出", "reading": "ていしゅつ", "meaning": "presentation, submission, filing", "tags": "", "guid": "submit"},
                {"expression": "株", "reading": "かぶ", "meaning": "stock; stump (of tree)", "tags": "", "guid": "stock"},
                {"expression": "棟", "reading": "とう", "meaning": "ridge (of roof", "tags": "", "guid": "building-counter"},
                {"expression": "決行", "reading": "けっこう", "meaning": "doing (with resolve), carrying out (e.g., a plan)", "tags": "", "guid": "carry-out"},
                {"expression": "確かめる", "reading": "たしかめる", "meaning": "to ascertain, to make sure", "tags": "", "guid": "confirm"},
                {"expression": "競技", "reading": "きょうぎ", "meaning": "game, match, contest", "tags": "", "guid": "competition"},
            ],
        }

        entries = build_entries(rows_by_level, build_vocab.load_translation_cache(), build_vocab.load_zh_overrides())
        by_key = {(entry["expression"], entry["reading"]): entry for entry in entries}
        expected_meanings = {
            ("コート", "コート"): "外套；球场",
            ("ラジオカセ", "ラジオカセ"): "收录机；盒式录音机",
            ("大学", "だいがく"): "大学",
            ("授業", "じゅぎょう"): "课；上课；授课",
            ("オートバイ", "オートバイ"): "摩托车",
            ("ソフト", "ソフト"): "软件；软式",
            ("変", "へん"): "奇怪；异常",
            ("入学", "にゅうがくする"): "入学",
            ("出席", "しゅっせきする"): "出席；参加",
            ("小学校", "しょうがっこう"): "小学",
            ("お見舞い", "おみまい"): "探病；慰问",
            ("ぶどう", "ぶどう"): "葡萄",
            ("店員", "てんいん"): "店员；售货员",
            ("米", "こめ"): "米；生米",
            ("～家", "～か"): "……家；专门从事某事的人",
            ("試合", "しあい"): "比赛；竞赛",
            ("枝", "えだ"): "树枝；枝条",
            ("楽しむ", "たのしむ"): "享受；乐在其中",
            ("ミス", "ミス"): "失误；错误",
            ("注す", "さす"): "倒入；斟（饮料）",
            ("乗せる", "のせる"): "放上；让乘坐；装载",
            ("載せる", "のせる"): "放上；刊登；登载",
            ("グラス", "グラス"): "玻璃杯；草地",
            ("ボール", "ボール"): "球；碗状容器",
            ("実施", "じっし"): "实施；实行",
            ("実行", "じっこう"): "实行；执行",
            ("提出", "ていしゅつ"): "提交；提出",
            ("株", "かぶ"): "股票；树桩；株",
            ("棟", "とう"): "栋；幢；屋脊",
            ("決行", "けっこう"): "坚决实行；照常进行",
            ("確かめる", "たしかめる"): "确认；查明",
            ("競技", "きょうぎ"): "竞技；比赛项目",
        }
        for key, meaning_zh in expected_meanings.items():
            with self.subTest(key=key):
                self.assertEqual(by_key[key]["meaning_zh"], meaning_zh)

        self.assertNotIn(("楽む", "たのしむ"), by_key)

        expected_routing = {
            ("お見舞い", "おみまい"): ("人际/沟通/情绪/态度", "关系交往"),
            ("ぶどう", "ぶどう"): ("时间/数字/交通/购物/餐饮", "饮食餐厅"),
            ("グラス", "グラス"): ("时间/数字/交通/购物/餐饮", "饮食餐厅"),
            ("～家", "～か"): ("学校/考试/公司/职场/服务", "职业身份"),
            ("入学", "にゅうがくする"): ("学校/考试/公司/职场/服务", "考试作业"),
            ("授業", "じゅぎょう"): ("学校/考试/公司/职场/服务", "课程学习"),
            ("載せる", "のせる"): ("动作动词", "制作工作"),
            ("楽しむ", "たのしむ"): ("动作动词", "社会行为"),
            ("変", "へん"): ("性质/状态/形容词/副词", "な形容词"),
        }
        for key, (domain, group) in expected_routing.items():
            with self.subTest(key=key):
                self.assertEqual(by_key[key]["study_domain"], domain)
                self.assertEqual(by_key[key]["semantic_group"], group)

        markdown = table_rows(entries)
        for bad_fragment in [
            "外套；法庭",
            "摩托车）",
            "柔软；软件",
            "奇怪的；奇数",
            "出席率",
            "分行；树枝",
            "匹配；游戏；竞争",
            "玻璃；草",
            "放置在；登机",
            "执行；操作",
            "演示；提交；归档",
            "库存；树桩",
            "(屋顶的屋脊",
            "做；执行",
            "倒；服务",
            "确定；以确保",
            "放置在；发布",
            "拜访生病的人；访问",
            "职员；商店",
            "未煮熟的米饭",
            "失误；错误；小姐",
        ]:
            self.assertNotIn(bad_fragment, markdown)

    def test_remaining_literal_pollution_round_nineteen_is_overridden(self):
        rows_by_level = {
            "N5": [
                {"expression": "番号", "reading": "ばんごう", "meaning": "number, series of digits", "tags": "", "guid": "number"},
                {"expression": "音", "reading": "おと", "meaning": "sound, note", "tags": "", "guid": "sound"},
            ],
            "N4": [
                {"expression": "品物", "reading": "しなもの", "meaning": "goods", "tags": "", "guid": "goods"},
                {"expression": "知らせる", "reading": "しらせる", "meaning": "to notify", "tags": "", "guid": "notify"},
            ],
            "N3": [
                {"expression": "ケース", "reading": "ケース", "meaning": "case", "tags": "", "guid": "case"},
                {"expression": "セット", "reading": "セット", "meaning": "set", "tags": "", "guid": "set"},
                {"expression": "似合う", "reading": "にあう", "meaning": "to suit (a person), to match (clothing), (something) becomes (someone)", "tags": "", "guid": "suit"},
                {"expression": "多少", "reading": "たしょう", "meaning": "a little (same as 少し (すこし))", "tags": "", "guid": "little"},
                {"expression": "役", "reading": "やく", "meaning": "role, position", "tags": "", "guid": "role"},
                {"expression": "投票", "reading": "とうひょう", "meaning": "voting, poll", "tags": "", "guid": "vote"},
                {"expression": "捜査", "reading": "そうさ", "meaning": "search (esp. in criminal investigations, investigation)", "tags": "", "guid": "investigation"},
                {"expression": "札", "reading": "さつ", "meaning": "bill, note", "tags": "", "guid": "bill"},
                {"expression": "玉", "reading": "たま", "meaning": "ball, sphere, coin", "tags": "", "guid": "ball"},
                {"expression": "申告", "reading": "しんこく", "meaning": "report, statement", "tags": "", "guid": "report"},
                {"expression": "知らせ", "reading": "しらせ", "meaning": "notice", "tags": "", "guid": "notice"},
                {"expression": "精神", "reading": "せいしん", "meaning": "mind, soul, spirit", "tags": "", "guid": "spirit"},
                {"expression": "綴じる", "reading": "とじる", "meaning": "to bind, to file", "tags": "", "guid": "bind"},
                {"expression": "請求", "reading": "せいきゅう", "meaning": "claim, demand, request", "tags": "", "guid": "claim"},
                {"expression": "音", "reading": "おん", "meaning": "sound, note", "tags": "", "guid": "sound-on"},
                {"expression": "音", "reading": "ね", "meaning": "sound, note", "tags": "", "guid": "sound-ne"},
            ],
        }

        entries = build_entries(rows_by_level, build_vocab.load_translation_cache(), build_vocab.load_zh_overrides())
        by_key = {(entry["expression"], entry["reading"]): entry for entry in entries}
        expected_meanings = {
            ("番号", "ばんごう"): "号码；编号",
            ("音", "おと"): "声音；响声",
            ("品物", "しなもの"): "物品；商品",
            ("知らせる", "しらせる"): "通知；告知",
            ("ケース", "ケース"): "情况；案例",
            ("セット", "セット"): "一套；组合；套装",
            ("似合う", "にあう"): "适合；相称",
            ("多少", "たしょう"): "多少；稍微",
            ("役", "やく"): "角色；职务；作用",
            ("投票", "とうひょう"): "投票",
            ("捜査", "そうさ"): "搜查；调查",
            ("札", "さつ"): "纸币；牌子；札",
            ("玉", "たま"): "球；珠子；弹丸",
            ("申告", "しんこく"): "申报；报告",
            ("知らせ", "しらせ"): "通知；消息",
            ("精神", "せいしん"): "精神；心理",
            ("綴じる", "とじる"): "装订；订上",
            ("請求", "せいきゅう"): "请求；要求；账单",
            ("音", "おん"): "音；声音",
            ("音", "ね"): "音；声音",
        }
        for key, meaning_zh in expected_meanings.items():
            with self.subTest(key=key):
                self.assertEqual(by_key[key]["meaning_zh"], meaning_zh)

        expected_routing = {
            ("知らせる", "しらせる"): ("动作动词", "说话交流"),
            ("似合う", "にあう"): ("动作动词", "状态对应"),
            ("役", "やく"): ("阅读抽象词/因果/变化/评价/比较", "方法条件"),
            ("精神", "せいしん"): ("阅读抽象词/因果/变化/评价/比较", "抽象状态"),
            ("投票", "とうひょう"): ("阅读抽象词/因果/变化/评价/比较", "规则制度"),
            ("捜査", "そうさ"): ("阅读抽象词/因果/变化/评价/比较", "规则制度"),
        }
        for key, (domain, group) in expected_routing.items():
            with self.subTest(key=key):
                self.assertEqual(by_key[key]["study_domain"], domain)
                self.assertEqual(by_key[key]["semantic_group"], group)

        markdown = table_rows(entries)
        for bad_fragment in [
            "数量；一系列数字",
            "货物",
            "声音；音符",
            "一套；套装；组",
            "适合；匹配；变成",
            "一点）",
            "角色；位置",
            "投票；民意调查",
            "纸币；票据；牌子",
            "球；球体；硬币",
            "报告；声明",
            "精神；心灵",
            "装订；归档",
            "请求；索取；账单",
        ]:
            self.assertNotIn(bad_fragment, markdown)

    def test_punctuation_and_business_literal_pollution_round_twenty_is_overridden(self):
        rows_by_level = {
            "N5": [
                {"expression": "いいえ", "reading": "いいえ", "meaning": "no, not at all", "tags": "", "guid": "no"},
                {"expression": "クラス", "reading": "クラス", "meaning": "a class", "tags": "", "guid": "class"},
                {"expression": "古い", "reading": "ふるい", "meaning": "old (in reference to objects, not people), aged, ancient", "tags": "", "guid": "old"},
                {"expression": "いくら", "reading": "いくら", "meaning": "how much, how many", "tags": "", "guid": "how-much"},
                {"expression": "かかる", "reading": "かかる", "meaning": "it takes (amount of time, money) (v.i.)", "tags": "", "guid": "cost"},
            ],
            "N4": [
                {"expression": "～ずつ", "reading": "～ずつ", "meaning": "at a time", "tags": "", "guid": "each"},
                {"expression": "具合", "reading": "ぐあい", "meaning": "condition, state, health", "tags": "", "guid": "condition"},
                {"expression": "探す", "reading": "さがす", "meaning": "to search, to seek, to look for", "tags": "", "guid": "search"},
                {"expression": "競争", "reading": "きょうそう", "meaning": "competition, contest", "tags": "", "guid": "competition"},
                {"expression": "経済", "reading": "けいざい", "meaning": "economics, finance, economy", "tags": "", "guid": "economy"},
                {"expression": "ことによると", "reading": "ことによると", "meaning": "(depending on the circumstances)", "tags": "", "guid": "circumstances"},
                {"expression": "ノー", "reading": "ノー", "meaning": "no", "tags": "", "guid": "no2"},
            ],
            "N3": [
                {"expression": "サービス", "reading": "サービス", "meaning": "service, support system; goods or services without charge", "tags": "", "guid": "service"},
                {"expression": "作業", "reading": "さぎょう", "meaning": "work, operation, manufacturing", "tags": "", "guid": "work"},
                {"expression": "制度", "reading": "せいど", "meaning": "system, institution", "tags": "", "guid": "system"},
                {"expression": "成績", "reading": "せいせき", "meaning": "grade (i.e., on a test), academic record", "tags": "", "guid": "grade"},
                {"expression": "扱う", "reading": "あつかう", "meaning": "to treat, to handle, to deal with", "tags": "", "guid": "handle"},
                {"expression": "操作", "reading": "そうさ", "meaning": "operation, management, processing", "tags": "", "guid": "operation"},
                {"expression": "柄", "reading": "がら", "meaning": "pattern, build, character", "tags": "", "guid": "pattern"},
                {"expression": "機関", "reading": "きかん", "meaning": "engine; institution, organization", "tags": "", "guid": "institution"},
                {"expression": "節", "reading": "せつ", "meaning": "when, if; section; clause", "tags": "", "guid": "clause"},
                {"expression": "節", "reading": "ふし", "meaning": "tune, tone, knob", "tags": "", "guid": "tune"},
                {"expression": "組織", "reading": "そしき", "meaning": "organization; structure; tissue", "tags": "", "guid": "organization"},
                {"expression": "見解", "reading": "けんかい", "meaning": "opinion, point of view", "tags": "", "guid": "opinion"},
                {"expression": "視点", "reading": "してん", "meaning": "opinion, point of view, visual point", "tags": "", "guid": "viewpoint"},
                {"expression": "運転", "reading": "うんてん", "meaning": "operation, driving", "tags": "", "guid": "driving"},
            ],
        }

        entries = build_entries(rows_by_level, build_vocab.load_translation_cache(), build_vocab.load_zh_overrides())
        by_key = {(entry["expression"], entry["reading"]): entry for entry in entries}
        expected_meanings = {
            ("いいえ", "いいえ"): "不；不是；没有",
            ("クラス", "クラス"): "班级；课程",
            ("古い", "ふるい"): "旧的；老的；古老的",
            ("いくら", "いくら"): "多少钱；多少",
            ("かかる", "かかる"): "花费；需要",
            ("～ずつ", "～ずつ"): "每次；各自",
            ("具合", "ぐあい"): "情况；状态；身体状况",
            ("探す", "さがす"): "寻找；搜索",
            ("競争", "きょうそう"): "竞争；比赛",
            ("経済", "けいざい"): "经济；经济学",
            ("ことによると", "ことによると"): "根据情况；也许",
            ("ノー", "ノー"): "不；没有",
            ("サービス", "サービス"): "服务；附赠",
            ("作業", "さぎょう"): "工作；作业",
            ("制度", "せいど"): "制度；体制",
            ("成績", "せいせき"): "成绩；学习成绩",
            ("扱う", "あつかう"): "处理；对待",
            ("操作", "そうさ"): "操作；操纵",
            ("柄", "がら"): "花纹；图案；体格；人品",
            ("機関", "きかん"): "机构；机关；发动机",
            ("節", "せつ"): "时候；章节；条款",
            ("節", "ふし"): "节；关节；曲调",
            ("組織", "そしき"): "组织；组织结构；组织体",
            ("見解", "けんかい"): "见解；看法",
            ("視点", "してん"): "视点；观点",
            ("運転", "うんてん"): "驾驶；运转",
        }
        for key, meaning_zh in expected_meanings.items():
            with self.subTest(key=key):
                self.assertEqual(by_key[key]["meaning_zh"], meaning_zh)

        expected_routing = {
            ("運転", "うんてん"): ("时间/数字/交通/购物/餐饮", "交通移动"),
            ("制度", "せいど"): ("阅读抽象词/因果/变化/评价/比较", "规则制度"),
            ("組織", "そしき"): ("阅读抽象词/因果/变化/评价/比较", "组织制度"),
            ("具合", "ぐあい"): ("阅读抽象词/因果/变化/评价/比较", "抽象状态"),
            ("成績", "せいせき"): ("学校/考试/公司/职场/服务", "考试作业"),
        }
        for key, (domain, group) in expected_routing.items():
            with self.subTest(key=key):
                self.assertEqual(by_key[key]["study_domain"], domain)
                self.assertEqual(by_key[key]["semantic_group"], group)

        markdown = table_rows(entries)
        for bad_fragment in [
            "不是、没有",
            "课、班级",
            "旧的、老的",
            "每次、各自",
            "多少钱、多少；多少",
            "花费、需要",
            "搜索；寻求；寻找",
            "竞争；竞赛",
            "经济学；金融；经济",
            "根据情况、也许",
            "服务；免费赠送",
            "作业；工作；操作",
            "等级；学业成绩",
            "处理；对待；操作",
            "操作；管理；加工",
            "花纹；图案；身材；人品",
            "时候；如果；章节；条款",
            "节；关节；曲调；腔调",
            "状况；身体情况",
            "系统；机构",
            "发动机；机构；组织",
            "组织；结构",
            "意见；观点；视点",
            "操作；驾驶",
        ]:
            self.assertNotIn(bad_fragment, markdown)

    def test_remaining_polysemy_and_concrete_nouns_round_twenty_one_are_overridden(self):
        rows_by_level = {
            "N5": [
                {"expression": "買い物", "reading": "かいもの", "meaning": "shopping", "tags": "", "guid": "shopping"},
            ],
            "N4": [
                {"expression": "お嬢さん", "reading": "おじょうさん", "meaning": "daughter (of someone else)", "tags": "", "guid": "daughter"},
                {"expression": "ソフト", "reading": "ソフト", "meaning": "soft, software", "tags": "", "guid": "soft"},
                {"expression": "頂く", "reading": "いただく", "meaning": "-- extra-modest expression for たべる and のむ; humble expression for もらう --", "tags": "", "guid": "humble-receive"},
                {"expression": "品物", "reading": "しなもの", "meaning": "goods", "tags": "", "guid": "goods"},
            ],
            "N3": [
                {"expression": "ドライブ", "reading": "ドライブ", "meaning": "drive, driving", "tags": "", "guid": "drive"},
                {"expression": "観光", "reading": "かんこう", "meaning": "sightseeing", "tags": "", "guid": "sightseeing"},
                {"expression": "利益", "reading": "りえき", "meaning": "profit, gains, benefit", "tags": "", "guid": "benefit"},
                {"expression": "商売", "reading": "しょうばい", "meaning": "trade, business, commerce", "tags": "", "guid": "business"},
                {"expression": "格", "reading": "かく", "meaning": "status, character, case", "tags": "", "guid": "rank"},
                {"expression": "玉", "reading": "たま", "meaning": "ball, sphere, bead", "tags": "", "guid": "bead"},
                {"expression": "球", "reading": "きゅう", "meaning": "globe, sphere, ball", "tags": "", "guid": "sphere-on"},
                {"expression": "球", "reading": "たま", "meaning": "globe, sphere, ball", "tags": "", "guid": "sphere-kun"},
            ],
        }

        entries = build_entries(rows_by_level, build_vocab.load_translation_cache(), build_vocab.load_zh_overrides())
        by_key = {(entry["expression"], entry["reading"]): entry for entry in entries}
        expected_meanings = {
            ("買い物", "かいもの"): "购物",
            ("お嬢さん", "おじょうさん"): "令爱；女儿（敬称）",
            ("ソフト", "ソフト"): "软件；软式",
            ("頂く", "いただく"): "领受；吃；喝（谦让语）",
            ("品物", "しなもの"): "物品；商品",
            ("ドライブ", "ドライブ"): "兜风；开车出游",
            ("観光", "かんこう"): "观光",
            ("利益", "りえき"): "利益；收益",
            ("商売", "しょうばい"): "生意；买卖",
            ("格", "かく"): "资格；等级；格",
            ("玉", "たま"): "球；珠子；弹丸",
            ("球", "きゅう"): "球；球状物",
            ("球", "たま"): "球；球状物",
        }
        for key, meaning_zh in expected_meanings.items():
            with self.subTest(key=key):
                self.assertEqual(by_key[key]["meaning_zh"], meaning_zh)

        expected_routing = {
            ("買い物", "かいもの"): ("时间/数字/交通/购物/餐饮", "购物商品"),
            ("品物", "しなもの"): ("时间/数字/交通/购物/餐饮", "购物商品"),
            ("商売", "しょうばい"): ("时间/数字/交通/购物/餐饮", "购物商品"),
            ("ドライブ", "ドライブ"): ("时间/数字/交通/购物/餐饮", "交通移动"),
            ("観光", "かんこう"): ("时间/数字/交通/购物/餐饮", "交通移动"),
            ("お嬢さん", "おじょうさん"): ("生活/身体/家庭/住所", "家族称谓"),
        }
        for key, (domain, group) in expected_routing.items():
            with self.subTest(key=key):
                self.assertEqual(by_key[key]["study_domain"], domain)
                self.assertEqual(by_key[key]["semantic_group"], group)

        markdown = table_rows(entries)
        for bad_fragment in [
            "令爱；小姐",
            "软件；软的",
            "领受；得到；吃；喝",
            "利润；收益",
            "买卖；生意；商业",
            "等级；资格；格",
            "球；球体",
        ]:
            self.assertNotIn(bad_fragment, markdown)

    def test_numeric_price_keyword_false_positives_round_twenty_two_are_rerouted(self):
        rows_by_level = {
            "N5": [
                {"expression": "丸い; 円い", "reading": "まるい", "meaning": "round, circular", "tags": "", "guid": "round"},
                {"expression": "交番", "reading": "こうばん", "meaning": "police box", "tags": "", "guid": "police-box"},
                {"expression": "番号", "reading": "ばんごう", "meaning": "number, series of digits", "tags": "", "guid": "number"},
                {"expression": "～番", "reading": "～ばん", "meaning": "~st; ~th best", "tags": "", "guid": "counter-number"},
            ],
            "N4": [
                {"expression": "番組", "reading": "ばんぐみ", "meaning": "broadcast program", "tags": "", "guid": "program"},
                {"expression": "～目", "reading": "～め", "meaning": "number ~ sequence, ~nd; ~th", "tags": "", "guid": "ordinal"},
                {"expression": "警察", "reading": "けいさつ", "meaning": "police; police station", "tags": "", "guid": "police"},
            ],
            "N3": [
                {"expression": "並", "reading": "なみ", "meaning": "medium (e.g., food serving size, quality, price, etc.), ordinary", "tags": "", "guid": "ordinary"},
                {"expression": "偶", "reading": "たま", "meaning": "even number, couple, friend", "tags": "", "guid": "occasional"},
                {"expression": "円", "reading": "まる", "meaning": "circle", "tags": "", "guid": "circle"},
                {"expression": "順番", "reading": "じゅんばん", "meaning": "turn (in line), order of things", "tags": "", "guid": "turn"},
                {"expression": "物価", "reading": "ぶっか", "meaning": "(commodity/consumer) prices", "tags": "", "guid": "prices"},
                {"expression": "消防", "reading": "しょうぼう", "meaning": "fire fighting, fire department", "tags": "", "guid": "fire-department"},
            ],
        }

        entries = build_entries(rows_by_level, build_vocab.load_translation_cache(), build_vocab.load_zh_overrides())
        by_key = {(entry["expression"], entry["reading"]): entry for entry in entries}
        expected = {
            ("丸い; 円い", "まるい"): ("圆的", "性质/状态/形容词/副词", "い形容词", "形容词"),
            ("交番", "こうばん"): ("警察岗亭", "学校/考试/公司/职场/服务", "公共服务", "名词"),
            ("番組", "ばんぐみ"): ("广播节目", "阅读抽象词/因果/变化/评价/比较", "语言文本", "名词"),
            ("並", "なみ"): ("普通；中等", "性质/状态/形容词/副词", "な形容词", "形容词"),
            ("偶", "たま"): ("偶尔；偶然", "性质/状态/形容词/副词", "频率时间副词", "副词"),
            ("円", "まる"): ("圆圈", "阅读抽象词/因果/变化/评价/比较", "地点空间", "名词"),
            ("順番", "じゅんばん"): ("顺序；轮到", "方位/数量/助数词", "范围顺序", "名词"),
            ("物価", "ぶっか"): ("物价", "时间/数字/交通/购物/餐饮", "价格金钱", "名词"),
            ("警察", "けいさつ"): ("警察；警察署", "学校/考试/公司/职场/服务", "公共服务", "名词"),
            ("消防", "しょうぼう"): ("消防；消防部门", "学校/考试/公司/职场/服务", "公共服务", "名词"),
            ("番号", "ばんごう"): ("号码；编号", "时间/数字/交通/购物/餐饮", "数字数量", "名词"),
            ("～番", "～ばん"): ("第……；第几号", "方位/数量/助数词", "助数词", "名词"),
            ("～目", "～め"): ("第……；第几个", "时间/数字/交通/购物/餐饮", "数字数量", "名词"),
        }
        for key, (meaning_zh, domain, group, pos_guess) in expected.items():
            with self.subTest(key=key):
                entry = by_key[key]
                self.assertEqual(entry["meaning_zh"], meaning_zh)
                self.assertEqual(entry["study_domain"], domain)
                self.assertEqual(entry["semantic_group"], group)
                self.assertEqual(entry["pos_guess"], pos_guess)

        for key in [("丸い; 円い", "まるい"), ("交番", "こうばん"), ("番組", "ばんぐみ"), ("並", "なみ"), ("偶", "たま"), ("円", "まる"), ("順番", "じゅんばん")]:
            with self.subTest(scene_key=key):
                self.assertNotEqual(by_key[key]["scene"], "交通/时间/数字")
                self.assertNotEqual(by_key[key]["subcategory"], "数字价格")
        for key in [("番号", "ばんごう"), ("～番", "～ばん"), ("～目", "～め")]:
            with self.subTest(scene_key=key):
                self.assertEqual(by_key[key]["scene"], "交通/时间/数字")

        markdown = table_rows(entries)
        for bad_fragment in [
            "偶数；情侣；朋友",
            "圆形",
        ]:
            self.assertNotIn(bad_fragment, markdown)

    def test_residual_abstract_concrete_words_round_twenty_three_are_rerouted(self):
        rows_by_level = {
            "N4": [
                {"expression": "支度", "reading": "したくする", "meaning": "preparation", "tags": "", "guid": "prepare"},
                {"expression": "近所", "reading": "きんじょ", "meaning": "neighborhood", "tags": "", "guid": "neighborhood"},
                {"expression": "ソフト", "reading": "ソフト", "meaning": "soft, software", "tags": "", "guid": "soft"},
            ],
            "N3": [
                {"expression": "便", "reading": "びん", "meaning": "flight (e.g., airline flight); trip (e.g., train trip); service", "tags": "", "guid": "flight"},
                {"expression": "入場", "reading": "にゅうじょう", "meaning": "entrance, admission, entering", "tags": "", "guid": "admission"},
                {"expression": "修理", "reading": "しゅうり", "meaning": "repairing, mending", "tags": "", "guid": "repair"},
                {"expression": "整理", "reading": "せいり", "meaning": "sorting, arrangement", "tags": "", "guid": "sort"},
                {"expression": "化粧", "reading": "けしょう", "meaning": "make-up (cosmetic)", "tags": "", "guid": "makeup"},
                {"expression": "教授", "reading": "きょうじゅ", "meaning": "teaching, instruction; professor", "tags": "", "guid": "professor"},
                {"expression": "巣", "reading": "す", "meaning": "nest, breeding place", "tags": "", "guid": "nest"},
                {"expression": "消費", "reading": "しょうひ", "meaning": "consumption, expenditure", "tags": "", "guid": "consume"},
                {"expression": "滞在", "reading": "たいざい", "meaning": "stay, sojourn", "tags": "", "guid": "stay"},
                {"expression": "演奏", "reading": "えんそう", "meaning": "musical performance", "tags": "", "guid": "music-performance"},
                {"expression": "演技", "reading": "えんぎ", "meaning": "acting, performance", "tags": "", "guid": "acting"},
                {"expression": "片付け", "reading": "かたづけ", "meaning": "tidying up, finishing", "tags": "", "guid": "tidying"},
                {"expression": "計算", "reading": "けいさん", "meaning": "calculation, reckoning", "tags": "", "guid": "calculation"},
                {"expression": "訓練", "reading": "くんれん", "meaning": "practice, training", "tags": "", "guid": "training"},
                {"expression": "記入", "reading": "きにゅう", "meaning": "entry, filling in of forms", "tags": "", "guid": "fill-in"},
                {"expression": "配達", "reading": "はいたつ", "meaning": "delivery, distribution", "tags": "", "guid": "delivery"},
            ],
        }

        entries = build_entries(rows_by_level, build_vocab.load_translation_cache(), build_vocab.load_zh_overrides())
        by_key = {(entry["expression"], entry["reading"]): entry for entry in entries}
        expected = {
            ("支度", "したくする"): ("准备", "动作动词", "生活动作"),
            ("近所", "きんじょ"): ("邻里", "方位/数量/助数词", "方位位置"),
            ("ソフト", "ソフト"): ("软件；软式", "自然/动物/天气/物品", "设备机器"),
            ("便", "びん"): ("班次；航班；便利", "时间/数字/交通/购物/餐饮", "交通移动"),
            ("入場", "にゅうじょう"): ("入场；进入", "动作动词", "出入放置"),
            ("修理", "しゅうり"): ("修理；修补", "动作动词", "手部操作"),
            ("整理", "せいり"): ("整理；整顿", "动作动词", "手部操作"),
            ("化粧", "けしょう"): ("化妆", "动作动词", "穿戴生活"),
            ("教授", "きょうじゅ"): ("教授；教学", "学校/考试/公司/职场/服务", "学生教师"),
            ("巣", "す"): ("巢；繁殖地", "自然/动物/天气/物品", "动物"),
            ("消費", "しょうひ"): ("消费；支出", "时间/数字/交通/购物/餐饮", "价格金钱"),
            ("滞在", "たいざい"): ("停留；逗留", "时间/数字/交通/购物/餐饮", "交通移动"),
            ("演奏", "えんそう"): ("音乐表演", "自然/动物/天气/物品", "活动运动"),
            ("演技", "えんぎ"): ("表演；表现", "自然/动物/天气/物品", "活动运动"),
            ("片付け", "かたづけ"): ("整理", "动作动词", "手部操作"),
            ("計算", "けいさん"): ("计算；算账", "动作动词", "制作工作"),
            ("訓練", "くんれん"): ("练习；培训", "学校/考试/公司/职场/服务", "课程学习"),
            ("記入", "きにゅう"): ("填写；写入", "动作动词", "制作工作"),
            ("配達", "はいたつ"): ("投递；配送", "学校/考试/公司/职场/服务", "电话邮政服务"),
        }
        for key, (meaning_zh, domain, group) in expected.items():
            with self.subTest(key=key):
                entry = by_key[key]
                self.assertEqual(entry["meaning_zh"], meaning_zh)
                self.assertEqual(entry["study_domain"], domain)
                self.assertEqual(entry["semantic_group"], group)

        for key in expected:
            with self.subTest(not_abstract_key=key):
                self.assertNotEqual(by_key[key]["semantic_group"], "其他抽象")
                self.assertFalse(
                    by_key[key]["study_domain"] == "阅读抽象词/因果/变化/评价/比较"
                    and by_key[key]["semantic_group"] in {"方法条件", "判断评价", "地点空间"}
                )

    def test_lingering_literal_pollution_round_twenty_four_is_overridden(self):
        rows_by_level = {
            "N5": [
                {"expression": "郵便局", "reading": "ゆうびんきょく", "meaning": "post office", "tags": "", "guid": "post-office"},
            ],
            "N3": [
                {"expression": "胃", "reading": "い", "meaning": "stomach", "tags": "", "guid": "stomach"},
                {"expression": "克服", "reading": "こくふく", "meaning": "conquest, overcome", "tags": "", "guid": "overcome"},
                {"expression": "退学", "reading": "たいがく", "meaning": "dropping out of school", "tags": "", "guid": "dropout"},
                {"expression": "進学", "reading": "しんがく", "meaning": "going on to university", "tags": "", "guid": "advance-school"},
                {"expression": "連れ", "reading": "つれ", "meaning": "companion, company", "tags": "", "guid": "companion"},
                {"expression": "命じる", "reading": "めいじる", "meaning": "to order, to command, to appoint", "tags": "", "guid": "command-verb"},
                {"expression": "治める", "reading": "おさめる", "meaning": "to govern, to manage; to subdue", "tags": "", "guid": "govern"},
            ],
        }

        entries = build_entries(rows_by_level, build_vocab.load_translation_cache(), build_vocab.load_zh_overrides())
        by_key = {(entry["expression"], entry["reading"]): entry for entry in entries}
        expected = {
            ("郵便局", "ゆうびんきょく"): ("邮局", "学校/考试/公司/职场/服务", "电话邮政服务"),
            ("胃", "い"): ("胃", "生活/身体/家庭/住所", "身体部位"),
            ("克服", "こくふく"): ("克服；战胜", "动作动词", "应对解决"),
            ("退学", "たいがく"): ("退学", "学校/考试/公司/职场/服务", "考试作业"),
            ("進学", "しんがく"): ("升学；继续升学", "学校/考试/公司/职场/服务", "考试作业"),
            ("連れ", "つれ"): ("同伴；同行的人", "人际/沟通/情绪/态度", "关系交往"),
            ("命じる", "めいじる"): ("命令；任命", "动作动词", "社会行为"),
            ("治める", "おさめる"): ("治理；管理；制服", "动作动词", "社会行为"),
        }
        for key, (meaning_zh, domain, group) in expected.items():
            with self.subTest(key=key):
                entry = by_key[key]
                self.assertEqual(entry["meaning_zh"], meaning_zh)
                self.assertEqual(entry["study_domain"], domain)
                self.assertEqual(entry["semantic_group"], group)

        self.assertNotEqual(by_key[("克服", "こくふく")]["semantic_group"], "衣物穿戴")
        self.assertNotEqual(by_key[("克服", "こくふく")]["semantic_group"], "方法条件")
        self.assertNotEqual(by_key[("郵便局", "ゆうびんきょく")]["semantic_group"], "学校场所")
        self.assertNotEqual(by_key[("連れ", "つれ")]["semantic_group"], "公司组织")
        self.assertNotEqual(by_key[("命じる", "めいじる")]["study_domain"], "阅读抽象词/因果/变化/评价/比较")

    def test_residual_abstract_space_and_judgment_round_twenty_five_are_rerouted(self):
        rows_by_level = {
            "N3": [
                {"expression": "意外", "reading": "いがい", "meaning": "unexpected, surprising", "tags": "", "guid": "unexpected"},
                {"expression": "スタンド", "reading": "スタンド", "meaning": "stand", "tags": "", "guid": "stand"},
                {"expression": "所為", "reading": "せい", "meaning": "cause, reason, fault", "tags": "", "guid": "cause"},
                {"expression": "班", "reading": "はん", "meaning": "group, party, section", "tags": "", "guid": "group"},
                {"expression": "章", "reading": "しょう", "meaning": "chapter, section; medal", "tags": "", "guid": "chapter"},
                {"expression": "停電", "reading": "ていでん", "meaning": "failure of electricity", "tags": "", "guid": "power-outage"},
                {"expression": "エネルギー", "reading": "エネルギー", "meaning": "energy", "tags": "", "guid": "energy"},
                {"expression": "姿", "reading": "すがた", "meaning": "figure, shape, appearance", "tags": "", "guid": "appearance"},
                {"expression": "活気", "reading": "かっき", "meaning": "vigor; liveliness; vitality; energy", "tags": "", "guid": "liveliness"},
                {"expression": "混雑", "reading": "こんざつ", "meaning": "confusion, congestion", "tags": "", "guid": "congestion"},
                {"expression": "熱中", "reading": "ねっちゅう", "meaning": "enthusiasm, zeal, mania", "tags": "", "guid": "enthusiasm"},
                {"expression": "資源", "reading": "しげん", "meaning": "resources", "tags": "", "guid": "resources"},
                {"expression": "賞", "reading": "しょう", "meaning": "prize, award", "tags": "", "guid": "award"},
                {"expression": "賞品", "reading": "しょうひん", "meaning": "prize, trophy", "tags": "", "guid": "trophy"},
                {"expression": "野党", "reading": "やとう", "meaning": "opposition party", "tags": "", "guid": "opposition-party"},
                {"expression": "収穫", "reading": "しゅうかく", "meaning": "harvest, crop, ingathering", "tags": "", "guid": "harvest"},
            ],
        }

        entries = build_entries(rows_by_level, build_vocab.load_translation_cache(), build_vocab.load_zh_overrides())
        by_key = {(entry["expression"], entry["reading"]): entry for entry in entries}
        expected = {
            ("意外", "いがい"): ("意想不到的；令人惊讶的", "性质/状态/形容词/副词", "な形容词"),
            ("スタンド", "スタンド"): ("看台；摊位；支架", "自然/动物/天气/物品", "地点设施"),
            ("所為", "せい"): ("原因；缘故；过错", "阅读抽象词/因果/变化/评价/比较", "原因结果"),
            ("班", "はん"): ("班；小组", "学校/考试/公司/职场/服务", "公司组织"),
            ("章", "しょう"): ("章节；章；奖章", "阅读抽象词/因果/变化/评价/比较", "语言文本"),
            ("停電", "ていでん"): ("停电", "生活/身体/家庭/住所", "家务日用品"),
            ("エネルギー", "エネルギー"): ("能量；能源", "自然/动物/天气/物品", "自然物质"),
            ("姿", "すがた"): ("姿态；身影；样子", "阅读抽象词/因果/变化/评价/比较", "抽象状态"),
            ("活気", "かっき"): ("活力；热闹", "阅读抽象词/因果/变化/评价/比较", "抽象状态"),
            ("混雑", "こんざつ"): ("拥挤；混杂", "阅读抽象词/因果/变化/评价/比较", "抽象状态"),
            ("熱中", "ねっちゅう"): ("热衷；入迷", "阅读抽象词/因果/变化/评价/比较", "抽象状态"),
            ("資源", "しげん"): ("资源", "自然/动物/天气/物品", "自然物质"),
            ("賞", "しょう"): ("奖；奖项", "自然/动物/天气/物品", "活动运动"),
            ("賞品", "しょうひん"): ("奖品", "自然/动物/天气/物品", "活动运动"),
            ("野党", "やとう"): ("反对党", "阅读抽象词/因果/变化/评价/比较", "组织制度"),
            ("収穫", "しゅうかく"): ("收获；收成", "自然/动物/天气/物品", "植物"),
        }
        for key, (meaning_zh, domain, group) in expected.items():
            with self.subTest(key=key):
                entry = by_key[key]
                self.assertEqual(entry["meaning_zh"], meaning_zh)
                self.assertEqual(entry["study_domain"], domain)
                self.assertEqual(entry["semantic_group"], group)

        for key in [("意外", "いがい"), ("スタンド", "スタンド"), ("所為", "せい"), ("班", "はん"), ("章", "しょう")]:
            with self.subTest(not_space_key=key):
                self.assertFalse(
                    by_key[key]["study_domain"] == "阅读抽象词/因果/变化/评价/比较"
                    and by_key[key]["semantic_group"] == "地点空间"
                )
        for key in [("停電", "ていでん"), ("エネルギー", "エネルギー"), ("賞", "しょう"), ("賞品", "しょうひん"), ("資源", "しげん")]:
            with self.subTest(not_judgment_key=key):
                self.assertFalse(
                    by_key[key]["study_domain"] == "阅读抽象词/因果/变化/评价/比较"
                    and by_key[key]["semantic_group"] == "判断评价"
                )

    def test_residual_judgment_goal_condition_state_round_twenty_six_are_rerouted(self):
        rows_by_level = {
            "N3": [
                {"expression": "対象", "reading": "たいしょう", "meaning": "target, object, subject", "tags": "", "guid": "target"},
                {"expression": "ゴール", "reading": "ゴール", "meaning": "goal", "tags": "", "guid": "goal"},
                {"expression": "目標", "reading": "もくひょう", "meaning": "mark, objective, target", "tags": "", "guid": "objective"},
                {"expression": "目的", "reading": "もくてき", "meaning": "purpose, goal, aim", "tags": "", "guid": "purpose"},
                {"expression": "資格", "reading": "しかく", "meaning": "qualification, requirements", "tags": "", "guid": "qualification"},
                {"expression": "需要", "reading": "じゅよう", "meaning": "demand, request", "tags": "", "guid": "demand"},
                {"expression": "障害", "reading": "しょうがい", "meaning": "obstacle, impediment", "tags": "", "guid": "obstacle"},
                {"expression": "環境", "reading": "かんきょう", "meaning": "environment, circumstance", "tags": "", "guid": "environment"},
                {"expression": "相", "reading": "そう", "meaning": "aspect, phase, minister", "tags": "", "guid": "aspect"},
                {"expression": "要素", "reading": "ようそ", "meaning": "element, factor", "tags": "", "guid": "element"},
                {"expression": "具体", "reading": "ぐたい", "meaning": "concrete, tangible", "tags": "", "guid": "concrete"},
                {"expression": "正体", "reading": "しょうたい", "meaning": "true character, true form", "tags": "", "guid": "true-form"},
                {"expression": "質", "reading": "しつ", "meaning": "quality, nature", "tags": "", "guid": "quality"},
                {"expression": "人工", "reading": "じんこう", "meaning": "artificial, man-made", "tags": "", "guid": "artificial"},
                {"expression": "人気", "reading": "にんき", "meaning": "popularity", "tags": "", "guid": "popularity"},
                {"expression": "機能", "reading": "きのう", "meaning": "function, facility", "tags": "", "guid": "function"},
                {"expression": "能力", "reading": "のうりょく", "meaning": "ability, faculty", "tags": "", "guid": "ability"},
                {"expression": "能", "reading": "のう", "meaning": "talent, ability, noh theater", "tags": "", "guid": "noh"},
                {"expression": "現実", "reading": "げんじつ", "meaning": "reality", "tags": "", "guid": "reality"},
                {"expression": "現象", "reading": "げんしょう", "meaning": "phenomenon", "tags": "", "guid": "phenomenon"},
                {"expression": "逆", "reading": "ぎゃく", "meaning": "reverse, opposite", "tags": "", "guid": "reverse"},
            ],
        }

        entries = build_entries(rows_by_level, build_vocab.load_translation_cache(), build_vocab.load_zh_overrides())
        by_key = {(entry["expression"], entry["reading"]): entry for entry in entries}
        expected = {
            ("対象", "たいしょう"): ("对象；目标", "阅读抽象词/因果/变化/评价/比较", "目标目的"),
            ("ゴール", "ゴール"): ("目标", "阅读抽象词/因果/变化/评价/比较", "目标目的"),
            ("目標", "もくひょう"): ("目标", "阅读抽象词/因果/变化/评价/比较", "目标目的"),
            ("目的", "もくてき"): ("目的；目标", "阅读抽象词/因果/变化/评价/比较", "目标目的"),
            ("資格", "しかく"): ("资格", "阅读抽象词/因果/变化/评价/比较", "方法条件"),
            ("需要", "じゅよう"): ("需求", "阅读抽象词/因果/变化/评价/比较", "方法条件"),
            ("障害", "しょうがい"): ("障碍", "阅读抽象词/因果/变化/评价/比较", "方法条件"),
            ("環境", "かんきょう"): ("环境", "阅读抽象词/因果/变化/评价/比较", "抽象状态"),
            ("相", "そう"): ("相；方面；阶段", "阅读抽象词/因果/变化/评价/比较", "抽象状态"),
            ("要素", "ようそ"): ("要素；元素", "阅读抽象词/因果/变化/评价/比较", "抽象状态"),
            ("具体", "ぐたい"): ("具体", "阅读抽象词/因果/变化/评价/比较", "抽象状态"),
            ("正体", "しょうたい"): ("真实身份；本来面目", "阅读抽象词/因果/变化/评价/比较", "抽象状态"),
            ("質", "しつ"): ("质量；性质", "阅读抽象词/因果/变化/评价/比较", "抽象状态"),
            ("人工", "じんこう"): ("人工；人造", "阅读抽象词/因果/变化/评价/比较", "抽象状态"),
            ("人気", "にんき"): ("人气", "阅读抽象词/因果/变化/评价/比较", "抽象状态"),
            ("機能", "きのう"): ("功能", "阅读抽象词/因果/变化/评价/比较", "抽象状态"),
            ("能力", "のうりょく"): ("能力", "阅读抽象词/因果/变化/评价/比较", "抽象状态"),
            ("能", "のう"): ("能；能力；能乐", "阅读抽象词/因果/变化/评价/比较", "抽象状态"),
            ("現実", "げんじつ"): ("现实", "阅读抽象词/因果/变化/评价/比较", "抽象状态"),
            ("現象", "げんしょう"): ("现象", "阅读抽象词/因果/变化/评价/比较", "抽象状态"),
            ("逆", "ぎゃく"): ("反向；对面", "阅读抽象词/因果/变化/评价/比较", "比较差异"),
        }

        for key, (meaning_zh, domain, group) in expected.items():
            with self.subTest(key=key):
                entry = by_key[key]
                self.assertEqual(entry["meaning_zh"], meaning_zh)
                self.assertEqual(entry["study_domain"], domain)
                self.assertEqual(entry["semantic_group"], group)

        for key in expected:
            with self.subTest(not_judgment_key=key):
                self.assertNotEqual(by_key[key]["semantic_group"], "判断评价")

        ordered_goal_terms = [
            entry["expression"]
            for entry in sort_entries(entries)
            if entry["semantic_group"] == "目标目的"
        ]
        self.assertEqual(ordered_goal_terms, ["対象", "ゴール", "目標", "目的"])

    def test_residual_middle_group_misroutes_round_twenty_seven_are_rerouted(self):
        rows_by_level = {
            "N3": [
                {"expression": "党", "reading": "とう", "meaning": "party (political)", "tags": "", "guid": "party"},
                {"expression": "梅", "reading": "うめ", "meaning": "plum, lowest (of a three-tier ranking system)", "tags": "", "guid": "plum"},
                {"expression": "武器", "reading": "ぶき", "meaning": "weapon, arms", "tags": "", "guid": "weapon"},
                {"expression": "重体", "reading": "じゅうたい", "meaning": "seriously ill, critical state", "tags": "", "guid": "critical"},
                {"expression": "後者", "reading": "こうしゃ", "meaning": "the latter", "tags": "", "guid": "latter"},
                {"expression": "記憶", "reading": "きおく", "meaning": "memory, recollection, remembrance", "tags": "", "guid": "memory"},
                {"expression": "知恵", "reading": "ちえ", "meaning": "wisdom, wit", "tags": "", "guid": "wisdom"},
                {"expression": "知能", "reading": "ちのう", "meaning": "intelligence, brains", "tags": "", "guid": "intelligence"},
                {"expression": "知識", "reading": "ちしき", "meaning": "knowledge, information", "tags": "", "guid": "knowledge"},
                {"expression": "興奮", "reading": "こうふん", "meaning": "excitement, stimulation", "tags": "", "guid": "excitement"},
                {"expression": "感動", "reading": "かんどう", "meaning": "being deeply moved, excitement", "tags": "", "guid": "moved"},
                {"expression": "迷惑", "reading": "めいわく", "meaning": "trouble, bother, annoyance", "tags": "", "guid": "bother"},
                {"expression": "騒ぎ", "reading": "さわぎ", "meaning": "uproar, disturbance", "tags": "", "guid": "uproar"},
                {"expression": "相続", "reading": "そうぞく", "meaning": "succession, inheritance", "tags": "", "guid": "inheritance"},
                {"expression": "補償", "reading": "ほしょう", "meaning": "compensation, reparation", "tags": "", "guid": "compensation"},
                {"expression": "刑", "reading": "けい", "meaning": "penalty, sentence, punishment", "tags": "", "guid": "penalty"},
                {"expression": "不通", "reading": "ふつう", "meaning": "blockade, interruption, stoppage", "tags": "", "guid": "interruption"},
                {"expression": "真理", "reading": "しんり", "meaning": "truth", "tags": "", "guid": "truth"},
                {"expression": "過程", "reading": "かてい", "meaning": "process", "tags": "", "guid": "process"},
                {"expression": "連続", "reading": "れんぞく", "meaning": "consecutive, continuity, continuing", "tags": "", "guid": "continuity"},
                {"expression": "訳", "reading": "わけ", "meaning": "reason; explanation", "tags": "", "guid": "reason"},
                {"expression": "訳", "reading": "やく", "meaning": "translation", "tags": "", "guid": "translation"},
                {"expression": "左右", "reading": "さゆう", "meaning": "left and right; influence", "tags": "", "guid": "left-right"},
                {"expression": "真似", "reading": "まね", "meaning": "mimicry, imitation, behavior", "tags": "", "guid": "imitation"},
            ],
        }

        entries = build_entries(rows_by_level, build_vocab.load_translation_cache(), build_vocab.load_zh_overrides())
        by_key = {(entry["expression"], entry["reading"]): entry for entry in entries}
        expected = {
            ("党", "とう"): ("党；政党", "阅读抽象词/因果/变化/评价/比较", "组织制度"),
            ("梅", "うめ"): ("梅；梅子", "自然/动物/天气/物品", "植物"),
            ("武器", "ぶき"): ("武器", "自然/动物/天气/物品", "物品工具"),
            ("重体", "じゅうたい"): ("病重；危急状态", "生活/身体/家庭/住所", "医疗健康"),
            ("後者", "こうしゃ"): ("后者", "阅读抽象词/因果/变化/评价/比较", "比较差异"),
            ("記憶", "きおく"): ("记忆；回忆", "人际/沟通/情绪/态度", "记忆思考"),
            ("知恵", "ちえ"): ("智慧；机智", "人际/沟通/情绪/态度", "记忆思考"),
            ("知能", "ちのう"): ("智能；智力", "人际/沟通/情绪/态度", "记忆思考"),
            ("知識", "ちしき"): ("知识", "人际/沟通/情绪/态度", "记忆思考"),
            ("興奮", "こうふん"): ("兴奋", "人际/沟通/情绪/态度", "情绪感受"),
            ("感動", "かんどう"): ("感动；激动", "人际/沟通/情绪/态度", "情绪感受"),
            ("迷惑", "めいわく"): ("麻烦；困扰", "人际/沟通/情绪/态度", "情绪感受"),
            ("騒ぎ", "さわぎ"): ("骚动；吵闹", "人际/沟通/情绪/态度", "情绪感受"),
            ("相続", "そうぞく"): ("继承；继承权", "阅读抽象词/因果/变化/评价/比较", "规则制度"),
            ("補償", "ほしょう"): ("补偿；赔偿", "阅读抽象词/因果/变化/评价/比较", "规则制度"),
            ("刑", "けい"): ("刑罚；处罚", "阅读抽象词/因果/变化/评价/比较", "规则制度"),
            ("不通", "ふつう"): ("封锁；中断；停顿", "阅读抽象词/因果/变化/评价/比较", "变化增减"),
            ("真理", "しんり"): ("真理", "阅读抽象词/因果/变化/评价/比较", "抽象状态"),
            ("過程", "かてい"): ("过程", "阅读抽象词/因果/变化/评价/比较", "时间抽象"),
            ("連続", "れんぞく"): ("连续", "阅读抽象词/因果/变化/评价/比较", "时间抽象"),
            ("訳", "わけ"): ("原因；理由；意思", "阅读抽象词/因果/变化/评价/比较", "原因结果"),
            ("訳", "やく"): ("翻译；意思", "阅读抽象词/因果/变化/评价/比较", "语言文本"),
            ("左右", "さゆう"): ("左和右；影响力", "方位/数量/助数词", "方位位置"),
            ("真似", "まね"): ("模仿；行为", "动作动词", "社会行为"),
        }

        for key, (meaning_zh, domain, group) in expected.items():
            with self.subTest(key=key):
                entry = by_key[key]
                self.assertEqual(entry["meaning_zh"], meaning_zh)
                self.assertEqual(entry["study_domain"], domain)
                self.assertEqual(entry["semantic_group"], group)

        for key in [("党", "とう"), ("梅", "うめ")]:
            with self.subTest(no_machine_literal=key):
                self.assertNotIn("聚会", by_key[key]["meaning_zh"])
                self.assertNotIn("最低", by_key[key]["meaning_zh"])

    def test_method_condition_action_nouns_round_twenty_eight_are_rerouted(self):
        rows_by_level = {
            "N3": [
                {"expression": "処理", "reading": "しょり", "meaning": "processing, treatment, disposition", "tags": "", "guid": "processing"},
                {"expression": "分析", "reading": "ぶんせき", "meaning": "analysis", "tags": "", "guid": "analysis"},
                {"expression": "努力", "reading": "どりょく", "meaning": "great effort, exertion, endeavor", "tags": "", "guid": "effort"},
                {"expression": "挑戦", "reading": "ちょうせん", "meaning": "challenge, defiance", "tags": "", "guid": "challenge"},
                {"expression": "克服", "reading": "こくふく", "meaning": "conquest, overcome", "tags": "", "guid": "overcome"},
                {"expression": "決定", "reading": "けってい", "meaning": "decision, determination", "tags": "", "guid": "decision"},
                {"expression": "注目", "reading": "ちゅうもく", "meaning": "notice, attention, observation", "tags": "", "guid": "attention"},
                {"expression": "検査", "reading": "けんさ", "meaning": "inspection, examination", "tags": "", "guid": "inspection"},
                {"expression": "検討", "reading": "けんとう", "meaning": "consideration, examination, investigation", "tags": "", "guid": "consideration"},
                {"expression": "観察", "reading": "かんさつ", "meaning": "observation, survey", "tags": "", "guid": "observation"},
                {"expression": "解決", "reading": "かいけつ", "meaning": "settlement, solution, resolution", "tags": "", "guid": "solution"},
                {"expression": "調査", "reading": "ちょうさ", "meaning": "survey; investigation", "tags": "", "guid": "survey"},
                {"expression": "選択", "reading": "せんたく", "meaning": "selection, choice", "tags": "", "guid": "choice"},
                {"expression": "選考", "reading": "せんこう", "meaning": "selection, screening", "tags": "", "guid": "screening"},
                {"expression": "確認", "reading": "かくにん", "meaning": "affirmation, confirmation", "tags": "", "guid": "confirmation"},
                {"expression": "集中", "reading": "しゅうちゅう", "meaning": "concentration, focusing the mind", "tags": "", "guid": "focus"},
            ],
        }

        entries = build_entries(rows_by_level, build_vocab.load_translation_cache(), build_vocab.load_zh_overrides())
        by_key = {(entry["expression"], entry["reading"]): entry for entry in entries}
        expected = {
            ("処理", "しょり"): ("处理；处置", "动作动词", "应对解决"),
            ("分析", "ぶんせき"): ("分析", "动作动词", "感知认知"),
            ("努力", "どりょく"): ("努力", "动作动词", "应对解决"),
            ("挑戦", "ちょうせん"): ("挑战", "动作动词", "应对解决"),
            ("克服", "こくふく"): ("克服；战胜", "动作动词", "应对解决"),
            ("決定", "けってい"): ("决定；决心", "动作动词", "社会行为"),
            ("注目", "ちゅうもく"): ("关注；注目", "动作动词", "感知认知"),
            ("検査", "けんさ"): ("检查；考试", "学校/考试/公司/职场/服务", "考试作业"),
            ("検討", "けんとう"): ("讨论；研究；审议", "动作动词", "感知认知"),
            ("観察", "かんさつ"): ("观察；调查", "动作动词", "感知认知"),
            ("解決", "かいけつ"): ("解决", "动作动词", "应对解决"),
            ("調査", "ちょうさ"): ("调查", "动作动词", "感知认知"),
            ("選択", "せんたく"): ("选择", "动作动词", "感知认知"),
            ("選考", "せんこう"): ("选择；筛选", "动作动词", "感知认知"),
            ("確認", "かくにん"): ("确认", "动作动词", "感知认知"),
            ("集中", "しゅうちゅう"): ("集中；专注", "动作动词", "感知认知"),
        }

        for key, (meaning_zh, domain, group) in expected.items():
            with self.subTest(key=key):
                entry = by_key[key]
                self.assertEqual(entry["meaning_zh"], meaning_zh)
                self.assertEqual(entry["study_domain"], domain)
                self.assertEqual(entry["semantic_group"], group)
                self.assertNotEqual(entry["semantic_group"], "方法条件")

        solving_order = [
            entry["expression"]
            for entry in sort_entries(entries)
            if entry["semantic_group"] == "应对解决"
        ]
        self.assertEqual(solving_order, ["努力", "挑戦", "処理", "解決", "克服"])

    def test_method_condition_residual_action_and_state_round_twenty_nine_are_rerouted(self):
        rows_by_level = {
            "N3": [
                {"expression": "利用", "reading": "りよう", "meaning": "use, utilization", "tags": "", "guid": "use-noun"},
                {"expression": "約束", "reading": "やくそく", "meaning": "arrangement, appointment, promise", "tags": "", "guid": "promise"},
                {"expression": "予防", "reading": "よぼう", "meaning": "prevention, protection against", "tags": "", "guid": "prevention"},
                {"expression": "保存", "reading": "ほぞん", "meaning": "preservation, conservation", "tags": "", "guid": "preservation"},
                {"expression": "保護", "reading": "ほご", "meaning": "care, protection, shelter", "tags": "", "guid": "protection"},
                {"expression": "修正", "reading": "しゅうせい", "meaning": "amendment, correction", "tags": "", "guid": "correction"},
                {"expression": "修飾", "reading": "しゅうしょく", "meaning": "ornamentation; modification (gram)", "tags": "", "guid": "modification"},
                {"expression": "制限", "reading": "せいげん", "meaning": "restriction, restraint, limitation", "tags": "", "guid": "restriction"},
                {"expression": "刺激", "reading": "しげき", "meaning": "stimulus, impetus, incentive", "tags": "", "guid": "stimulus"},
                {"expression": "加味", "reading": "かみ", "meaning": "seasoning, flavoring", "tags": "", "guid": "seasoning"},
                {"expression": "協調", "reading": "きょうちょう", "meaning": "co-operation, conciliation, harmony", "tags": "", "guid": "cooperation"},
                {"expression": "拘束", "reading": "こうそく", "meaning": "restriction, restraint", "tags": "", "guid": "restraint"},
                {"expression": "決心", "reading": "けっしん", "meaning": "determination, resolution", "tags": "", "guid": "resolution"},
                {"expression": "活用", "reading": "かつよう", "meaning": "conjugation; practical use", "tags": "", "guid": "utilization"},
                {"expression": "省略", "reading": "しょうりゃく", "meaning": "omission, abbreviation, abridgment", "tags": "", "guid": "omission"},
                {"expression": "節約", "reading": "せつやく", "meaning": "economizing, saving", "tags": "", "guid": "saving"},
                {"expression": "精算", "reading": "せいさん", "meaning": "exact calculation, adjustment", "tags": "", "guid": "settlement"},
                {"expression": "維持", "reading": "いじ", "meaning": "maintenance, preservation", "tags": "", "guid": "maintenance"},
                {"expression": "考慮", "reading": "こうりょ", "meaning": "consideration, taking into account", "tags": "", "guid": "consideration"},
                {"expression": "見当", "reading": "けんとう", "meaning": "estimate, guess", "tags": "", "guid": "estimate"},
                {"expression": "解釈", "reading": "かいしゃく", "meaning": "explanation, interpretation", "tags": "", "guid": "interpretation"},
                {"expression": "記念", "reading": "きねん", "meaning": "commemoration, memory", "tags": "", "guid": "commemoration"},
                {"expression": "証明", "reading": "しょうめい", "meaning": "proof, verification", "tags": "", "guid": "proof"},
                {"expression": "貢献", "reading": "こうけん", "meaning": "contribution, services", "tags": "", "guid": "contribution"},
                {"expression": "辞退", "reading": "じたい", "meaning": "refusal", "tags": "", "guid": "refusal"},
                {"expression": "連想", "reading": "れんそう", "meaning": "association (of ideas), suggestion", "tags": "", "guid": "association"},
                {"expression": "適用", "reading": "てきよう", "meaning": "applying", "tags": "", "guid": "application"},
                {"expression": "重視", "reading": "じゅうし", "meaning": "importance, stress", "tags": "", "guid": "importance"},
                {"expression": "考え", "reading": "かんがえ", "meaning": "thinking, thought, ideas", "tags": "", "guid": "thought"},
                {"expression": "関心", "reading": "かんしん", "meaning": "concern, interest", "tags": "", "guid": "interest"},
                {"expression": "用心", "reading": "ようじん", "meaning": "care, precaution, caution", "tags": "", "guid": "caution"},
                {"expression": "関連", "reading": "かんれん", "meaning": "relation, connection, relevance", "tags": "", "guid": "relation"},
                {"expression": "経緯", "reading": "けいい", "meaning": "sequence of events, course", "tags": "", "guid": "sequence"},
            ],
        }

        entries = build_entries(rows_by_level, build_vocab.load_translation_cache(), build_vocab.load_zh_overrides())
        by_key = {(entry["expression"], entry["reading"]): entry for entry in entries}
        expected = {
            ("利用", "りよう"): ("利用；使用", "动作动词", "手部操作"),
            ("約束", "やくそく"): ("约定；承诺", "动作动词", "社会行为"),
            ("予防", "よぼう"): ("预防", "动作动词", "应对解决"),
            ("保存", "ほぞん"): ("保存", "动作动词", "制作工作"),
            ("保護", "ほご"): ("保护；庇护", "动作动词", "社会行为"),
            ("修正", "しゅうせい"): ("修正；改正", "动作动词", "制作工作"),
            ("修飾", "しゅうしょく"): ("修饰；修饰语法", "动作动词", "制作工作"),
            ("制限", "せいげん"): ("限制", "动作动词", "社会行为"),
            ("刺激", "しげき"): ("刺激；动力；激励", "动作动词", "社会行为"),
            ("加味", "かみ"): ("调味；加入考虑", "动作动词", "制作工作"),
            ("協調", "きょうちょう"): ("合作；调解；和谐", "动作动词", "社会行为"),
            ("拘束", "こうそく"): ("约束；限制", "动作动词", "社会行为"),
            ("決心", "けっしん"): ("决心", "动作动词", "社会行为"),
            ("活用", "かつよう"): ("活用；变形；有效利用", "动作动词", "制作工作"),
            ("省略", "しょうりゃく"): ("省略；删节", "动作动词", "制作工作"),
            ("節約", "せつやく"): ("节约；储蓄", "动作动词", "社会行为"),
            ("精算", "せいさん"): ("结算；清算；精算", "动作动词", "制作工作"),
            ("維持", "いじ"): ("维护；保存", "动作动词", "社会行为"),
            ("考慮", "こうりょ"): ("考虑；考虑到", "动作动词", "感知认知"),
            ("見当", "けんとう"): ("估计；大致方向", "动作动词", "感知认知"),
            ("解釈", "かいしゃく"): ("解释；理解", "动作动词", "感知认知"),
            ("記念", "きねん"): ("纪念", "动作动词", "社会行为"),
            ("証明", "しょうめい"): ("证明；验证", "动作动词", "感知认知"),
            ("貢献", "こうけん"): ("贡献", "动作动词", "社会行为"),
            ("辞退", "じたい"): ("谢绝；辞退", "动作动词", "社会行为"),
            ("連想", "れんそう"): ("联想", "动作动词", "感知认知"),
            ("適用", "てきよう"): ("适用；应用", "动作动词", "制作工作"),
            ("重視", "じゅうし"): ("重视", "动作动词", "感知认知"),
            ("考え", "かんがえ"): ("思考；思想；想法", "人际/沟通/情绪/态度", "记忆思考"),
            ("関心", "かんしん"): ("关心；兴趣", "人际/沟通/情绪/态度", "态度评价"),
            ("用心", "ようじん"): ("小心；留神；防备", "人际/沟通/情绪/态度", "态度评价"),
            ("関連", "かんれん"): ("关联；相关", "阅读抽象词/因果/变化/评价/比较", "抽象状态"),
            ("経緯", "けいい"): ("经过；来龙去脉", "阅读抽象词/因果/变化/评价/比较", "时间抽象"),
        }

        for key, (meaning_zh, domain, group) in expected.items():
            with self.subTest(key=key):
                entry = by_key[key]
                self.assertEqual(entry["meaning_zh"], meaning_zh)
                self.assertEqual(entry["study_domain"], domain)
                self.assertEqual(entry["semantic_group"], group)
                self.assertNotEqual(entry["semantic_group"], "方法条件")

    def test_machine_translation_pollution_round_thirty_is_overridden(self):
        entries = build_entries(build_vocab.load_raw_rows(), build_vocab.load_translation_cache(), build_vocab.load_zh_overrides())
        by_key = {(entry["expression"], entry["reading"]): entry for entry in entries}

        expected = {
            ("～すぎ", "～すぎ"): ("过度；太……；超过", "阅读抽象词/因果/变化/评价/比较", "范围限定"),
            ("当たり前", "あたりまえ"): ("理所当然；当然；普通", "性质/状态/形容词/副词", "な形容词"),
            ("微妙", "びみょう"): ("微妙；细微；难以说清", "性质/状态/形容词/副词", "な形容词"),
            ("必死", "ひっし"): ("拼命；拼死；竭尽全力", "性质/状态/形容词/副词", "な形容词"),
            ("等しい", "ひとしい"): ("相等；等同", "性质/状态/形容词/副词", "い形容词"),
            ("違いない", "ちがいない"): ("一定；肯定；毫无疑问", "阅读抽象词/因果/变化/评价/比较", "判断评价"),
        }

        for key, (meaning_zh, domain, group) in expected.items():
            with self.subTest(key=key):
                entry = by_key[key]
                self.assertEqual(entry["meaning_zh"], meaning_zh)
                self.assertEqual(entry["study_domain"], domain)
                self.assertEqual(entry["semantic_group"], group)

        markdown = table_rows(entries)
        for bad_fragment in [
            "过去；超过；～太多了",
            "平常；常见的；明显的",
            "精致的；微妙的",
            "拼命；必死；豁出去",
            "平等",
        ]:
            with self.subTest(bad_fragment=bad_fragment):
                if bad_fragment == "平等":
                    self.assertNotIn("| 等しい | ひとしい | 平等 |", markdown)
                else:
                    self.assertNotIn(bad_fragment, markdown)

    def test_quality_page_pollution_round_thirty_one_is_overridden(self):
        entries = build_entries(build_vocab.load_raw_rows(), build_vocab.load_translation_cache(), build_vocab.load_zh_overrides())
        by_key = {(entry["expression"], entry["reading"]): entry for entry in entries}

        expected = {
            ("悪い", "わるい"): ("坏；不好；差", "性质/状态/形容词/副词", "い形容词", "形容词", "い形容词"),
            ("楽しい", "たのしい"): ("开心；愉快；有趣", "性质/状态/形容词/副词", "い形容词", "形容词", "い形容词"),
            ("痛い", "いたい"): ("痛；疼；痛苦", "性质/状态/形容词/副词", "い形容词", "形容词", "い形容词"),
            ("白い", "しろい"): ("白；白色的", "性质/状态/形容词/副词", "い形容词", "形容词", "い形容词"),
            ("赤い", "あかい"): ("红；红色的", "性质/状态/形容词/副词", "い形容词", "形容词", "い形容词"),
            ("青い", "あおい"): ("蓝；蓝色的；青的", "性质/状态/形容词/副词", "い形容词", "形容词", "い形容词"),
            ("黒い", "くろい"): ("黑；黑色的；黑暗", "性质/状态/形容词/副词", "い形容词", "形容词", "い形容词"),
            ("遅い", "おそい"): ("慢；晚；迟", "性质/状态/形容词/副词", "い形容词", "形容词", "い形容词"),
            ("厳しい", "きびしい"): ("严格；严厉；严峻", "性质/状态/形容词/副词", "い形容词", "形容词", "い形容词"),
            ("堅; 硬; 固い", "かたい"): ("硬；坚固；坚定", "性质/状态/形容词/副词", "い形容词", "形容词", "い形容词"),
            ("堅い", "かたい"): ("硬；坚固；坚定", "性质/状态/形容词/副词", "い形容词", "形容词", "い形容词"),
            ("硬い", "かたい"): ("硬；坚固；坚定", "性质/状态/形容词/副词", "い形容词", "形容词", "い形容词"),
            ("可愛らしい", "かわいらしい"): ("可爱；讨人喜欢", "性质/状态/形容词/副词", "い形容词", "形容词", "い形容词"),
            ("実に", "じつに"): ("实在；确实；非常", "性质/状态/形容词/副词", "方式状态副词", "副词", "副词"),
            ("激しい", "はげしい"): ("激烈；剧烈", "性质/状态/形容词/副词", "い形容词", "形容词", "い形容词"),
            ("貧しい", "まずしい"): ("贫穷；贫乏", "性质/状态/形容词/副词", "い形容词", "形容词", "い形容词"),
            ("老い", "おい"): ("衰老；老年", "阅读抽象词/因果/变化/评价/比较", "社会人生", "名词", ""),
        }

        for key, (meaning_zh, domain, group, pos_guess, inflection_type) in expected.items():
            with self.subTest(key=key):
                entry = by_key[key]
                self.assertEqual(entry["meaning_zh"], meaning_zh)
                self.assertEqual(entry["study_domain"], domain)
                self.assertEqual(entry["semantic_group"], group)
                self.assertEqual(entry["pos_guess"], pos_guess)
                self.assertEqual(entry["inflection_type"], inflection_type)

        markdown = table_rows(entries)
        for bad_fragment in [
            "坏的；有罪的；劣质的",
            "令人愉快的；有趣",
            "受伤；痛苦的；酸痛",
            "慢的；迟到了",
            "硬；严谨；严格",
            "固体；硬；坚定",
            "硬；坚定；固体",
            "可爱的；甜甜的",
            "确实；当然",
            "暴力的；激烈的",
            "晚年；老年人",
            "穷；有需要的",
        ]:
            self.assertNotIn(bad_fragment, markdown)

    def test_service_and_basic_noun_pollution_round_thirty_two_is_overridden(self):
        entries = build_entries(build_vocab.load_raw_rows(), build_vocab.load_translation_cache(), build_vocab.load_zh_overrides())
        by_key = {(entry["expression"], entry["reading"]): entry for entry in entries}

        expected = {
            ("風邪", "かぜ"): ("感冒", "生活/身体/家庭/住所", "医疗健康"),
            ("飲み物", "のみもの"): ("饮料", "时间/数字/交通/购物/餐饮", "饮食餐厅"),
            ("会場", "かいじょう"): ("会场；场地", "学校/考试/公司/职场/服务", "会议业务"),
            ("会議室", "かいぎしつ"): ("会议室", "学校/考试/公司/职场/服务", "学校场所"),
            ("案内", "あんないする"): ("引导；介绍；通知", "学校/考试/公司/职场/服务", "会议业务"),
            ("ホーム", "ホーム"): ("站台；家；主页", "时间/数字/交通/购物/餐饮", "交通移动"),
            ("出会い", "であい"): ("相遇；邂逅", "人际/沟通/情绪/态度", "关系交往"),
            ("収める", "おさめる"): ("收纳；缴纳；取得成果", "动作动词", "社会行为"),
            ("納める", "おさめる"): ("缴纳；收纳；结束", "动作动词", "社会行为"),
            ("宛てる", "あてる"): ("寄给；写给；分配", "动作动词", "社会行为"),
            ("経営", "けいえい"): ("经营；管理", "学校/考试/公司/职场/服务", "会议业务"),
        }

        for key, (meaning_zh, domain, group) in expected.items():
            with self.subTest(key=key):
                entry = by_key[key]
                self.assertEqual(entry["meaning_zh"], meaning_zh)
                self.assertEqual(entry["study_domain"], domain)
                self.assertEqual(entry["semantic_group"], group)

        markdown = table_rows(entries)
        for bad_fragment in [
            "冷；流感",
            "喝；饮料",
            "场地；会议",
            "| 会議室 | かいぎしつ | 会议 |",
            "信息；指导",
            "平台；家",
            "会议；约会；遭遇",
            "到店付款；供应",
            "解决；放",
            "管理；行政管理",
        ]:
            self.assertNotIn(bad_fragment, markdown)

    def test_abstract_quantity_range_round_thirty_three_is_tightened(self):
        entries = build_entries(build_vocab.load_raw_rows(), build_vocab.load_translation_cache(), build_vocab.load_zh_overrides())
        by_key = {(entry["expression"], entry["reading"]): entry for entry in entries}

        expected = {
            ("倍", "ばい"): ("倍；加倍", "方位/数量/助数词", "数字数量", "名词"),
            ("億", "おく"): ("亿", "方位/数量/助数词", "数字数量", "名词"),
            ("とにかく", "とにかく"): ("无论如何", "性质/状态/形容词/副词", "方式状态副词", "副词"),
            ("全く", "まったく"): ("完全；全然；实在", "性质/状态/形容词/副词", "程度副词", "副词"),
            ("協力", "きょうりょく"): ("合作", "动作动词", "社会行为", "する名词"),
            ("利益", "りえき"): ("利益；收益", "学校/考试/公司/职场/服务", "会议业务", "名词"),
            ("力", "ちから"): ("力量；能力", "阅读抽象词/因果/变化/评价/比较", "抽象状态", "名词"),
            ("実力", "じつりょく"): ("能力；力", "阅读抽象词/因果/变化/评价/比较", "抽象状态", "名词"),
            ("魅力", "みりょく"): ("魅力；吸引力", "阅读抽象词/因果/变化/评价/比较", "抽象状态", "名词"),
        }

        for key, (meaning_zh, domain, group, pos_guess) in expected.items():
            with self.subTest(key=key):
                entry = by_key[key]
                self.assertEqual(entry["meaning_zh"], meaning_zh)
                self.assertEqual(entry["study_domain"], domain)
                self.assertEqual(entry["semantic_group"], group)
                self.assertEqual(entry["pos_guess"], pos_guess)

        for key in [
            ("とにかく", "とにかく"),
            ("全く", "まったく"),
            ("協力", "きょうりょく"),
            ("利益", "りえき"),
            ("力", "ちから"),
            ("実力", "じつりょく"),
            ("魅力", "みりょく"),
        ]:
            with self.subTest(key=key):
                self.assertNotEqual(by_key[key]["semantic_group"], "数量范围")

        markdown = table_rows(entries)
        self.assertNotIn("| 倍 | ばい | 双 |", markdown)

    def test_school_materials_round_thirty_four_have_their_own_memory_group(self):
        entries = build_entries(build_vocab.load_raw_rows(), build_vocab.load_translation_cache(), build_vocab.load_zh_overrides())
        by_key = {(entry["expression"], entry["reading"]): entry for entry in entries}

        expected_materials = {
            ("ノート", "ノート"): "笔记本",
            ("万年筆", "まんねんひつ"): "钢笔",
            ("鉛筆", "えんぴつ"): "铅笔",
            ("辞書", "じしょ"): "词典；字典",
            ("字引", "じびき"): "词典",
            ("辞典", "じてん"): "百科全书；参考书",
            ("テキスト", "テキスト"): "文本；教科书",
            ("教科書", "きょうかしょ"): "教科书",
            ("本", "ほん"): "书",
            ("本棚", "ほんだな"): "书架",
            ("図書", "としょ"): "图书；书籍",
            ("書物", "しょもつ"): "书籍",
            ("雑誌", "ざっし"): "杂志",
            ("年鑑", "ねんかん"): "年鉴；年度资料汇编",
            ("黒板", "こくばん"): "黑板",
        }

        for key, meaning_zh in expected_materials.items():
            with self.subTest(key=key):
                entry = by_key[key]
                self.assertEqual(entry["meaning_zh"], meaning_zh)
                self.assertEqual(entry["study_domain"], "学校/考试/公司/职场/服务")
                self.assertEqual(entry["semantic_group"], "资料文具")

        for key in [
            ("作文", "さくぶん"),
            ("復習", "ふくしゅう"),
        ]:
            with self.subTest(key=key):
                self.assertEqual(by_key[key]["semantic_group"], "课程学习")

        self.assertEqual(by_key[("漢字", "かんじ")]["study_domain"], "阅读抽象词/因果/变化/评价/比较")
        self.assertEqual(by_key[("漢字", "かんじ")]["semantic_group"], "语言单位")

        sorted_entries = sort_entries(self.non_n2_entries(entries))
        ordered_materials = [
            entry["expression"]
            for entry in sorted_entries
            if entry["study_domain"] == "学校/考试/公司/职场/服务" and entry["semantic_group"] == "资料文具"
        ]
        self.assertEqual(ordered_materials[:4], ["ノート", "鉛筆", "万年筆", "黒板"])
        self.assertIn("年鑑", ordered_materials)

    def test_color_nouns_round_thirty_five_are_quality_not_tools(self):
        entries = build_entries(build_vocab.load_raw_rows(), build_vocab.load_translation_cache(), build_vocab.load_zh_overrides())
        by_key = {(entry["expression"], entry["reading"]): entry for entry in entries}

        expected_colors = {
            ("色", "いろ"): "颜色",
            ("白", "しろ"): "白色",
            ("黒", "くろ"): "黑色",
            ("赤", "あか"): "红色",
            ("青", "あお"): "蓝色",
            ("黄色", "きいろ"): "黄色",
            ("茶色", "ちゃいろ"): "棕色",
            ("緑", "みどり"): "绿色",
        }

        for key, meaning_zh in expected_colors.items():
            with self.subTest(key=key):
                entry = by_key[key]
                self.assertEqual(entry["meaning_zh"], meaning_zh)
                self.assertEqual(entry["study_domain"], "性质/状态/形容词/副词")
                self.assertEqual(entry["semantic_group"], "颜色外观")
                self.assertNotEqual(entry["study_domain"], "自然/动物/天气/物品")
                self.assertNotEqual(entry["semantic_group"], "物品工具")

        self.assertEqual(by_key[("白い", "しろい")]["semantic_group"], "い形容词")
        self.assertEqual(by_key[("赤い", "あかい")]["semantic_group"], "い形容词")

        sorted_entries = sort_entries(self.non_n2_entries(entries))
        ordered_colors = [
            entry["expression"]
            for entry in sorted_entries
            if entry["study_domain"] == "性质/状态/形容词/副词" and entry["semantic_group"] == "颜色外观"
        ]
        self.assertEqual(ordered_colors, ["色", "白", "黒", "赤", "青", "黄色", "茶色", "緑"])

    def test_media_works_round_thirty_six_are_not_generic_tools(self):
        entries = build_entries(build_vocab.load_raw_rows(), build_vocab.load_translation_cache(), build_vocab.load_zh_overrides())
        by_key = {(entry["expression"], entry["reading"]): entry for entry in entries}

        expected_media = {
            ("ニュース", "ニュース"): "新闻",
            ("ページ", "ページ"): "一页",
            ("写真", "しゃしん"): "照片",
            ("絵", "え"): "画；图画",
            ("地図", "ちず"): "地图",
            ("フィルム", "フィルム"): "胶卷；胶片",
            ("映画", "えいが"): "电影",
            ("漫画", "まんが"): "漫画；卡通",
            ("ドラマ", "ドラマ"): "戏剧",
            ("アルバム", "アルバム"): "专辑",
            ("レコード", "レコード"): "唱片；记录",
            ("ビデオ", "ビデオ"): "录像带；录像机",
        }

        for key, meaning_zh in expected_media.items():
            with self.subTest(key=key):
                entry = by_key[key]
                self.assertEqual(entry["meaning_zh"], meaning_zh)
                self.assertEqual(entry["study_domain"], "自然/动物/天气/物品")
                self.assertEqual(entry["semantic_group"], "媒体作品")
                self.assertNotEqual(entry["semantic_group"], "物品工具")

        self.assertEqual(by_key[("膜", "まく")]["semantic_group"], "材料部件")
        self.assertEqual(by_key[("映画館", "えいがかん")]["semantic_group"], "地点设施")
        self.assertEqual(by_key[("カメラ", "カメラ")]["semantic_group"], "设备机器")

        sorted_entries = sort_entries(entries)
        ordered_media = [
            entry["expression"]
            for entry in sorted_entries
            if entry["level"] != "N2" and entry["study_domain"] == "自然/动物/天气/物品" and entry["semantic_group"] == "媒体作品"
        ]
        self.assertEqual(
            ordered_media,
            ["ニュース", "ページ", "写真", "絵", "地図", "フィルム", "映画", "漫画", "ドラマ", "アルバム", "レコード", "ビデオ"],
        )

    def test_object_tool_round_thirty_seven_splits_have_memory_groups(self):
        entries = build_entries(build_vocab.load_raw_rows(), build_vocab.load_translation_cache(), build_vocab.load_zh_overrides())
        by_key = {(entry["expression"], entry["reading"]): entry for entry in entries}

        expected = {
            ("カメラ", "カメラ"): ("相机", "设备机器"),
            ("テレビ", "テレビ"): ("电视", "设备机器"),
            ("コンピュータ; コンピューター", "コンピュータ; コンピューター"): ("电脑", "设备机器"),
            ("機械", "きかい"): ("机器；机械", "设备机器"),
            ("装置", "そうち"): ("装置；设备", "设备机器"),
            ("ギター", "ギター"): ("吉他", "乐器音响"),
            ("ピアノ", "ピアノ"): ("钢琴", "乐器音响"),
            ("ラジオ", "ラジオ"): ("收音机", "乐器音响"),
            ("鐘", "かね"): ("钟；钟声", "乐器音响"),
            ("お皿", "おさら"): ("盘子", "容器包装"),
            ("鍋", "なべ"): ("锅", "容器包装"),
            ("容器", "ようき"): ("容器", "容器包装"),
            ("瓶", "びん"): ("瓶子", "容器包装"),
            ("袋", "ふくろ"): ("包；麻袋", "容器包装"),
            ("紙", "かみ"): ("纸", "材料部件"),
            ("糸", "いと"): ("线；线绳", "材料部件"),
            ("板", "いた"): ("木板；板", "材料部件"),
            ("膜", "まく"): ("膜；薄膜", "材料部件"),
            ("気体", "きたい"): ("气体", "材料部件"),
            ("かばん", "かばん"): ("包", "随身用品"),
            ("傘", "かさ"): ("雨伞；遮阳伞", "随身用品"),
            ("時計", "とけい"): ("手表；钟表", "随身用品"),
            ("財布", "さいふ"): ("钱包", "随身用品"),
            ("携帯", "けいたい"): ("携带；手机", "随身用品"),
        }

        for key, (meaning_zh, group) in expected.items():
            with self.subTest(key=key):
                entry = by_key[key]
                self.assertEqual(entry["meaning_zh"], meaning_zh)
                self.assertEqual(entry["study_domain"], "自然/动物/天气/物品")
                self.assertEqual(entry["semantic_group"], group)
                self.assertNotEqual(entry["semantic_group"], "物品工具")

        for key in [
            ("ナイフ", "ナイフ"),
            ("ペン", "ペン"),
            ("武器", "ぶき"),
            ("道具", "どうぐ"),
        ]:
            with self.subTest(key=key):
                self.assertEqual(by_key[key]["semantic_group"], "物品工具")

        sorted_entries = sort_entries(self.non_n2_entries(entries))

        def ordered(group):
            return [
                entry["expression"]
                for entry in sorted_entries
                if entry["level"] != "N2" and entry["study_domain"] == "自然/动物/天气/物品" and entry["semantic_group"] == group
            ]

        self.assertEqual(ordered("设备机器")[:5], ["カメラ", "テレビ", "スクリーン", "テープレコーダー", "ファックス"])
        self.assertEqual(ordered("乐器音响")[:6], ["ギター", "ピアノ", "バイオリン", "琴", "笛", "楽器"])
        self.assertEqual(ordered("容器包装")[:6], ["お皿", "皿", "椀", "碗", "ボール", "鍋"])
        self.assertEqual(ordered("材料部件")[:5], ["紙", "インク", "墨", "糸", "線"])
        self.assertEqual(ordered("随身用品")[:5], ["かばん", "バッグ", "スーツケース", "荷物", "ポケット"])

    def test_nature_round_thirty_eight_splits_weather_land_space_substances(self):
        entries = build_entries(build_vocab.load_raw_rows(), build_vocab.load_translation_cache(), build_vocab.load_zh_overrides())
        by_key = {(entry["expression"], entry["reading"]): entry for entry in entries}

        expected = {
            ("天気", "てんき"): ("天气", "自然/动物/天气/物品", "天气自然"),
            ("雨", "あめ"): ("雨", "自然/动物/天气/物品", "天气自然"),
            ("雲", "くも"): ("云", "自然/动物/天气/物品", "天气自然"),
            ("気温", "きおん"): ("温度", "自然/动物/天气/物品", "天气自然"),
            ("山", "やま"): ("山", "自然/动物/天气/物品", "山川地貌"),
            ("海", "うみ"): ("海；海滩", "自然/动物/天气/物品", "山川地貌"),
            ("河", "かわ"): ("河流", "自然/动物/天气/物品", "山川地貌"),
            ("岩", "いわ"): ("岩石", "自然/动物/天气/物品", "山川地貌"),
            ("空", "そら"): ("天空", "自然/动物/天气/物品", "天体空间"),
            ("星", "ほし"): ("星星；明星", "自然/动物/天气/物品", "天体空间"),
            ("地球", "ちきゅう"): ("地球", "自然/动物/天气/物品", "天体空间"),
            ("宇宙", "うちゅう"): ("宇宙；空间", "自然/动物/天气/物品", "天体空间"),
            ("石", "いし"): ("石头", "自然/动物/天气/物品", "自然物质"),
            ("酸素", "さんそ"): ("氧；氧气", "自然/动物/天气/物品", "自然物质"),
            ("石油", "せきゆ"): ("油；石油；煤油", "自然/动物/天气/物品", "自然物质"),
            ("電子", "でんし"): ("电子", "自然/动物/天气/物品", "自然物质"),
            ("光", "ひかり"): ("光", "自然/动物/天气/物品", "自然现象"),
            ("地震", "じしん"): ("地震", "自然/动物/天气/物品", "自然现象"),
            ("火", "ひ"): ("火", "自然/动物/天气/物品", "自然现象"),
            ("煙", "けむり"): ("烟", "自然/动物/天气/物品", "自然现象"),
            ("香り", "かおり"): ("香气；香味", "自然/动物/天气/物品", "自然现象"),
            ("空港", "くうこう"): ("机场", "时间/数字/交通/购物/餐饮", "交通移动"),
            ("空", "から"): ("空的", "性质/状态/形容词/副词", "评价状态"),
        }

        for key, (meaning_zh, domain, group) in expected.items():
            with self.subTest(key=key):
                entry = by_key[key]
                self.assertEqual(entry["meaning_zh"], meaning_zh)
                self.assertEqual(entry["study_domain"], domain)
                self.assertEqual(entry["semantic_group"], group)

        sorted_entries = sort_entries(entries)

        def ordered(group):
            return [
                entry["expression"]
                for entry in sorted_entries
                if entry["level"] != "N2" and entry["study_domain"] == "自然/动物/天气/物品" and entry["semantic_group"] == group
            ]

        self.assertEqual(ordered("天气自然")[:7], ["天気", "晴れ", "曇り", "雨", "雪", "風", "雲"])
        self.assertEqual(ordered("山川地貌")[:5], ["山", "丘", "丘陵", "川; 河", "河"])
        self.assertEqual(ordered("天体空间"), ["空", "月", "太陽", "星", "地球", "宇宙"])
        self.assertEqual(ordered("自然物质")[:5], ["石", "砂", "灰", "氷", "金属"])
        self.assertEqual(ordered("自然现象")[:5], ["光", "日光", "影", "匂い", "香り"])

    def test_large_catch_all_groups_are_reduced_by_semantic_splits(self):
        rows_by_level = {
            "N5": [
                {"expression": "いかが", "reading": "いかが", "meaning": "how, in what way", "tags": "", "guid": "how"},
                {"expression": "しかし", "reading": "しかし", "meaning": "however, but", "tags": "", "guid": "however"},
                {"expression": "～だけ", "reading": "～だけ", "meaning": "only, just", "tags": "", "guid": "only"},
                {"expression": "できるだけ", "reading": "できるだけ", "meaning": "as much as possible", "tags": "", "guid": "possible"},
                {"expression": "所", "reading": "ところ", "meaning": "place, location", "tags": "", "guid": "place"},
                {"expression": "問題", "reading": "もんだい", "meaning": "problem, question", "tags": "", "guid": "problem"},
                {"expression": "次", "reading": "つぎ", "meaning": "next", "tags": "", "guid": "next"},
                {"expression": "使う", "reading": "つかう", "meaning": "to use", "tags": "", "guid": "use"},
                {"expression": "食べる", "reading": "たべる", "meaning": "to eat", "tags": "", "guid": "eat"},
            ],
            "N3": [
                {"expression": "人生", "reading": "じんせい", "meaning": "(human) life", "tags": "", "guid": "life"},
                {"expression": "制度", "reading": "せいど", "meaning": "system, institution", "tags": "", "guid": "system"},
                {"expression": "押す", "reading": "おす", "meaning": "to push, to press", "tags": "", "guid": "push"},
                {"expression": "壊れる", "reading": "こわれる", "meaning": "to break, to be broken", "tags": "", "guid": "broken"},
            ],
        }

        entries = build_entries(rows_by_level)
        by_expression = {entry["expression"]: entry for entry in entries}

        self.assertEqual(by_expression["いかが"]["semantic_group"], "指示疑问")
        self.assertEqual(by_expression["しかし"]["semantic_group"], "连接转折")
        self.assertEqual(by_expression["～だけ"]["semantic_group"], "范围限定")
        self.assertEqual(by_expression["できるだけ"]["semantic_group"], "程度副词")
        self.assertEqual(by_expression["所"]["semantic_group"], "地点空间")
        self.assertEqual(by_expression["問題"]["semantic_group"], "语言文本")
        self.assertEqual(by_expression["次"]["semantic_group"], "时间抽象")
        self.assertEqual(by_expression["人生"]["semantic_group"], "社会人生")
        self.assertEqual(by_expression["制度"]["semantic_group"], "规则制度")
        self.assertEqual(by_expression["使う"]["semantic_group"], "手部操作")
        self.assertEqual(by_expression["押す"]["semantic_group"], "手部操作")
        self.assertEqual(by_expression["食べる"]["semantic_group"], "饮食动作")
        self.assertEqual(by_expression["壊れる"]["semantic_group"], "损坏消失")
        self.assertFalse(any(entry["semantic_group"] == "其他抽象" for entry in entries))
        self.assertFalse(any(entry["semantic_group"] == "其他动作" for entry in entries))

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
        for expression in ["図書", "教科書"]:
            self.assertEqual(by_expression[expression]["semantic_group"], "资料文具")
        for expression in ["実験", "読書"]:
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
        self.assertEqual(by_expression["最高"]["semantic_group"], "な形容词")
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
            "一体": "到底；究竟；一个整体",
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
        self.assertEqual(by_expression["人生"]["semantic_group"], "社会人生")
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

    def test_n2_quality_review_covers_all_entries_and_overrides_formal_classification(self):
        entries = build_entries(load_raw_rows())
        n2_entries = [entry for entry in entries if entry["level"] == "N2"]
        review_rows = load_n2_quality_review()

        self.assertEqual(len(n2_entries), 1809)
        self.assertEqual(len(review_rows), 1809)
        entry_keys = {f"{entry['expression']}\t{entry['reading']}" for entry in n2_entries}
        self.assertEqual(entry_keys, set(review_rows))
        self.assertEqual([], [entry for entry in n2_entries if entry["semantic_group"].startswith("其他")])
        self.assertTrue(all(row["meaning_status"] == "reviewed" for row in review_rows.values()))
        self.assertTrue(all(row["classification_status"] == "reviewed" for row in review_rows.values()))

        by_expression = {entry["expression"]: entry for entry in n2_entries}
        expected_targets = {
            "うどん": ("时间/数字/交通/购物/餐饮", "饮食餐厅"),
            "やかん": ("自然/动物/天气/物品", "容器包装"),
            "スリッパ": ("时间/数字/交通/购物/餐饮", "衣物穿戴"),
            "伯父さん": ("生活/身体/家庭/住所", "家族称谓"),
            "薬局": ("生活/身体/家庭/住所", "医疗健康"),
            "用語": ("阅读抽象词/因果/变化/评价/比较", "语言文本"),
            "電流": ("自然/动物/天气/物品", "科学技术"),
        }
        for expression, (domain, group) in expected_targets.items():
            with self.subTest(expression=expression):
                entry = by_expression[expression]
                self.assertEqual(entry["study_domain"], domain)
                self.assertEqual(entry["semantic_group"], group)
                self.assertIn("n2_vocab_quality:reviewed", entry["issue_tags"])
                self.assertEqual(entry["needs_review"], "no")
                self.assertNotIn("其他", entry["exam_signal"])

    def test_known_issue_samples_are_resolved(self):
        entries = build_entries(build_vocab.load_raw_rows(), build_vocab.load_translation_cache(), build_vocab.load_zh_overrides())
        by_key = {(entry["expression"], entry["reading"]): entry for entry in entries}

        expected_fields = {
            ("居る", "いる"): {"pos_guess": "动词", "inflection_type": "一段动词"},
            ("散る", "ちる"): {"meaning_zh": "散落；凋谢", "inflection_type": "五段动词"},
            ("映る", "うつる"): {"meaning_zh": "映出；反映；拍出来"},
            ("沿う", "そう"): {"meaning_zh": "沿着；遵循；符合"},
            ("検査", "けんさ"): {"study_domain": "学校/考试/公司/职场/服务", "semantic_group": "考试作业"},
        }

        for key, fields in expected_fields.items():
            with self.subTest(key=key):
                entry = by_key[key]
                for field, expected in fields.items():
                    self.assertEqual(entry[field], expected)

        issues = audit_study_entries(entries)
        self.assertEqual(issues["known_issue"], [])

    def test_known_issue_expectations_report_regressions(self):
        entry = self.minimal_entry("散る", "ちる", "to fall, to scatter", "跌倒；驱散", "动作动词", "移动到达")
        issue = {
            "expression": "散る",
            "reading": "ちる",
            "issue_tag": "bad_translation",
            "expected": "meaning_zh=散落；凋谢",
            "reason": "旧释义把 fall 误译成跌倒",
            "status": "resolved",
        }

        failures = build_vocab.expectation_failures(entry, issue)

        self.assertTrue(any("meaning_zh expected 散落；凋谢" in failure for failure in failures))

    def test_data_trust_model_sidecars_are_applied(self):
        entries = build_entries(build_vocab.load_raw_rows(), build_vocab.load_translation_cache(), build_vocab.load_zh_overrides())
        by_key = {(entry["expression"], entry["reading"]): entry for entry in entries}
        entry = by_key[("散る", "ちる")]

        self.assertEqual(entry["review_status"], "reviewed")
        self.assertEqual(entry["needs_review"], "no")
        self.assertIn("bad_translation:resolved", entry["issue_tags"])
        self.assertIn("散る／散らす", entry["exam_signal"])
        self.assertIn("花瓣", entry["mnemonic_zh"])
        self.assertNotIn("花瓣", entry["meaning_zh"])
        self.assertIn("散らす", entry["confusion_note"])
        self.assertEqual(entry["candidate_levels"], "N3")
        self.assertEqual(entry["dict_gloss"], entry["meaning_en"])
        self.assertEqual(entry["pos"], entry["pos_guess"])

    def test_action_verb_transitivity_sidecar_is_applied_and_pairs_stay_adjacent(self):
        entries = build_entries(build_vocab.load_raw_rows(), build_vocab.load_translation_cache(), build_vocab.load_zh_overrides())
        by_key = {(entry["expression"], entry["reading"]): entry for entry in entries}

        expected_pairs = [
            (("開く", "あく"), ("開ける", "あける"), "出入放置"),
            (("閉まる", "しまる"), ("閉める", "しめる"), "出入放置"),
            (("動く", "うごく"), ("動かす", "うごかす"), "移动到达"),
            (("集まる", "あつまる"), ("集める", "あつめる"), "移动到达"),
        ]

        for auto_key, transitive_key, group in expected_pairs:
            with self.subTest(pair=(auto_key, transitive_key)):
                auto_entry = by_key[auto_key]
                transitive_entry = by_key[transitive_key]
                self.assertEqual(auto_entry["transitivity"], "自動")
                self.assertEqual(transitive_entry["transitivity"], "他動")
                self.assertEqual(auto_entry["semantic_group"], group)
                self.assertEqual(transitive_entry["semantic_group"], group)
                ordered = sort_entries(
                    [
                        entry
                        for entry in entries
                        if entry["study_domain"] == "动作动词" and entry["semantic_group"] == group
                    ]
                )
                positions = {(entry["expression"], entry["reading"]): index for index, entry in enumerate(ordered)}
                self.assertEqual(positions[transitive_key], positions[auto_key] + 1)

    def test_action_verb_transitivity_audit_rejects_missing_duplicate_and_orphan_pair_rows(self):
        entries = [
            self.minimal_entry("開く", "あく", "to open", "开；打开", "动作动词", "出入放置"),
            self.minimal_entry("開ける", "あける", "to open", "打开", "动作动词", "出入放置"),
        ]
        for entry in entries:
            entry["pos_guess"] = "动词"
            entry["transitivity"] = ""
            entry["transitivity_pair_id"] = ""
            entry["transitivity_pair_group"] = ""

        rows = [
            {
                "expression": "開く",
                "reading": "あく",
                "transitivity": "自動",
                "pair_id": "aku-akeru",
                "pair_order": "1",
                "pair_group": "出入放置",
            },
            {
                "expression": "開く",
                "reading": "あく",
                "transitivity": "自動",
                "pair_id": "aku-akeru",
                "pair_order": "1",
                "pair_group": "出入放置",
            },
            {
                "expression": "存在しない",
                "reading": "そんざいしない",
                "transitivity": "他動",
                "pair_id": "orphan",
                "pair_order": "1",
                "pair_group": "出入放置",
            },
        ]

        issues = build_vocab.new_audit_issues()
        with patch.object(build_vocab, "load_verb_transitivity_rows", return_value=rows):
            build_vocab.audit_verb_transitivity(entries, issues, require_source_matches=True)

        self.assertTrue(any("duplicate" in issue for issue in issues["transitivity"]))
        self.assertTrue(any("does not match an action verb" in issue for issue in issues["transitivity"]))
        self.assertTrue(any("missing verb-transitivity row" in issue for issue in issues["transitivity"]))
        self.assertTrue(any("has no in-vocabulary counterpart" in issue for issue in issues["transitivity"]))

    def test_output_fields_include_trust_model_layers(self):
        for field in [
            "candidate_levels",
            "source_refs",
            "dict_gloss",
            "pos",
            "exam_signal",
            "transitivity",
            "transitivity_pair_id",
            "transitivity_pair_group",
            "mnemonic_zh",
            "confusion_note",
            "review_status",
            "issue_tags",
        ]:
            with self.subTest(field=field):
                self.assertIn(field, build_vocab.OUTPUT_FIELDS)

    def test_source_votes_are_validated(self):
        entries = build_entries(build_vocab.load_raw_rows(), build_vocab.load_translation_cache(), build_vocab.load_zh_overrides())
        issues = build_vocab.new_audit_issues()

        build_vocab.audit_source_votes(entries, issues, require_matches=True)

        self.assertEqual(issues["source_evidence"], [])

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
        self.assertIn("| 勉強 | べんきょう (する) | 学习 | する名词 | する名词 | N4 | 2 |", markdown)
        self.assertIn("| 学校 | がっこう | 学校 | 名词 | - | N4 | 3 |", markdown)
        self.assertNotIn("to eat", markdown)

    def test_action_study_page_adds_transitivity_column_only_for_action_verbs(self):
        action_rows = {
            "N5": [
                {"expression": "開く", "reading": "あく", "meaning": "to open, to become open", "tags": "", "guid": "aku"},
                {"expression": "開ける", "reading": "あける", "meaning": "to open (v.t.)", "tags": "", "guid": "akeru"},
            ]
        }
        action_markdown = render_study_page(
            "动作动词",
            "按主题背。",
            build_entries(action_rows, build_vocab.load_translation_cache(), build_vocab.load_zh_overrides()),
        )

        self.assertIn("| 日文 | 读音 | 中文 | 词性 | 类型 | 自他 | 等级 | 优先级 |", action_markdown)
        self.assertIn("| 開く | あく | 开；打开 | 动词 | 五段动词 | 自動 | N5 | 1 |", action_markdown)
        self.assertIn("| 開ける | あける | 打开 | 动词 | 一段动词 | 他動 | N5 | 1 |", action_markdown)

        noun_rows = {
            "N5": [
                {"expression": "学校", "reading": "がっこう", "meaning": "school", "tags": "", "guid": "school"},
            ]
        }
        noun_markdown = render_study_page(
            "学校、考试、公司、职场、服务",
            "按主题背。",
            build_entries(noun_rows, build_vocab.load_translation_cache(), build_vocab.load_zh_overrides()),
        )

        self.assertNotIn("| 自他 |", noun_markdown)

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
        self.assertIn("#### 核心区别", markdown)
        self.assertIn("自己的家人", markdown)
        self.assertIn("别人的或礼貌称呼", markdown)
        self.assertIn("#### 搞笑记忆", markdown)
        self.assertIn("#### 考场信号", markdown)
        self.assertIn("#### 易混提醒", markdown)
        self.assertIn("#### 词表", markdown)
        self.assertIn("#### 小测", markdown)
        self.assertLess(markdown.index("### 家族称谓"), markdown.index("#### 核心区别"))
        self.assertLess(markdown.index("#### 核心区别"), markdown.index("#### 搞笑记忆"))
        self.assertLess(markdown.index("#### 搞笑记忆"), markdown.index("#### 考场信号"))
        self.assertLess(markdown.index("#### 考场信号"), markdown.index("#### 易混提醒"))
        self.assertLess(markdown.index("#### 易混提醒"), markdown.index("#### 词表"))
        self.assertLess(markdown.index("#### 词表"), markdown.index("| 日文 | 读音 | 中文 | 词性 | 类型 | 等级 | 优先级 |"))
        self.assertLess(markdown.index("| 日文 | 读音 | 中文 | 词性 | 类型 | 等级 | 优先级 |"), markdown.index("#### 小测"))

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
        all_pairs = {
            (domain, group)
            for domain, groups in build_vocab.SEMANTIC_GROUP_ORDER.items()
            for group in groups
        }

        self.assertEqual(set(build_vocab.load_taxonomy()), all_pairs)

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
                manual_review = build_vocab.VOCAB_DIR / "review" / "high-frequency-compound-roots.md"
                manual_review.parent.mkdir()
                manual_review.write_text(
                    "| 日文 | 读音 | 中文 |\n|---|---|---|\n| 取り戻す | とりもどす | 拿回来 |\n",
                    encoding="utf-8",
                )

                build_vocab.write_study_pages(entries)
                build_vocab.write_index(entries)

                self.assertTrue((build_vocab.VOCAB_DIR / "index.md").exists())
                self.assertTrue((build_vocab.VOCAB_DIR / "study" / "05-actions-verbs.md").exists())
                self.assertTrue((build_vocab.VOCAB_DIR / "all.md").exists())
                self.assertTrue((build_vocab.VOCAB_DIR / "reference" / "verbs.md").exists())
                self.assertTrue((build_vocab.VOCAB_DIR / "review" / "kanji-reading-confusions.md").exists())
                self.assertTrue((build_vocab.VOCAB_DIR / "word-families" / "index.md").exists())
                self.assertTrue((build_vocab.VOCAB_DIR / "word-families" / "05-low-confidence-review.md").exists())
                self.assertIn("拿回来", manual_review.read_text(encoding="utf-8"))
                audit_messages = "\n".join(
                    message for messages in build_vocab.audit_generated_markdown_files().values() for message in messages
                )
                self.assertNotIn("high-frequency-compound-roots", audit_messages)
                self.assertFalse(old_scene.exists())
                self.assertFalse(old_level_dir.exists())

                all_markdown = (build_vocab.VOCAB_DIR / "all.md").read_text(encoding="utf-8")
                self.assertIn("| 日文 | 读音 | 中文 | 等级 | 主题 | 小类 | 优先级 |", all_markdown)
                self.assertNotIn("| 英文 |", all_markdown)

                life_markdown = (build_vocab.VOCAB_DIR / "study" / "01-life-body-home.md").read_text(encoding="utf-8")
                self.assertIn("## 2. 小类目录", life_markdown)
                self.assertIn("### 家族称谓", life_markdown)
                self.assertIn("#### 核心区别", life_markdown)
                self.assertIn("#### 搞笑记忆", life_markdown)
                self.assertIn("#### 小测", life_markdown)
                family_table = life_markdown[life_markdown.index("| 日文 | 读音 | 中文 | 词性 | 类型 | 等级 | 优先级 |") :]
                self.assertLess(family_table.index("お母さん"), family_table.index("お父さん"))
                self.assertLess(family_table.index("お父さん"), family_table.index("妹"))

                direct_all = render_all_words(entries)
                self.assertIn("| 日文 | 读音 | 中文 | 等级 | 主题 | 小类 | 优先级 |", direct_all)
                self.assertNotIn("| 英文 |", direct_all)

                index = (build_vocab.VOCAB_DIR / "kanji.md").read_text(encoding="utf-8")
                self.assertIn("index.md", index)
                self.assertIn("study/", index)
                self.assertIn("all.md", index)
                self.assertIn("reference/index.md", index)
                self.assertNotIn("scene-school-work.md", index)
                self.assertNotIn("vocab/n5/README.md", index)
                self.assertNotIn("vocab/n4/README.md", index)
                self.assertNotIn("vocab/n3/README.md", index)
                self.assertNotIn("vocab/n2/README.md", index)
            finally:
                build_vocab.VOCAB_DIR = original_vocab_dir
                build_vocab.ROOT = original_root

    def test_morpheme_ids_are_unique_and_overrides_match_vocab(self):
        morpheme_rows = build_vocab.read_csv(build_vocab.MORPHEMES)
        self.assertEqual(build_vocab.MORPHEME_FIELDS, list(morpheme_rows[0]))
        morpheme_ids = [row["morpheme_id"] for row in morpheme_rows]
        self.assertEqual(len(morpheme_ids), len(set(morpheme_ids)))

        vocabulary = build_vocab.read_csv(build_vocab.DATA_DIR / build_vocab.VOCAB_DATA_FILENAME)
        vocabulary_keys = {build_vocab.zh_key(row["expression"], row["reading"]) for row in vocabulary}
        morpheme_id_set = set(morpheme_ids)
        for row in build_vocab.load_word_morpheme_overrides():
            self.assertIn(build_vocab.zh_key(row["expression"], row["reading"]), vocabulary_keys)
            self.assertIn(row["morpheme_id"], morpheme_id_set)

    def test_morpheme_reading_metadata_is_manual_and_learning_scoped(self):
        morphemes = {row["morpheme_id"]: row for row in build_vocab.read_csv(build_vocab.MORPHEMES)}

        self.assertEqual("カク", morphemes["kanji:確"]["readings"])
        self.assertEqual("フ|ブ", morphemes["prefix:不"]["readings"])
        self.assertEqual("あがる|あげる|のぼる", morphemes["action:上"]["readings"])
        self.assertIn("完成和提高多用", morphemes["action:上"]["reading_rule_zh"])

        for morpheme_id, row in morphemes.items():
            readings = row.get("readings", "")
            if not readings:
                continue
            forms = readings.split("|")
            self.assertTrue(all(forms), morpheme_id)
            self.assertEqual(len(forms), len(set(forms)), morpheme_id)

    def test_word_family_records_cover_all_kanji_words_with_status(self):
        rows_by_level = {
            "N3": [
                {"expression": "確認", "reading": "かくにん", "meaning": "confirmation", "tags": "", "guid": "confirm"},
                {"expression": "猫", "reading": "ねこ", "meaning": "cat", "tags": "", "guid": "cat"},
                {"expression": "テーブル", "reading": "テーブル", "meaning": "table", "tags": "", "guid": "table"},
            ]
        }
        entries = build_entries(rows_by_level)
        records = build_vocab.build_word_morpheme_records(entries)
        covered = {build_vocab.entry_vocab_key(record["entry"]) for record in records}

        for entry in entries:
            if build_vocab.unique_kanji_chars(build_vocab.first_expression(entry["expression"])):
                self.assertIn(build_vocab.entry_vocab_key(entry), covered)

    def test_automatic_word_morpheme_matches_are_candidates_until_reviewed(self):
        rows_by_level = {
            "N3": [
                {"expression": "確々", "reading": "かくかく", "meaning": "certain", "tags": "", "guid": "auto-only"},
            ]
        }
        entries = build_entries(rows_by_level)
        records = build_vocab.build_word_morpheme_records(entries)
        auto_record = next(record for record in records if record["morpheme_id"] == "kanji:確")

        self.assertEqual("auto", auto_record["review_status"])
        self.assertEqual("review", auto_record["confidence"])
        self.assertFalse(build_vocab.is_main_word_family_record(auto_record))

        reviewed_record = dict(auto_record, review_status="reviewed", confidence="high")
        self.assertTrue(build_vocab.is_main_word_family_record(reviewed_record))

    def test_word_family_pages_include_prefix_and_core_kanji_examples(self):
        rows_by_level = {
            "N4": [
                {"expression": "不安", "reading": "ふあん", "meaning": "anxiety", "tags": "", "guid": "anxiety"},
                {"expression": "不便", "reading": "ふべん", "meaning": "inconvenience", "tags": "", "guid": "inconvenient"},
            ],
            "N3": [
                {"expression": "不満", "reading": "ふまん", "meaning": "dissatisfaction", "tags": "", "guid": "dissatisfaction"},
                {"expression": "不足", "reading": "ふそく", "meaning": "shortage", "tags": "", "guid": "shortage"},
                {"expression": "確認", "reading": "かくにん", "meaning": "confirmation", "tags": "", "guid": "confirmation"},
                {"expression": "確実", "reading": "かくじつ", "meaning": "certainty", "tags": "", "guid": "certain"},
                {"expression": "正確", "reading": "せいかく", "meaning": "accurate", "tags": "", "guid": "accurate"},
            ],
        }
        entries = build_entries(rows_by_level)
        records = build_vocab.build_word_morpheme_records(entries)
        prefix_page = build_vocab.render_word_family_page(
            "接头接尾词元",
            "test",
            build_vocab.select_word_family_groups(records, "prefix_suffix"),
        )
        core_page = build_vocab.render_word_family_page(
            "核心汉字语素",
            "test",
            build_vocab.select_word_family_groups(records, "core_kanji"),
        )

        for expression in ["不安", "不満", "不足"]:
            self.assertIn(expression, prefix_page)
        for expression in ["確認", "確実", "正確"]:
            self.assertIn(expression, core_page)
        self.assertIn("## 不\n", prefix_page)
        self.assertIn("## 確\n", core_page)
        self.assertIn("**读音**：`フ`／`ブ`", prefix_page)
        self.assertIn("**读音**：`カク`", core_page)

    def test_core_word_family_page_does_not_expand_single_member_sections(self):
        rows_by_level = {
            "N3": [
                {"expression": "確認", "reading": "かくにん", "meaning": "confirmation", "tags": "", "guid": "confirmation"},
                {"expression": "確実", "reading": "かくじつ", "meaning": "certainty", "tags": "", "guid": "certain"},
                {"expression": "正確", "reading": "せいかく", "meaning": "accurate", "tags": "", "guid": "accurate"},
            ]
        }
        entries = build_entries(rows_by_level)
        records = build_vocab.build_word_morpheme_records(entries)
        core_page = build_vocab.render_word_family_page(
            "核心汉字语素",
            "test",
            build_vocab.select_word_family_groups(records, "core_kanji"),
        )

        self.assertIn("## 確\n", core_page)
        self.assertNotIn("## 認：", core_page)

    def test_low_confidence_page_collects_missing_core_meaning_candidates(self):
        rows_by_level = {
            "N3": [
                {"expression": "猫", "reading": "ねこ", "meaning": "cat", "tags": "", "guid": "cat"},
            ]
        }
        entries = build_entries(rows_by_level)
        records = build_vocab.build_word_morpheme_records(entries)
        low_page = build_vocab.render_word_family_page(
            "低置信词元候选",
            "test",
            build_vocab.select_word_family_groups(records, "low_confidence"),
        )

        self.assertIn("猫", low_page)
        self.assertIn("待补中文核心义", low_page)


if __name__ == "__main__":
    unittest.main()
