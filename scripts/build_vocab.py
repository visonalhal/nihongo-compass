#!/usr/bin/env python3
"""Build local JLPT N3/N4/N5 vocabulary data and study pages."""

from __future__ import annotations

import argparse
import csv
import json
import re
import shutil
import sys
import urllib.parse
import urllib.request
from collections import Counter
from pathlib import Path
from typing import Dict, Iterable, List, Mapping, Optional


ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "vocab" / "raw" / "open-anki-jlpt-decks"
DATA_DIR = ROOT / "data" / "vocab"
VOCAB_DIR = ROOT / "vocab"
TRANSLATION_CACHE = DATA_DIR / "translation-cache.csv"
SOURCE_COMMIT = "1ad66734417aca9dbcca6b2d5ee440cb13ab3ba0"
SOURCE_BASE = f"https://raw.githubusercontent.com/jamsinclair/open-anki-jlpt-decks/{SOURCE_COMMIT}/src"
SOURCE_NAME = "open-anki-jlpt-decks"
LEVELS = ("N5", "N4", "N3")
LEVEL_RANK = {"N5": 1, "N4": 2, "N3": 3}
OUTPUT_FIELDS = [
    "level",
    "seen_in_levels",
    "expression",
    "reading",
    "meaning_en",
    "meaning_zh",
    "pos_guess",
    "inflection_type",
    "study_domain",
    "scene",
    "subcategory",
    "priority",
    "source",
    "needs_review",
]


SCENE_DEFS = [
    (
        "学校/考试/学习",
        "学习、考试、课程、学校空间和提交任务。",
        [
            "school",
            "class",
            "lesson",
            "lecture",
            "study",
            "student",
            "teacher",
            "exam",
            "test",
            "homework",
            "university",
            "library",
            "research",
            "education",
            "learn",
            "grade",
            "answer",
            "question",
            "write",
            "read",
        ],
        [
            "学校",
            "授業",
            "講義",
            "勉強",
            "学生",
            "先生",
            "試験",
            "宿題",
            "課題",
            "大学",
            "図書",
            "教育",
            "習",
            "答",
            "問",
            "読",
            "書",
        ],
    ),
    (
        "公司/职场/敬语",
        "工作、会议、联系、业务、组织和礼貌服务语境。",
        [
            "work",
            "job",
            "company",
            "office",
            "business",
            "meeting",
            "conference",
            "report",
            "manager",
            "president",
            "customer",
            "client",
            "contact",
            "phone",
            "document",
            "plan",
            "schedule",
            "service",
            "polite",
        ],
        [
            "会社",
            "仕事",
            "会議",
            "資料",
            "予定",
            "担当",
            "報告",
            "連絡",
            "社長",
            "上司",
            "客",
            "電話",
            "店員",
            "受付",
            "営業",
            "出張",
        ],
    ),
    (
        "交通/时间/数字",
        "移动、路线、车站、时间、日期、数量和价格。",
        [
            "train",
            "station",
            "bus",
            "car",
            "road",
            "street",
            "traffic",
            "travel",
            "trip",
            "arrive",
            "depart",
            "time",
            "hour",
            "minute",
            "day",
            "week",
            "month",
            "year",
            "number",
            "price",
            "yen",
        ],
        [
            "駅",
            "電車",
            "列車",
            "車",
            "道",
            "交通",
            "旅行",
            "出発",
            "到着",
            "時間",
            "分",
            "日",
            "月",
            "年",
            "円",
            "番",
            "乗",
        ],
    ),
    (
        "购物/餐厅/服务",
        "买卖、点餐、费用、商品、预约和店铺服务。",
        [
            "buy",
            "sell",
            "shop",
            "store",
            "restaurant",
            "food",
            "bread",
            "meal",
            "eat",
            "drink",
            "tea",
            "sweets",
            "snack",
            "alcohol",
            "order",
            "reservation",
            "money",
            "pay",
            "cheap",
            "expensive",
            "clothes",
            "goods",
            "product",
            "ticket",
        ],
        [
            "買",
            "売",
            "店",
            "料理",
            "食",
            "飲",
            "注文",
            "予約",
            "会計",
            "払",
            "安",
            "高",
            "服",
            "商品",
            "切符",
            "券",
        ],
    ),
    (
        "医院/身体/生活",
        "身体、健康、医院、家庭、住所和日常生活。",
        [
            "hospital",
            "doctor",
            "medicine",
            "sick",
            "illness",
            "health",
            "body",
            "head",
            "hand",
            "foot",
            "family",
            "father",
            "mother",
            "brother",
            "sister",
            "grandfather",
            "grandmother",
            "home",
            "house",
            "room",
            "life",
            "daily",
            "live",
            "sleep",
            "bath",
            "clean",
        ],
        [
            "病院",
            "医者",
            "薬",
            "病気",
            "健康",
            "体",
            "頭",
            "手",
            "足",
            "家族",
            "家",
            "部屋",
            "生活",
            "住",
            "寝",
            "風呂",
            "掃除",
        ],
    ),
    (
        "人际沟通/情绪/态度",
        "说话、请求、关系、情绪、评价和态度表达。",
        [
            "say",
            "speak",
            "talk",
            "tell",
            "ask",
            "request",
            "invite",
            "refuse",
            "friend",
            "person",
            "people",
            "feel",
            "happy",
            "sad",
            "angry",
            "worry",
            "like",
            "hate",
            "think",
            "remember",
        ],
        [
            "言",
            "話",
            "聞",
            "頼",
            "誘",
            "断",
            "友",
            "人",
            "気持",
            "嬉",
            "悲",
            "怒",
            "心配",
            "好",
            "嫌",
            "思",
            "覚",
            "忘",
        ],
    ),
    (
        "阅读抽象词",
        "阅读文章中表示社会、变化、原因、结果、评价、比较的抽象词。",
        [
            "society",
            "culture",
            "problem",
            "reason",
            "cause",
            "result",
            "effect",
            "change",
            "increase",
            "decrease",
            "compare",
            "difference",
            "important",
            "necessary",
            "possible",
            "method",
            "case",
            "condition",
            "meaning",
            "opinion",
        ],
        [
            "社会",
            "文化",
            "問題",
            "理由",
            "原因",
            "結果",
            "影響",
            "変",
            "増",
            "減",
            "比",
            "違",
            "大切",
            "必要",
            "可能",
            "方法",
            "場合",
            "条件",
            "意味",
            "意見",
        ],
    ),
]


EXACT_ZH = {
    "school": "学校",
    "a school": "学校",
    "student": "学生",
    "teacher": "老师",
    "professor": "教授",
    "meeting": "会议",
    "conference": "会议",
    "company": "公司",
    "work": "工作",
    "job": "工作",
    "train": "电车",
    "station": "车站",
    "gas station": "加油站",
    "post office": "邮局",
    "police officer": "警察",
    "hospital": "医院",
    "doctor": "医生",
    "medicine": "药",
    "body": "身体",
    "family": "家人",
    "father": "父亲",
    "mother": "母亲",
    "older brother": "哥哥",
    "older sister": "姐姐",
    "grandfather": "祖父",
    "grandmother": "祖母",
    "friend": "朋友",
    "person": "人",
    "people": "人们",
    "problem": "问题",
    "reason": "理由",
    "cause": "原因",
    "result": "结果",
    "effect": "影响",
    "change": "变化",
    "method": "方法",
    "meaning": "意思",
    "opinion": "意见",
    "important": "重要",
    "necessary": "必要",
    "possible": "可能",
    "to eat": "吃",
    "to drink": "喝",
    "to understand": "理解",
    "to go": "去",
    "to come": "来",
    "to see": "看见",
    "to look": "看",
    "to hear": "听见",
    "to listen": "听",
    "to ask": "询问",
    "to say": "说",
    "to speak": "说话",
    "to think": "想、认为",
    "to write": "写",
    "to read": "读",
    "to buy": "买",
    "to sell": "卖",
    "to dial": "拨打电话",
    "call": "电话、打电话",
    "to take": "拿、取",
    "to get": "取得",
    "to take (a class)": "上课",
    "to get (a grade)": "取得成绩",
    "to take off": "脱下",
    "to put on": "穿上",
    "to wear": "穿",
    "it takes": "花费、需要",
    "at a time": "每次、各自",
    "for the first time": "第一次",
    "depending on the circumstances": "根据情况、也许",
    "sigh": "叹气",
    "to wait": "等",
    "to return": "返回、归还",
    "large": "大的",
    "big": "大的",
    "small": "小的",
    "new": "新的",
    "old": "旧的、老的",
    "good": "好的",
    "bad": "坏的",
    "cheap": "便宜的",
    "expensive": "贵的",
    "early": "早的",
    "fast": "快的",
    "slow": "慢的",
    "many": "许多",
    "how many": "多少",
    "how much": "多少钱、多少",
    "when": "什么时候",
    "where": "哪里",
    "who": "谁",
    "which": "哪个",
    "why": "为什么",
    "yes": "是",
    "no": "不是、没有",
    "much": "许多",
    "few": "少的",
    "little": "少的",
}

KEYWORD_ZH = [
    ("meeting", "会议"),
    ("conference", "会议"),
    ("school", "学校"),
    ("classroom", "教室"),
    ("class", "课、班级"),
    ("homework", "作业"),
    ("dictionary", "词典"),
    ("library", "图书馆"),
    ("student", "学生"),
    ("teacher", "老师"),
    ("professor", "教授"),
    ("study", "学习"),
    ("learn", "学习"),
    ("exam", "考试"),
    ("test", "考试"),
    ("company", "公司"),
    ("office", "办公室"),
    ("business", "业务"),
    ("report", "报告"),
    ("phone", "电话"),
    ("polite", "礼貌"),
    ("customer", "顾客"),
    ("guest", "客人"),
    ("train", "电车"),
    ("station", "车站"),
    ("travel", "旅行"),
    ("time", "时间"),
    ("price", "价格"),
    ("money", "钱"),
    ("bread", "面包"),
    ("shop", "商店"),
    ("restaurant", "餐厅"),
    ("food", "食物"),
    ("meal", "饭"),
    ("tea", "茶"),
    ("sweets", "点心"),
    ("snack", "零食"),
    ("alcohol", "酒"),
    ("reservation", "预约"),
    ("hospital", "医院"),
    ("doctor", "医生"),
    ("medicine", "药"),
    ("health", "健康"),
    ("mother", "母亲"),
    ("father", "父亲"),
    ("brother", "兄弟"),
    ("sister", "姐妹"),
    ("grandfather", "祖父"),
    ("grandmother", "祖母"),
    ("stomach", "肚子"),
    ("family", "家人"),
    ("friend", "朋友"),
    ("happy", "高兴"),
    ("sad", "悲伤"),
    ("worry", "担心"),
    ("society", "社会"),
    ("culture", "文化"),
    ("problem", "问题"),
    ("reason", "理由"),
    ("cause", "原因"),
    ("result", "结果"),
    ("effect", "影响"),
    ("change", "变化"),
    ("increase", "增加"),
    ("decrease", "减少"),
    ("compare", "比较"),
    ("difference", "差异"),
    ("important", "重要"),
    ("necessary", "必要"),
    ("method", "方法"),
    ("meaning", "意思"),
    ("opinion", "意见"),
    ("police officer", "警察"),
    ("post office", "邮局"),
]

SUBCATEGORY_RULES = [
    ("学校/考试/学习", ["exam", "test", "試験"], "考试"),
    ("学校/考试/学习", ["school", "university", "学校", "大学"], "学校空间"),
    ("学校/考试/学习", ["study", "learn", "勉強", "習"], "学习动作"),
    ("公司/职场/敬语", ["meeting", "conference", "会議"], "会议"),
    ("公司/职场/敬语", ["business", "company", "work", "会社", "仕事"], "工作业务"),
    ("公司/职场/敬语", ["polite", "customer", "客"], "敬语服务"),
    ("交通/时间/数字", ["train", "station", "bus", "駅", "電車"], "交通"),
    ("交通/时间/数字", ["time", "hour", "minute", "時間", "分"], "时间"),
    ("交通/时间/数字", ["price", "yen", "number", "円", "番"], "数字价格"),
    ("购物/餐厅/服务", ["food", "bread", "tea", "sweets", "snack", "eat", "drink", "restaurant", "食", "飲"], "餐饮"),
    ("购物/餐厅/服务", ["buy", "sell", "shop", "買", "売", "店"], "购物"),
    ("医院/身体/生活", ["hospital", "doctor", "medicine", "病院", "薬"], "医疗"),
    ("医院/身体/生活", ["home", "family", "house", "家"], "家庭住所"),
    ("人际沟通/情绪/态度", ["say", "speak", "talk", "話", "言"], "交流"),
    ("人际沟通/情绪/态度", ["happy", "sad", "worry", "嬉", "悲", "心配"], "情绪"),
    ("阅读抽象词", ["reason", "cause", "result", "理由", "原因", "結果"], "因果"),
    ("阅读抽象词", ["change", "increase", "decrease", "変", "増", "減"], "变化"),
]


POS_ORDER = ("动词", "する名词", "形容词", "副词", "表达", "名词")
DOMAIN_ORDER = (
    "生活/身体/家庭/住所",
    "人际/沟通/情绪/态度",
    "学校/考试/公司/职场/服务",
    "时间/数字/交通/购物/餐饮",
    "动作动词",
    "性质/状态/形容词/副词",
    "阅读抽象词/因果/变化/评价/比较",
)
DOMAIN_PAGE_SPECS = [
    ("01-life-body-home.md", "生活/身体/家庭/住所", "生活、身体、家庭、住所"),
    ("02-people-communication-emotion.md", "人际/沟通/情绪/态度", "人际、沟通、情绪、态度"),
    ("03-school-work-service.md", "学校/考试/公司/职场/服务", "学校、考试、公司、职场、服务"),
    ("04-time-transport-shopping-food.md", "时间/数字/交通/购物/餐饮", "时间、数字、交通、购物、餐饮"),
    ("05-actions-verbs.md", "动作动词", "动作动词"),
    ("06-qualities-adjectives-adverbs.md", "性质/状态/形容词/副词", "性质、状态、形容词、副词"),
    ("07-reading-abstract.md", "阅读抽象词/因果/变化/评价/比较", "阅读抽象词、因果、变化、评价、比较"),
]
DOMAIN_SLUGS = {domain: filename for filename, domain, _title in DOMAIN_PAGE_SPECS}
VERB_TYPE_ORDER = ("五段动词", "一段动词", "する动词", "する名词", "来る", "复合/表达型动词", "其他动词")
ADJ_ADV_TYPE_ORDER = ("い形容词", "な形容词", "形容词表达", "副词", "其他")
OLD_VOCAB_FILES = [
    "scene-school-work.md",
    "scene-transport-shopping-food.md",
    "scene-health-daily-life.md",
    "scene-communication-emotion.md",
    "scene-reading-abstract.md",
    "verbs-adjectives-adverbs.md",
    "kanji-reading-confusions.md",
    "jlpt-n3-n4-n5-by-pos.md",
]
GENERATED_VOCAB_DIRS = ["n5", "n4", "n3", "study", "by-pos", "review"]
I_E_KANA = set("いきぎしじちぢにひびぴみりえけげせぜてでねへべぺめれ")
GODAN_RU_EXCEPTIONS = {
    "帰る",
    "入る",
    "走る",
    "切る",
    "知る",
    "要る",
    "参る",
    "減る",
    "滑る",
    "握る",
    "限る",
    "蹴る",
    "喋る",
    "しゃべる",
    "練る",
    "混じる",
    "交じる",
}
NA_ADJECTIVES = {
    "静か",
    "便利",
    "有名",
    "必要",
    "大切",
    "嫌い",
    "きれい",
    "綺麗",
    "安全",
    "危険",
    "簡単",
    "複雑",
    "丁寧",
    "元気",
    "残念",
    "自由",
    "十分",
}
I_ADJECTIVES = {
    "欲しい",
    "嬉しい",
    "悲しい",
    "楽しい",
    "難しい",
    "易しい",
    "忙しい",
    "正しい",
    "新しい",
    "古い",
    "良い",
    "悪い",
    "高い",
    "安い",
    "大きい",
    "小さい",
    "近い",
    "遠い",
    "長い",
    "短い",
    "早い",
    "速い",
    "遅い",
    "重い",
    "軽い",
    "暑い",
    "寒い",
    "熱い",
    "冷たい",
}
I_ADJECTIVE_FALSE_POSITIVES = {"お手洗い", "はい", "下さい", "嫌い", "きれい", "綺麗"}


def read_csv(path: Path) -> List[dict]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def download_raw(force: bool = False) -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    for level in LEVELS:
        target = RAW_DIR / f"{level.lower()}.csv"
        if target.exists() and not force:
            continue
        url = f"{SOURCE_BASE}/{level.lower()}.csv"
        with urllib.request.urlopen(url, timeout=30) as response:
            target.write_bytes(response.read())


def clean_text(value: str) -> str:
    return re.sub(r"\s+", " ", (value or "").strip())


def split_meaning(meaning: str) -> List[str]:
    without_notes = re.sub(r"\([^)]*\)", "", meaning)
    if not clean_text(without_notes):
        without_notes = re.sub(r"[()]", "", meaning)
    chunks = re.split(r",|;|/", without_notes)
    return [clean_text(chunk).lower() for chunk in chunks if clean_text(chunk)]


def keyword_in_chunk(keyword: str, chunk: str) -> bool:
    if re.search(r"[a-z]", keyword):
        return re.search(rf"(?<![a-z]){re.escape(keyword)}(?![a-z])", chunk) is not None
    return keyword in chunk


def offline_translate_chunk(chunk: str) -> str:
    if chunk in EXACT_ZH:
        return EXACT_ZH[chunk]
    found = [zh for keyword, zh in KEYWORD_ZH if keyword_in_chunk(keyword, chunk)]
    if found:
        return "、".join(dict.fromkeys(found))
    return ""


def translate_meaning(meaning: str, translation_cache: Optional[Mapping[str, str]] = None) -> str:
    parts = []
    for chunk in split_meaning(meaning)[:3]:
        translated = offline_translate_chunk(chunk)
        if translated:
            parts.append(translated)
        elif translation_cache and chunk in translation_cache:
            parts.append(translation_cache[chunk])
        else:
            parts.append("需校对")
    return "；".join(dict.fromkeys(parts)) or "需校对"


def first_expression(expression: str) -> str:
    return clean_text(re.split(r"[;；、,]", expression)[0])


def reading_head(reading: str) -> str:
    return clean_text(re.split(r"\s|\(|（|,|;", reading)[0])


def looks_like_verb(expression: str, meaning: str) -> bool:
    surface = first_expression(expression)
    lower = meaning.lower()
    non_verb_to_phrases = ("to that", "to this", "to the", "to a ", "to an ")
    if (lower.startswith("to ") and not lower.startswith(non_verb_to_phrases)) or "suru verb" in lower:
        return True
    return surface == "する" or surface.endswith("する")


def looks_like_i_adjective(expression: str, meaning: str) -> bool:
    surface = first_expression(expression)
    lower = meaning.lower()
    if surface in I_ADJECTIVE_FALSE_POSITIVES:
        return False
    if surface in I_ADJECTIVES or surface.endswith("しい"):
        return True
    if any(word in lower for word in ["-i adjective", "i-adjective"]):
        return True
    adjective_hints = ["adjective", "expensive", "cheap", "large", "small", "high", "low", "new", "old", "good", "bad"]
    return surface.endswith("い") and any(word in lower for word in adjective_hints)


def guess_pos(expression: str, reading: str, meaning: str) -> str:
    lower = meaning.lower()
    surface = first_expression(expression)
    if surface == "する" or surface.endswith("する"):
        return "动词"
    if "する" in reading or "suru verb" in lower:
        return "する名词"
    if surface in NA_ADJECTIVES or "na-adjective" in lower or "na adjective" in lower:
        return "形容词"
    if looks_like_i_adjective(expression, meaning):
        return "形容词"
    if looks_like_verb(expression, meaning):
        return "动词"
    if expression.endswith("に") or any(word in lower for word in ["adverb", "suddenly", "often", "always", "usually"]):
        return "副词"
    if "expression" in lower or "phrase" in lower:
        return "表达"
    return "名词"


def classify_inflection_type(expression: str, reading: str, meaning: str, pos: str) -> str:
    surface = first_expression(expression)
    head = reading_head(reading)
    lower = meaning.lower()
    if pos == "する名词":
        return "する名词"
    if pos == "动词":
        if surface in {"来る", "くる"} or head == "くる":
            return "来る"
        if surface == "する" or surface.endswith("する"):
            return "する动词"
        if "expression" in lower or "phrase" in lower or ";" in expression:
            return "复合/表达型动词"
        kana_source = head or surface
        if surface.endswith("る") or kana_source.endswith("る"):
            previous = kana_source[-2] if len(kana_source) >= 2 else ""
            if surface in GODAN_RU_EXCEPTIONS:
                return "五段动词"
            if previous in I_E_KANA:
                return "一段动词"
            return "五段动词"
        if surface.endswith(("う", "く", "ぐ", "す", "つ", "ぬ", "ぶ", "む")) or kana_source.endswith(
            ("う", "く", "ぐ", "す", "つ", "ぬ", "ぶ", "む")
        ):
            return "五段动词"
        return "其他动词"
    if pos == "形容词":
        if surface in NA_ADJECTIVES or "na-adjective" in lower or "na adjective" in lower:
            return "な形容词"
        if looks_like_i_adjective(expression, meaning):
            return "い形容词"
        if "expression" in lower or "phrase" in lower:
            return "形容词表达"
        return "其他"
    if pos == "副词":
        return "副词"
    return ""


def score_scene(expression: str, meaning: str, scene_def: tuple) -> int:
    scene, _description, en_keywords, jp_keywords = scene_def
    lower = meaning.lower()
    score = 0
    for keyword in en_keywords:
        if keyword_in_chunk(keyword, lower):
            score += 3
    for keyword in jp_keywords:
        if keyword in expression:
            score += 4
    if scene == "阅读抽象词":
        if any(word in lower for word in ["concept", "state", "case", "matter", "condition"]):
            score += 1
    return score


def classify_scene(expression: str, meaning: str) -> str:
    scored = [(score_scene(expression, meaning, scene_def), scene_def[0]) for scene_def in SCENE_DEFS]
    scored.sort(key=lambda item: item[0], reverse=True)
    if scored[0][0] <= 0:
        return "阅读抽象词"
    return scored[0][1]


def classify_subcategory(scene: str, expression: str, meaning: str) -> str:
    lower = meaning.lower()
    for target_scene, keywords, subcategory in SUBCATEGORY_RULES:
        if target_scene == scene and any(keyword in lower or keyword in expression for keyword in keywords):
            return subcategory
    return "核心词"


def classify_study_domain(expression: str, meaning: str, pos: str, scene: str) -> str:
    lower = meaning.lower()
    if pos == "动词":
        return "动作动词"
    if pos in {"形容词", "副词"}:
        return "性质/状态/形容词/副词"
    if scene in {"医院/身体/生活"}:
        return "生活/身体/家庭/住所"
    if scene in {"人际沟通/情绪/态度"}:
        return "人际/沟通/情绪/态度"
    if scene in {"学校/考试/学习", "公司/职场/敬语"}:
        return "学校/考试/公司/职场/服务"
    if scene in {"交通/时间/数字", "购物/餐厅/服务"}:
        return "时间/数字/交通/购物/餐饮"
    if any(keyword in lower or keyword in expression for keyword in ["body", "home", "house", "family", "room", "身体", "家", "部屋"]):
        return "生活/身体/家庭/住所"
    if any(keyword in lower or keyword in expression for keyword in ["say", "talk", "feel", "friend", "person", "話", "言", "友", "人"]):
        return "人际/沟通/情绪/态度"
    if any(keyword in lower or keyword in expression for keyword in ["school", "work", "company", "service", "学校", "仕事", "会社"]):
        return "学校/考试/公司/职场/服务"
    if any(keyword in lower or keyword in expression for keyword in ["time", "train", "buy", "food", "price", "時間", "駅", "買", "食"]):
        return "时间/数字/交通/购物/餐饮"
    return "阅读抽象词/因果/变化/评价/比较"


def priority_for(level: str, scene: str, pos: str) -> str:
    base = LEVEL_RANK[level]
    if level == "N5":
        return "1"
    if pos in {"动词", "形容词", "副词"}:
        return str(max(1, base))
    if scene in {"阅读抽象词", "交通/时间/数字"}:
        return str(base)
    return str(base + 1)


def normalize_row(level: str, row: Mapping[str, str], translation_cache: Optional[Mapping[str, str]] = None) -> dict:
    expression = clean_text(row.get("expression", ""))
    reading = clean_text(row.get("reading", ""))
    meaning_en = clean_text(row.get("meaning", ""))
    scene = classify_scene(expression, meaning_en)
    pos = guess_pos(expression, reading, meaning_en)
    inflection_type = classify_inflection_type(expression, reading, meaning_en, pos)
    return {
        "level": level,
        "seen_in_levels": level,
        "expression": expression,
        "reading": reading,
        "meaning_en": meaning_en,
        "meaning_zh": translate_meaning(meaning_en, translation_cache),
        "pos_guess": pos,
        "inflection_type": inflection_type,
        "study_domain": classify_study_domain(expression, meaning_en, pos, scene),
        "scene": scene,
        "subcategory": classify_subcategory(scene, expression, meaning_en),
        "priority": priority_for(level, scene, pos),
        "source": f"{SOURCE_NAME}:{level.lower()}.csv",
        "needs_review": "yes",
    }


def build_entries(
    rows_by_level: Mapping[str, Iterable[Mapping[str, str]]],
    translation_cache: Optional[Mapping[str, str]] = None,
) -> List[dict]:
    by_key: Dict[tuple, dict] = {}
    seen: Dict[tuple, set] = {}
    for level in LEVELS:
        for row in rows_by_level.get(level, []):
            entry = normalize_row(level, row, translation_cache)
            if not entry["expression"] or not entry["reading"]:
                continue
            key = (entry["expression"], entry["reading"])
            seen.setdefault(key, set()).add(level)
            current = by_key.get(key)
            if current is None or LEVEL_RANK[entry["level"]] < LEVEL_RANK[current["level"]]:
                by_key[key] = entry
    entries = []
    for key, entry in by_key.items():
        levels = sorted(seen[key], key=lambda value: LEVEL_RANK[value])
        entry = dict(entry)
        entry["seen_in_levels"] = ",".join(levels)
        entries.append(entry)
    return sorted(entries, key=lambda item: (LEVEL_RANK[item["level"]], item["study_domain"], item["priority"], item["expression"]))


def load_raw_rows() -> Dict[str, List[dict]]:
    return {level: read_csv(RAW_DIR / f"{level.lower()}.csv") for level in LEVELS}


def load_translation_cache() -> Dict[str, str]:
    if not TRANSLATION_CACHE.exists():
        return {}
    with TRANSLATION_CACHE.open(newline="", encoding="utf-8") as handle:
        return {row["meaning_en"]: row["meaning_zh"] for row in csv.DictReader(handle) if row.get("meaning_en")}


def write_translation_cache(cache: Mapping[str, str]) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with TRANSLATION_CACHE.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["meaning_en", "meaning_zh"])
        writer.writeheader()
        for meaning_en in sorted(cache):
            writer.writerow({"meaning_en": meaning_en, "meaning_zh": cache[meaning_en]})


def collect_meaning_chunks(rows_by_level: Mapping[str, Iterable[Mapping[str, str]]]) -> List[str]:
    chunks = set()
    for rows in rows_by_level.values():
        for row in rows:
            chunks.update(split_meaning(row.get("meaning", "")))
    return sorted(chunks)


def google_translate_one(chunk: str) -> str:
    url = "https://translate.googleapis.com/translate_a/single?" + urllib.parse.urlencode(
        {"client": "gtx", "sl": "en", "tl": "zh-CN", "dt": "t", "q": chunk}
    )
    with urllib.request.urlopen(url, timeout=30) as response:
        payload = json.loads(response.read().decode("utf-8"))
    return clean_text("".join(piece[0] for piece in payload[0] if piece and piece[0])) or offline_translate_chunk(chunk) or "需校对"


def google_translate_batch(chunks: List[str], batch_size: int = 25) -> Dict[str, str]:
    translated: Dict[str, str] = {}
    for start in range(0, len(chunks), batch_size):
        batch = chunks[start : start + batch_size]
        query = "\n".join(batch)
        url = "https://translate.googleapis.com/translate_a/single?" + urllib.parse.urlencode(
            {"client": "gtx", "sl": "en", "tl": "zh-CN", "dt": "t", "q": query}
        )
        with urllib.request.urlopen(url, timeout=30) as response:
            payload = json.loads(response.read().decode("utf-8"))
        pieces = [piece[0].strip() for piece in payload[0] if piece and piece[0] is not None]
        if len(pieces) == len(batch):
            for source, zh in zip(batch, pieces):
                translated[source] = zh or offline_translate_chunk(source) or "需校对"
        else:
            for source in batch:
                translated[source] = google_translate_one(source)
    return translated


def prepare_translation_cache(
    rows_by_level: Mapping[str, Iterable[Mapping[str, str]]],
    translate_online: bool = False,
) -> Dict[str, str]:
    cache = load_translation_cache()
    chunks = collect_meaning_chunks(rows_by_level)
    for chunk in chunks:
        if chunk not in cache:
            offline = offline_translate_chunk(chunk)
            if offline:
                cache[chunk] = offline
    missing = [chunk for chunk in chunks if chunk not in cache or cache[chunk] == "需校对"]
    if translate_online and missing:
        cache.update(google_translate_batch(missing))
    if translate_online or missing != chunks:
        write_translation_cache(cache)
    return cache


def write_merged_csv(entries: List[dict]) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    target = DATA_DIR / "jlpt-n3-n4-n5.csv"
    with target.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=OUTPUT_FIELDS)
        writer.writeheader()
        writer.writerows(entries)


def clipped(entries: List[dict], limit: int = 140) -> List[dict]:
    return sorted(entries, key=lambda item: (int(item["priority"]), LEVEL_RANK[item["level"]], item["expression"]))[:limit]


def display_zh(entry: Mapping[str, str]) -> str:
    raw = clean_text(entry.get("meaning_zh", ""))
    if not raw:
        return "需校对"
    parts = []
    for part in raw.split("；"):
        part = clean_text(part)
        if not part:
            continue
        if part.startswith("待校对:"):
            translated = offline_translate_chunk(part.split(":", 1)[1].strip())
            parts.append(translated or "需校对")
        else:
            parts.append(part)
    cleaned = list(dict.fromkeys(parts))
    if not cleaned:
        return "需校对"
    return "；".join(cleaned)


def table_rows(entries: List[dict]) -> str:
    lines = ["| 日文 | 读音 | 中文 | 等级 | 优先级 |", "|---|---|---|---|---|"]
    for entry in entries:
        lines.append(
            f"| {entry['expression']} | {entry['reading']} | {display_zh(entry)} | {entry['level']} | {entry['priority']} |"
        )
    return "\n".join(lines)


def quiz(entries: List[dict], count: int = 12) -> str:
    sample = entries[:count]
    lines = ["| 题号 | 题目 | 答案 |", "|---|---|---|"]
    for index, entry in enumerate(sample, 1):
        lines.append(f"| {index} | `{entry['expression']}` 的读音和核心意思是？ | {entry['reading']}；{display_zh(entry)} |")
    return "\n".join(lines)


def page_header(title: str, objective: str, entries: List[dict]) -> str:
    counts = Counter(entry["level"] for entry in entries)
    count_text = "、".join(f"{level}: {counts[level]}" for level in LEVELS if counts[level])
    return f"""# {title}

## 1. 本页目标

{objective}

本页收录 {len(entries)} 词。等级分布：{count_text}。学习页只显示中文释义；机器翻译已生成，后续可人工复核。

## 2. 词表
"""


def page_tail(entries: List[dict]) -> str:
    return f"""

## 3. 常见搭配/例句占位

| 日文 | 搭配/例句 | 复盘重点 |
|---|---|---|
| {entries[0]['expression'] if entries else ''} | 待补：把这个词放进真实句子。 | 读音、意思、搭配 |

## 4. 小测

{quiz(entries)}

## 5. 错题归因

| 错误类型 | 处理方式 |
|---|---|
| 读音错 | 回到词表读音列，补充同音/多读音词。 |
| 意思错 | 查词典后补中文释义映射。 |
| 搭配错 | 在例句占位区补一个真实句子。 |
| 场景错 | 判断它更常出现在听力场景还是阅读抽象语境。 |
| 词性错 | 回看 `pos_guess` 对应的活用或用法。 |

## 6. Checklist

| 检查项 | 完成 |
|---|---|
| 能遮住中文说出本页 80% 词义 | [ ] |
| 能读出本页 80% 词的假名 | [ ] |
| 已把错题标成读音、意思、搭配、场景或词性问题 | [ ] |
"""


def sort_entries(entries: List[dict]) -> List[dict]:
    return sorted(
        entries,
        key=lambda item: (
            LEVEL_RANK[item["level"]],
            DOMAIN_ORDER.index(item["study_domain"]) if item["study_domain"] in DOMAIN_ORDER else 99,
            int(item["priority"]),
            item["expression"],
        ),
    )


def chunk_entries(entries: List[dict], limit: int = 150) -> List[List[dict]]:
    ordered = sort_entries(entries)
    return [ordered[start : start + limit] for start in range(0, len(ordered), limit)] or [[]]


def write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def grouped_table(entries: List[dict], include_domain: bool = False, include_type: bool = False) -> str:
    headers = ["日文", "读音", "中文", "等级"]
    if include_domain:
        headers.append("主题")
    if include_type:
        headers.append("类型")
    headers.append("优先级")
    lines = ["| " + " | ".join(headers) + " |", "|" + "|".join(["---"] * len(headers)) + "|"]
    for entry in sort_entries(entries):
        row = [entry["expression"], entry["reading"], display_zh(entry), entry["level"]]
        if include_domain:
            row.append(entry["study_domain"])
        if include_type:
            row.append(entry.get("inflection_type", ""))
        row.append(entry["priority"])
        lines.append("| " + " | ".join(row) + " |")
    return "\n".join(lines)


def render_pos_word_list(entries: List[dict]) -> str:
    counts = Counter(entry["pos_guess"] for entry in entries)
    lines = [
        "# N3/N4/N5 全量词表：按词性分类",
        "",
        "这份文档是全量词表的按词性索引。主背诵路径在 `../index.md`；这里用于查表、集中复习活用和词性。",
        "",
        "学习页只显示中文释义；机器翻译已生成，后续可人工复核。",
        "",
        "## 词性统计",
        "",
        "| 词性 | 数量 |",
        "|---|---|",
    ]
    for pos in POS_ORDER:
        if counts[pos]:
            lines.append(f"| {pos} | {counts[pos]} |")
    extra_positions = sorted(pos for pos in counts if pos not in POS_ORDER)
    for pos in extra_positions:
        lines.append(f"| {pos} | {counts[pos]} |")

    for pos in [*POS_ORDER, *extra_positions]:
        group = [entry for entry in entries if entry["pos_guess"] == pos]
        if not group:
            continue
        lines.extend(
            [
                "",
                f"## {pos}",
                "",
                f"本组 {len(group)} 词。",
                "",
            ]
        )
        if pos in {"动词", "する名词", "形容词", "副词"}:
            type_order = VERB_TYPE_ORDER if pos in {"动词", "する名词"} else ADJ_ADV_TYPE_ORDER
            groups = [(label, [entry for entry in group if entry.get("inflection_type") == label]) for label in type_order]
            groups.extend(
                (label, [entry for entry in group if entry.get("inflection_type") == label])
                for label in sorted({entry.get("inflection_type", "") for entry in group} - set(type_order) - {""})
            )
            for label, typed_entries in groups:
                if not typed_entries:
                    continue
                lines.extend(["", f"### {label}", "", grouped_table(typed_entries, include_domain=True, include_type=False)])
        else:
            lines.extend(["", grouped_table(group, include_domain=True, include_type=False)])
    return "\n".join(lines) + "\n"


def render_vocab_index(entries: List[dict]) -> str:
    domain_counts = Counter(entry["study_domain"] for entry in entries)
    lines = [
        "# JLPT N3/N4/N5 本地词表",
        "",
        "主背诵路径已经融合为一个词库：先按主题背，等级只保留在表格里作为难度参考。",
        "",
        "## 主背诵",
        "",
        "| 页面 | 用途 |",
        "|---|---|",
        "| [主题词表](study/README.md) | 按主题分页背完整 N3/N4/N5 合并词库。 |",
        "| [全量总表](all.md) | 3524 词集中查阅，保留等级列。 |",
    ]
    lines.extend(
        [
            "",
            "## 按词性查",
            "",
            "| 页面 | 用途 |",
            "|---|---|",
            "| [全量词性索引](by-pos/index.md) | 全量词表按词性和活用类型查。 |",
            "| [动词](by-pos/verbs.md) | 五段、一段、する、来る等活用类型。 |",
            "| [形容词和副词](by-pos/adjectives-adverbs.md) | い形容词、な形容词、副词。 |",
            "| [名词和表达](by-pos/nouns-expressions.md) | 名词、表达和其他词类。 |",
            "",
            "## 专项复盘",
            "",
            "| 页面 | 用途 |",
            "|---|---|",
            "| [易混汉字和读音](review/kanji-reading-confusions.md) | 同音、近形、多读音线索。 |",
            "",
            "## 主题分布",
            "",
            "| 主题 | 数量 |",
            "|---|---:|",
        ]
    )
    lines.extend(f"| {domain} | {domain_counts[domain]} |" for domain in DOMAIN_ORDER if domain_counts[domain])
    return "\n".join(lines) + "\n"


def render_study_index(entries: List[dict]) -> str:
    domain_counts = Counter(entry["study_domain"] for entry in entries)
    lines = [
        "# 主题词表",
        "",
        "这里是主背诵路径。N3/N4/N5 已融合为一个词库，等级只作为表格里的难度参考。",
        "",
        "| 主题 | 数量 | 页面 |",
        "|---|---:|---|",
    ]
    for filename, domain, title in DOMAIN_PAGE_SPECS:
        selected = [entry for entry in entries if entry["study_domain"] == domain]
        count = domain_counts[domain]
        if count <= 0:
            continue
        pages = len(chunk_entries(selected))
        link = filename if pages == 1 else filename.replace(".md", "-part-1.md")
        label = title if pages == 1 else f"{title}（{pages} 页）"
        lines.append(f"| {title} | {count} | [{label}]({link}) |")
    return "\n".join(lines) + "\n"


def render_by_pos_index(entries: List[dict]) -> str:
    counts = Counter(entry["pos_guess"] for entry in entries)
    return "\n".join(
        [
            "# 按词性查词",
            "",
            "这里是语法和查表入口，不是主背诵路径。主背诵从 `../study/README.md` 的主题入口开始。",
            "",
            "| 页面 | 覆盖范围 |",
            "|---|---|",
            f"| [动词](verbs.md) | {counts['动词'] + counts['する名词']} 词，按活用类型分组。 |",
            f"| [形容词和副词](adjectives-adverbs.md) | {counts['形容词'] + counts['副词']} 词，按形容词类型和副词分组。 |",
            f"| [名词和表达](nouns-expressions.md) | {counts['名词'] + counts['表达']} 词。 |",
            "",
        ]
    )


def render_grouped_by_inflection(title: str, entries: List[dict], order: tuple) -> str:
    lines = ["# " + title, "", "学习页只显示中文释义。", ""]
    for label in order:
        group = [entry for entry in entries if entry.get("inflection_type") == label]
        if not group:
            continue
        lines.extend(["", f"## {label}", "", f"本组 {len(group)} 词。", "", grouped_table(group, include_domain=True)])
    leftovers = [
        entry
        for entry in entries
        if entry.get("inflection_type") not in order
    ]
    if leftovers:
        lines.extend(["", "## 其他", "", grouped_table(leftovers, include_domain=True)])
    return "\n".join(lines) + "\n"


def render_nouns_expressions(entries: List[dict]) -> str:
    selected = [entry for entry in entries if entry["pos_guess"] in {"名词", "表达"}]
    lines = ["# 名词和表达", "", "名词、表达和其他非活用词。", ""]
    for pos in ("名词", "表达"):
        group = [entry for entry in selected if entry["pos_guess"] == pos]
        if group:
            lines.extend(["", f"## {pos}", "", grouped_table(group, include_domain=True)])
    return "\n".join(lines) + "\n"


def render_all_words(entries: List[dict]) -> str:
    lines = [
        "# N3/N4/N5 全量总表",
        "",
        "这是合并后的全量 Markdown 总表。等级只作为难度参考；主背诵建议从 `study/README.md` 进入。",
        "",
        grouped_table(entries, include_domain=True),
    ]
    return "\n".join(lines) + "\n"


def cleanup_old_vocab_outputs() -> None:
    for filename in OLD_VOCAB_FILES:
        path = VOCAB_DIR / filename
        if path.exists():
            path.unlink()
    for dirname in GENERATED_VOCAB_DIRS:
        path = VOCAB_DIR / dirname
        if path.exists():
            shutil.rmtree(path)


def write_study_pages(entries: List[dict]) -> None:
    VOCAB_DIR.mkdir(parents=True, exist_ok=True)
    cleanup_old_vocab_outputs()
    write_text(VOCAB_DIR / "index.md", render_vocab_index(entries))
    write_text(VOCAB_DIR / "all.md", render_all_words(entries))

    study_dir = VOCAB_DIR / "study"
    write_text(study_dir / "README.md", render_study_index(entries))
    for filename, domain, title in DOMAIN_PAGE_SPECS:
        selected = [entry for entry in entries if entry["study_domain"] == domain]
        for index, chunk in enumerate(chunk_entries(selected), 1):
            if not chunk:
                continue
            target_name = filename if len(selected) <= 150 else filename.replace(".md", f"-part-{index}.md")
            body = page_header(title, f"按主题背：{domain}。表格保留等级列，只作难度参考。", chunk)
            body += "\n" + table_rows(chunk) + page_tail(chunk)
            write_text(study_dir / target_name, body)

    by_pos_dir = VOCAB_DIR / "by-pos"
    write_text(by_pos_dir / "index.md", render_pos_word_list(entries))
    write_text(
        by_pos_dir / "verbs.md",
        render_grouped_by_inflection(
            "动词",
            [entry for entry in entries if entry["pos_guess"] in {"动词", "する名词"}],
            VERB_TYPE_ORDER,
        ),
    )
    write_text(
        by_pos_dir / "adjectives-adverbs.md",
        render_grouped_by_inflection(
            "形容词和副词",
            [entry for entry in entries if entry["pos_guess"] in {"形容词", "副词"}],
            ADJ_ADV_TYPE_ORDER,
        ),
    )
    write_text(by_pos_dir / "nouns-expressions.md", render_nouns_expressions(entries))

    confusions = build_confusion_entries(entries)
    kanji_body = page_header("易混汉字和读音专项", "按同音、近形、多读音和自他动词线索做专项复盘。", confusions)
    kanji_body += "\n" + table_rows(confusions) + page_tail(confusions)
    write_text(VOCAB_DIR / "review" / "kanji-reading-confusions.md", kanji_body)


def build_confusion_entries(entries: List[dict]) -> List[dict]:
    by_reading: Dict[str, List[dict]] = {}
    by_first_char: Dict[str, List[dict]] = {}
    for entry in entries:
        if re.search(r"[\u4e00-\u9fff]", entry["expression"]):
            by_reading.setdefault(entry["reading"], []).append(entry)
            by_first_char.setdefault(entry["expression"][0], []).append(entry)
    selected = []
    for group in list(by_reading.values()) + list(by_first_char.values()):
        if len(group) < 2:
            continue
        for entry in sorted(group, key=lambda item: (LEVEL_RANK[item["level"]], item["expression"])):
            selected.append(entry)
    unique = {}
    for entry in selected:
        unique[(entry["expression"], entry["reading"])] = entry
    return clipped(list(unique.values()), 150)


def write_data_readme(entries: List[dict]) -> None:
    counts = Counter(entry["level"] for entry in entries)
    domains = Counter(entry["study_domain"] for entry in entries)
    lines = [
        "# JLPT N3/N4/N5 本地词库",
        "",
        "数据源：open-anki-jlpt-decks，MIT License。",
        f"固定来源 commit：`{SOURCE_COMMIT}`。",
        "",
        "JLPT 官方不公布新版考试的词汇清单，本目录只作为备考词库，不是官方范围。",
        "",
        "## 文件",
        "",
        "- `raw/open-anki-jlpt-decks/n3.csv`、`n4.csv`、`n5.csv`：原始 CSV。",
        "- `jlpt-n3-n4-n5.csv`：合并、去重、分类后的本地词库。",
        "- `../../vocab/index.md`：Markdown 词表总入口。",
        "- `../../vocab/study/`：融合 N3/N4/N5 后按主题拆分的主背诵页。",
        "- `../../vocab/all.md`：合并后的全量 Markdown 总表。",
        "- `../../vocab/by-pos/`：按词性和活用类型分组的查表页。",
        "- `../../vocab/review/`：专项复盘页。",
        "- Markdown 学习页只展示中文释义；英文源释义只留在 CSV 内部用于校对。",
        "",
        "## 统计",
        "",
        f"- 合并去重后：{len(entries)} 词。",
        *[f"- {level}: {counts[level]} 词。" for level in LEVELS if counts[level]],
        "",
        "## 主题分布",
        "",
        "| 主题 | 数量 |",
        "|---|---|",
    ]
    lines.extend(f"| {domain} | {domains[domain]} |" for domain in DOMAIN_ORDER if domains[domain])
    lines.extend(
        [
            "",
            "## 字段说明",
            "",
            "| 字段 | 含义 |",
            "|---|---|",
            "| `level` | 去重后的最低等级，N5 优先于 N4，N4 优先于 N3。 |",
            "| `seen_in_levels` | 原始来源里出现过的等级。 |",
            "| `meaning_en` | 原始英文释义。 |",
            "| `meaning_zh` | 批量生成中文释义，必须允许后续人工校对。 |",
            "| `pos_guess` | 规则推断的词性。 |",
            "| `inflection_type` | 动词、形容词、副词等的细分类型。 |",
            "| `study_domain` | 主背诵路径使用的统一主题。 |",
            "| `scene` | 保留的旧场景参考字段，不再作为 Markdown 主结构。 |",
            "| `needs_review` | 中文释义和分类是否需要校对；当前默认 `yes`。 |",
        ]
    )
    (DATA_DIR / "README.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_index(entries: List[dict]) -> None:
    counts = Counter(entry["level"] for entry in entries)
    domains = Counter(entry["study_domain"] for entry in entries)
    page_links = [
        ("词表总入口", "vocab/index.md", "从这里进入主题词表、总表、词性和专项复盘。"),
        ("主题词表", "vocab/study/README.md", "融合 N3/N4/N5 后按主题分页背。"),
        ("全量总表", "vocab/all.md", "3524 词集中查阅，保留等级列。"),
        ("按词性查词", "vocab/by-pos/index.md", "全量词表按词性和活用类型查。"),
        ("动词", "vocab/by-pos/verbs.md", "五段、一段、する、来る等活用类型。"),
        ("形容词和副词", "vocab/by-pos/adjectives-adverbs.md", "い形容词、な形容词、副词。"),
        ("名词和表达", "vocab/by-pos/nouns-expressions.md", "名词、表达和其他非活用词。"),
        ("易混汉字和读音专项", "vocab/review/kanji-reading-confusions.md", "集中处理同音、多读音和近形词。"),
    ]
    lines = [
        "# N3/N4/N5 词汇和汉字：统一入口",
        "",
        "结论：这里不是官方词表。JLPT 新版考试不公布完整词汇范围，本仓库使用开源 CSV 做本地备考词库。主背诵路径已经融合为一个词库，等级只作为难度参考保留在表格里。",
        "",
        "## 1. 本地词库统计",
        "",
        f"- 合并去重后：{len(entries)} 词。",
        *[f"- {level}: {counts[level]} 词。" for level in LEVELS if counts[level]],
        "- 数据源：`data/vocab/raw/open-anki-jlpt-decks/*.csv`。",
        "- 合并结果：`data/vocab/jlpt-n3-n4-n5.csv`。",
        "- 学习页只显示中文释义；机器翻译已生成，后续可人工复核。",
        "- CSV 内部保留英文源释义，`needs_review=yes` 表示需要后续校对。",
        "",
        "## 2. 入口",
        "",
        "| 学习页 | 用途 |",
        "|---|---|",
    ]
    lines.extend(f"| [{title}]({path}) | {purpose} |" for title, path, purpose in page_links)
    lines.extend(
        [
            "",
            "## 3. 主题分布",
            "",
            "| 主题 | 数量 |",
            "|---|---|",
        ]
    )
    lines.extend(f"| {domain} | {domains[domain]} |" for domain in DOMAIN_ORDER if domains[domain])
    lines.extend(
        [
            "",
            "## 4. 少量高频例子",
            "",
            "| 场景 | 词汇 | 复习重点 |",
            "|---|---|---|",
            "| 学校 | 授業、講義、課題、提出、休講 | 和听力里的通知、延期、提交一起背 |",
            "| 公司 | 会議、資料、担当、報告、連絡 | 和职场敬语、电话、安排一起背 |",
            "| 交通 | 電車、乗り換え、改札、片道、往復 | 和时间、站台、修正信息一起背 |",
            "| 购物餐饮 | 予約、注文、会計、返品、交換 | 和请求、拒绝、服务表达一起背 |",
            "| 阅读抽象 | 理由、結果、影響、変化、比較 | 和原因、转折、评价、作者态度一起背 |",
            "",
            "## 5. 易错点",
            "",
            "| 易错点 | 正确做法 |",
            "|---|---|",
            "| 机器翻译别盲信 | 背词时先用中文释义，复盘时修正明显不顺的词。 |",
            "| 只看等级 | N3 默认吃掉 N4/N5 地基，要按主题混合复习。 |",
            "| 不背搭配 | 每个错词至少补一个例句或固定搭配。 |",
            "| 自他动词不分 | 回到 `vocab/by-pos/verbs.md` 和 `03-verbs.md`。 |",
            "| 汉字只记一个读音 | 回到 `vocab/review/kanji-reading-confusions.md` 做专项。 |",
            "",
            "## 6. 本章 Checklist",
            "",
            "| 检查项 | 完成 |",
            "|---|---|",
            "| 已知道本仓库词库不是官方范围 | [ ] |",
            "| 已能从本页进入主题词表和全量总表 | [ ] |",
            "| 已按主题而不是五十音开始背词 | [ ] |",
            "| 已把词汇错题归因到读音、意思、搭配、场景或词性 | [ ] |",
        ]
    )
    (ROOT / "06-vocab-kanji.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def check(entries: List[dict]) -> int:
    missing_raw = [str(RAW_DIR / f"{level.lower()}.csv") for level in LEVELS if not (RAW_DIR / f"{level.lower()}.csv").exists()]
    if missing_raw:
        print("missing raw files:", ", ".join(missing_raw), file=sys.stderr)
        return 1
    problems = []
    for index, entry in enumerate(entries, 1):
        for field in ["expression", "reading", "level", "study_domain", "scene", "meaning_en"]:
            if not entry.get(field):
                problems.append(f"row {index} missing {field}")
    if problems:
        print("\n".join(problems[:20]), file=sys.stderr)
        return 1
    level_counts = Counter(entry["level"] for entry in entries)
    scene_counts = Counter(entry["scene"] for entry in entries)
    domain_counts = Counter(entry["study_domain"] for entry in entries)
    print("raw counts:")
    for level in LEVELS:
        print(f"  {level}: {len(read_csv(RAW_DIR / (level.lower() + '.csv')))}")
    print(f"merged unique: {len(entries)}")
    print("level counts:")
    for level in LEVELS:
        print(f"  {level}: {level_counts[level]}")
    print("scene counts:")
    for scene, count in scene_counts.most_common():
        print(f"  {scene}: {count}")
    print("study domain counts:")
    for domain in DOMAIN_ORDER:
        print(f"  {domain}: {domain_counts[domain]}")
    return 0


def build(force_download: bool = False, translate_online: bool = False) -> List[dict]:
    download_raw(force=force_download)
    rows = load_raw_rows()
    translation_cache = prepare_translation_cache(rows, translate_online=translate_online)
    entries = build_entries(rows, translation_cache=translation_cache)
    write_merged_csv(entries)
    write_data_readme(entries)
    write_study_pages(entries)
    write_index(entries)
    return entries


def main() -> int:
    parser = argparse.ArgumentParser(description="Build local JLPT vocabulary data and Markdown study pages.")
    parser.add_argument("--check", action="store_true", help="validate generated vocabulary data")
    parser.add_argument("--force-download", action="store_true", help="download raw CSV files even when present")
    parser.add_argument("--translate-online", action="store_true", help="fill missing Chinese translations with online machine translation")
    args = parser.parse_args()

    entries = build(force_download=args.force_download, translate_online=args.translate_online)
    if args.check:
        return check(entries)
    print(f"built {len(entries)} vocabulary entries")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
