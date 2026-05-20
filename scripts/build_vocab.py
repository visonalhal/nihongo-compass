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
ZH_OVERRIDES = DATA_DIR / "zh-overrides.csv"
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
    "semantic_group",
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
    "自然/动物/天气/物品",
    "方位/数量/助数词",
)
DOMAIN_PAGE_SPECS = [
    ("01-life-body-home.md", "生活/身体/家庭/住所", "生活、身体、家庭、住所"),
    ("02-people-communication-emotion.md", "人际/沟通/情绪/态度", "人际、沟通、情绪、态度"),
    ("03-school-work-service.md", "学校/考试/公司/职场/服务", "学校、考试、公司、职场、服务"),
    ("04-time-transport-shopping-food.md", "时间/数字/交通/购物/餐饮", "时间、数字、交通、购物、餐饮"),
    ("05-actions-verbs.md", "动作动词", "动作动词"),
    ("06-qualities-adjectives-adverbs.md", "性质/状态/形容词/副词", "性质、状态、形容词、副词"),
    ("07-reading-abstract.md", "阅读抽象词/因果/变化/评价/比较", "阅读抽象词、因果、变化、评价、比较"),
    ("08-nature-weather-things.md", "自然/动物/天气/物品", "自然、动物、天气、物品"),
    ("09-direction-quantity-counters.md", "方位/数量/助数词", "方位、数量、助数词"),
]
DOMAIN_SLUGS = {domain: filename for filename, domain, _title in DOMAIN_PAGE_SPECS}
SEMANTIC_GROUP_ORDER = {
    "生活/身体/家庭/住所": ("家族称谓", "身体部位", "医疗健康", "住所房间", "家务日用品", "方位位置", "其他生活"),
    "人际/沟通/情绪/态度": ("称呼人物", "关系交往", "说话沟通", "情绪感受", "态度评价", "记忆思考", "其他人际"),
    "学校/考试/公司/职场/服务": ("学校场所", "学生教师", "课程学习", "考试作业", "公司组织", "职业身份", "会议业务", "电话邮政服务", "其他职场服务"),
    "时间/数字/交通/购物/餐饮": ("时间日期", "数字数量", "价格金钱", "交通移动", "购物商品", "饮食餐厅", "衣物穿戴", "其他消费交通"),
    "动作动词": ("移动到达", "出入放置", "穿戴生活", "说话交流", "感知认知", "给予取得", "制作工作", "变化开始结束", "情绪反应", "其他动作"),
    "性质/状态/形容词/副词": ("い形容词", "な形容词", "程度副词", "频率时间副词", "方式状态副词", "评价状态", "其他性质状态"),
    "阅读抽象词/因果/变化/评价/比较": ("原因结果", "变化增减", "比较差异", "判断评价", "方法条件", "社会文化", "组织制度", "数量范围", "抽象状态", "其他抽象"),
    "自然/动物/天气/物品": ("动物", "天气自然", "植物", "物品工具", "其他自然物品"),
    "方位/数量/助数词": ("方位位置", "数字数量", "助数词", "范围顺序", "其他方位数量"),
}
SEMANTIC_GROUP_RANK = {
    domain: {group: index for index, group in enumerate(groups)}
    for domain, groups in SEMANTIC_GROUP_ORDER.items()
}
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
    "明るい",
    "うるさい",
}
I_ADJECTIVE_FALSE_POSITIVES = {"お手洗い", "はい", "下さい", "嫌い", "きれい", "綺麗"}
BUILTIN_ZH_OVERRIDES = {
    "妹": "妹妹",
    "弟": "弟弟",
    "おじいさん": "祖父；老爷爷",
    "おばあさん": "祖母；老奶奶",
    "お風呂": "浴室；洗澡",
    "バス": "公交车；巴士",
    "走る": "跑；行驶",
    "駆ける": "跑；奔跑",
    "戻る": "返回；回到原处",
    "死ぬ": "死；死亡",
    "背中": "背部；后背",
    "帰宅": "回家",
    "帰り": "回程；归途",
    "具体": "具体",
    "手段": "手段；方法",
    "方法": "方法；办法",
    "具合": "情况；状态；身体状况",
    "状態": "状态",
    "現状": "现状",
    "症状": "症状",
    "調子": "状态；情况；语调",
    "景気": "经济状况；景气",
    "格": "等级；资格；格",
    "刑事": "刑事；刑警",
    "器用": "灵巧；手巧",
    "経由": "经由；经过",
    "便": "航班；班次；便利",
    "後ろ": "后面；后方",
    "裏": "背面；反面；里面",
    "鼠": "老鼠",
    "細かい": "细小；详细",
    "記録": "记录",
    "国家": "国家",
    "国民": "国民；公民",
    "国": "国家；故乡",
    "国会": "国会；议会",
    "議会": "议会；国会",
    "議員": "议员",
    "国境": "国境；边境",
    "郡": "郡；地区",
    "高校生": "高中生",
    "姉妹": "姐妹",
    "従兄弟": "表兄弟；堂兄弟",
    "従姉妹": "表姐妹；堂姐妹",
    "鳥": "鸟",
    "そば": "旁边；附近",
    "大丈夫": "没关系；不要紧",
    "お弁当": "便当",
    "お皿": "盘子",
    "お腹": "肚子",
    "かばん": "包",
    "おまわりさん": "警察",
    "あそこ": "那里；那个地方",
    "あちら": "那边；那位",
    "あっち": "那边",
    "ここ": "这里；这个地方",
    "こちら": "这边；这位",
    "こっち": "这边",
    "そこ": "那里；那个地方",
    "そちら": "那边；您那里",
    "そっち": "那边",
    "これ": "这个",
    "それ": "那个",
    "あれ": "那个",
    "上": "上面；在上方",
    "下": "下面；在下方",
    "前": "前面；以前",
    "右": "右边",
    "左": "左边",
    "向こう": "对面；那边",
    "外": "外面",
    "明るい": "明亮；开朗",
    "うるさい": "吵闹；烦人",
    "～個": "个；小物品量词",
    "～冊": "册；书本量词",
    "～匹": "匹；小动物量词",
    "～台": "台；车辆/机器量词",
    "～杯": "杯；杯数量词",
    "～枚": "张；薄片量词",
    "～階": "层；楼层量词",
    "～人": "人；人数/国籍后缀",
    "～軒": "户；栋；房屋量词",
    "～敗": "败；失败次数",
    "～中": "正在……；……之中",
}
FAMILY_EXPRESSIONS = {
    "おじいさん",
    "おばあさん",
    "お兄さん",
    "お姉さん",
    "お母さん",
    "お父さん",
    "兄",
    "姉",
    "妹",
    "弟",
    "母",
    "父",
    "祖母",
    "祖父",
    "母親",
    "父親",
    "家族",
    "家庭",
    "一家",
    "兄弟",
    "姉妹",
    "従兄弟",
    "従姉妹",
    "両親",
    "親",
    "子供",
}
COUNTER_EXPRESSIONS = {
    "～個",
    "～冊",
    "～匹",
    "～台",
    "～杯",
    "～枚",
    "～階",
    "～人",
    "～軒",
    "～敗",
    "～番",
    "～回",
    "～度",
    "～本",
    "～つ",
}
DIRECTION_EXPRESSIONS = {
    "後ろ",
    "裏",
    "前",
    "後",
    "右",
    "左",
    "上",
    "下",
    "中",
    "外",
    "向こう",
    "隣",
    "側",
    "そば",
    "辺り",
    "周り",
    "ここ",
    "そこ",
    "あそこ",
    "こちら",
    "そちら",
    "あちら",
    "こっち",
    "そっち",
    "あっち",
    "これ",
    "それ",
    "あれ",
}
ANIMAL_NATURE_EXPRESSIONS = {
    "鼠",
    "鳥",
    "犬",
    "猫",
    "牛",
    "馬",
    "魚",
    "虫",
    "森",
    "林",
    "木",
    "花",
    "草",
    "空",
    "海",
    "山",
    "川",
    "雨",
    "雪",
    "風",
    "雲",
}
PROFESSION_EXPRESSIONS = {
    "医者",
    "歯医者",
    "医師",
    "博士",
    "先生",
    "教師",
    "公務員",
    "運転手",
    "歌手",
    "作家",
    "助手",
    "店員",
    "課長",
    "部長",
    "社長",
    "主婦",
}
BODY_PART_EXPRESSIONS = {
    "体",
    "身体",
    "頭",
    "顔",
    "手",
    "足",
    "脚",
    "足; 脚",
    "腕",
    "背中",
    "歯",
    "全身",
    "髪の毛",
    "身",
    "身長",
    "体温",
    "体重",
}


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


def text_has_any(expression: str, meaning: str, keywords: Iterable[str]) -> bool:
    lower = meaning.lower()
    return any(keyword in expression or keyword_in_chunk(keyword.lower(), lower) for keyword in keywords)


def offline_translate_chunk(chunk: str) -> str:
    if chunk in EXACT_ZH:
        return EXACT_ZH[chunk]
    found = [zh for keyword, zh in KEYWORD_ZH if keyword_in_chunk(keyword, chunk)]
    if found:
        return "、".join(dict.fromkeys(found))
    return ""


def zh_key(expression: str, reading: str) -> str:
    return f"{clean_text(expression)}\t{clean_text(reading)}"


def load_zh_overrides() -> Dict[str, str]:
    overrides = {}
    if not ZH_OVERRIDES.exists():
        return overrides
    with ZH_OVERRIDES.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            expression = clean_text(row.get("expression", ""))
            reading = clean_text(row.get("reading", ""))
            meaning_zh = clean_text(row.get("meaning_zh", ""))
            if expression and reading and meaning_zh:
                overrides[zh_key(expression, reading)] = meaning_zh
    return overrides


def is_suspicious_zh(meaning_en: str, meaning_zh: str) -> bool:
    en = clean_text(meaning_en).lower()
    zh = clean_text(meaning_zh)
    if not zh:
        return True
    if re.search(r"[A-Za-z]{3,}", zh):
        return True
    if len(zh) > 80:
        return True
    if "镜子不当行为" in zh or "守财奴悲惨" in zh:
        return True
    if "counter" in en and "柜台" in zh:
        return True
    if "to run" in en and zh == "运行":
        return True
    if ("back" in en or "behind" in en or "rear" in en) and "回来" in zh:
        return True
    if "mouse" in en and "鼠标" in zh:
        return True
    if "means" in en and "意味着" in zh:
        return True
    if "concrete" in en and "混凝土" in zh:
        return True
    if "diet" in en and "饮食" in zh:
        return True
    return False


def clean_translation_or_review(meaning_en: str, meaning_zh: str) -> str:
    return "待补中文" if is_suspicious_zh(meaning_en, meaning_zh) else clean_text(meaning_zh)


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
    result = "；".join(dict.fromkeys(parts)) or "待补中文"
    return clean_translation_or_review(meaning, result)


def translate_entry(
    expression: str,
    reading: str,
    meaning: str,
    translation_cache: Optional[Mapping[str, str]] = None,
    zh_overrides: Optional[Mapping[str, str]] = None,
) -> str:
    surface = first_expression(expression)
    keyed = zh_key(expression, reading)
    if surface in BUILTIN_ZH_OVERRIDES:
        return BUILTIN_ZH_OVERRIDES[surface]
    if zh_overrides and keyed in zh_overrides:
        return clean_translation_or_review(meaning, zh_overrides[keyed])
    return translate_meaning(meaning, translation_cache)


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
    surface = first_expression(expression)
    if pos == "动词":
        return "动作动词"
    if pos in {"形容词", "副词"}:
        return "性质/状态/形容词/副词"
    if surface in {"大丈夫"}:
        return "性质/状态/形容词/副词"
    if surface in {"お弁当"}:
        return "时间/数字/交通/购物/餐饮"
    if surface in {"お腹"}:
        return "生活/身体/家庭/住所"
    if surface in {"おまわりさん"}:
        return "学校/考试/公司/职场/服务"
    if surface in {"お皿", "かばん"}:
        return "自然/动物/天气/物品"
    if surface in COUNTER_EXPRESSIONS or keyword_in_chunk("counter", lower):
        return "方位/数量/助数词"
    if surface in DIRECTION_EXPRESSIONS or text_has_any(expression, meaning, ["behind", "rear", "direction", "above", "below"]):
        return "方位/数量/助数词"
    if surface in FAMILY_EXPRESSIONS or text_has_any(expression, meaning, ["mother", "father", "sister", "brother", "cousin", "family", "parent"]):
        return "生活/身体/家庭/住所"
    if surface in BODY_PART_EXPRESSIONS or text_has_any(expression, meaning, ["body", "head", "face", "foot", "leg", "arm", "back of body", "tooth"]):
        return "生活/身体/家庭/住所"
    if surface in ANIMAL_NATURE_EXPRESSIONS or text_has_any(expression, meaning, ["animal", "mouse", "rat", "bird", "dog", "cat", "weather", "rain", "snow", "wind", "tree", "flower"]):
        return "自然/动物/天气/物品"
    if surface in {"国家", "国民", "国境", "制度", "組織", "団体", "政府", "具体", "手段"} or text_has_any(expression, meaning, ["state", "country", "nation", "citizen", "system", "organization"]):
        return "阅读抽象词/因果/变化/评价/比较"
    if surface in PROFESSION_EXPRESSIONS and surface not in {"医者", "歯医者", "医師", "博士"}:
        return "学校/考试/公司/职场/服务"
    if scene in {"医院/身体/生活"}:
        return "生活/身体/家庭/住所"
    if scene in {"人际沟通/情绪/态度"}:
        return "人际/沟通/情绪/态度"
    if scene in {"学校/考试/学习", "公司/职场/敬语"}:
        return "学校/考试/公司/职场/服务"
    if scene in {"交通/时间/数字", "购物/餐厅/服务"}:
        return "时间/数字/交通/购物/餐饮"
    if text_has_any(expression, meaning, ["home", "house", "room", "身体", "部屋", "住所"]):
        return "生活/身体/家庭/住所"
    if text_has_any(expression, meaning, ["say", "talk", "feel", "friend", "話", "言", "友"]):
        return "人际/沟通/情绪/态度"
    if text_has_any(expression, meaning, ["school", "work", "company", "service", "学校", "仕事", "会社"]):
        return "学校/考试/公司/职场/服务"
    if text_has_any(expression, meaning, ["time", "train", "buy", "food", "price", "時間", "駅", "買", "食"]):
        return "时间/数字/交通/购物/餐饮"
    return "阅读抽象词/因果/变化/评价/比较"


def classify_semantic_group(expression: str, reading: str, meaning: str, pos: str, inflection_type: str, study_domain: str) -> str:
    surface = first_expression(expression)
    lower = meaning.lower()
    if study_domain == "生活/身体/家庭/住所":
        if surface in FAMILY_EXPRESSIONS or text_has_any(expression, meaning, ["mother", "father", "sister", "brother", "grandfather", "grandmother", "cousin", "family", "parent"]):
            return "家族称谓"
        if text_has_any(expression, meaning, ["hospital", "doctor", "medicine", "illness", "health", "病院", "医者", "薬", "病気", "健康", "手術", "退院", "回復"]):
            return "医疗健康"
        if text_has_any(expression, meaning, ["right", "left", "direction", "右", "左", "向こう"]):
            return "方位位置"
        if text_has_any(expression, meaning, ["home", "house", "room", "address", "rent", "家", "宅", "部屋", "住所", "住宅", "居間", "家賃"]):
            return "住所房间"
        if text_has_any(expression, meaning, ["bath", "clean", "towel", "furniture", "housework", "風呂", "掃除", "タオル", "家具", "家事"]):
            return "家务日用品"
        if surface in BODY_PART_EXPRESSIONS or text_has_any(expression, meaning, ["body", "head", "face", "foot", "leg", "arm", "back", "tooth"]):
            return "身体部位"
        return "其他生活"
    if study_domain == "人际/沟通/情绪/态度":
        if text_has_any(expression, meaning, ["person", "people", "child", "guest", "人", "方", "子"]):
            return "称呼人物"
        if text_has_any(expression, meaning, ["friend", "relationship", "invite", "meet", "友", "仲", "誘", "会"]):
            return "关系交往"
        if text_has_any(expression, meaning, ["say", "talk", "speak", "tell", "ask", "言", "話", "聞", "質問"]):
            return "说话沟通"
        if text_has_any(expression, meaning, ["happy", "sad", "angry", "worry", "feel", "嬉", "悲", "怒", "心配", "気持"]):
            return "情绪感受"
        if text_has_any(expression, meaning, ["like", "hate", "opinion", "attitude", "好", "嫌", "意見"]):
            return "态度评价"
        if text_has_any(expression, meaning, ["think", "remember", "forget", "思", "覚", "忘"]):
            return "记忆思考"
        return "其他人际"
    if study_domain == "学校/考试/公司/职场/服务":
        if surface in {"先生", "学生", "生徒", "留学生", "大学生", "高校生"} or text_has_any(expression, meaning, ["teacher", "student", "professor"]):
            return "学生教师"
        if text_has_any(expression, meaning, ["school", "university", "library", "office", "学校", "大学", "図書館", "事務所", "研究室"]):
            return "学校场所"
        if text_has_any(expression, meaning, ["class", "lesson", "lecture", "study", "practice", "education", "授業", "講義", "勉強", "練習", "教育", "研究"]):
            return "课程学习"
        if text_has_any(expression, meaning, ["exam", "test", "homework", "answer", "question", "試験", "宿題", "答", "質問", "点"]):
            return "考试作业"
        if text_has_any(expression, meaning, ["company", "department", "president", "会社", "社長", "課長", "部長", "組織"]):
            return "公司组织"
        if surface in PROFESSION_EXPRESSIONS or text_has_any(expression, meaning, ["worker", "servant", "driver", "singer", "writer", "clerk", "職員"]):
            return "职业身份"
        if text_has_any(expression, meaning, ["meeting", "business", "report", "plan", "会議", "仕事", "予定", "計画", "用事", "報告"]):
            return "会议业务"
        if text_has_any(expression, meaning, ["phone", "mail", "post", "service", "電話", "郵便", "受付", "客"]):
            return "电话邮政服务"
        return "其他职场服务"
    if study_domain == "时间/数字/交通/购物/餐饮":
        if text_has_any(expression, meaning, ["time", "day", "week", "month", "year", "hour", "minute", "時間", "日", "週", "月", "年", "分"]):
            return "时间日期"
        if text_has_any(expression, meaning, ["number", "count", "how many", "番", "数", "一", "二", "三"]):
            return "数字数量"
        if text_has_any(expression, meaning, ["price", "money", "yen", "pay", "円", "値段", "金", "払"]):
            return "价格金钱"
        if text_has_any(expression, meaning, ["train", "station", "bus", "car", "traffic", "travel", "駅", "電車", "車", "交通", "旅行", "乗"]):
            return "交通移动"
        if text_has_any(expression, meaning, ["buy", "sell", "shop", "store", "goods", "product", "買", "売", "店", "商品"]):
            return "购物商品"
        if text_has_any(expression, meaning, ["food", "meal", "restaurant", "drink", "eat", "bread", "tea", "食", "飲", "料理", "パン", "茶"]):
            return "饮食餐厅"
        if text_has_any(expression, meaning, ["clothes", "shirt", "wear", "服", "シャツ", "着"]):
            return "衣物穿戴"
        return "其他消费交通"
    if study_domain == "动作动词":
        if text_has_any(expression, meaning, ["go", "come", "arrive", "return", "walk", "run", "move", "行", "来", "着", "帰", "歩", "走", "動"]):
            return "移动到达"
        if text_has_any(expression, meaning, ["enter", "leave", "put", "place", "open", "close", "入", "出", "置", "開", "閉"]):
            return "出入放置"
        if text_has_any(expression, meaning, ["wear", "bathe", "sleep", "wash", "穿", "浴", "寝", "洗", "脱"]):
            return "穿戴生活"
        if text_has_any(expression, meaning, ["say", "speak", "ask", "call", "tell", "言", "話", "聞", "呼", "頼"]):
            return "说话交流"
        if text_has_any(expression, meaning, ["see", "look", "hear", "think", "know", "understand", "remember", "見", "思", "知", "分", "覚"]):
            return "感知认知"
        if text_has_any(expression, meaning, ["give", "receive", "take", "get", "borrow", "lend", "buy", "sell", "上げ", "取", "借", "貸", "買", "売"]):
            return "给予取得"
        if text_has_any(expression, meaning, ["make", "work", "write", "read", "teach", "study", "作", "働", "書", "読", "教", "習"]):
            return "制作工作"
        if text_has_any(expression, meaning, ["change", "start", "finish", "increase", "decrease", "become", "始", "終", "変", "増", "減", "なる"]):
            return "变化开始结束"
        if text_has_any(expression, meaning, ["happy", "angry", "worry", "surprised", "困", "怒", "驚", "喜"]):
            return "情绪反应"
        return "其他动作"
    if study_domain == "性质/状态/形容词/副词":
        if surface in {"大丈夫"}:
            return "评价状态"
        if inflection_type == "い形容词":
            return "い形容词"
        if inflection_type == "な形容词":
            return "な形容词"
        if text_has_any(expression, meaning, ["very", "much", "more", "程度", "かなり", "とても"]):
            return "程度副词"
        if text_has_any(expression, meaning, ["often", "always", "usually", "suddenly", "time", "いつも", "よく", "急"]):
            return "频率时间副词"
        if pos == "副词":
            return "方式状态副词"
        if text_has_any(expression, meaning, ["good", "bad", "important", "necessary", "possible", "良", "悪", "大切", "必要"]):
            return "评价状态"
        return "其他性质状态"
    if study_domain == "阅读抽象词/因果/变化/评价/比较":
        if text_has_any(expression, meaning, ["reason", "cause", "result", "effect", "理由", "原因", "結果", "影響"]):
            return "原因结果"
        if text_has_any(expression, meaning, ["change", "increase", "decrease", "変", "増", "減"]):
            return "变化增减"
        if text_has_any(expression, meaning, ["compare", "difference", "same", "違", "比", "同"]):
            return "比较差异"
        if text_has_any(expression, meaning, ["opinion", "evaluate", "important", "necessary", "意味", "意見", "評価", "重要", "必要"]):
            return "判断评价"
        if text_has_any(expression, meaning, ["method", "condition", "case", "方法", "条件", "場合"]):
            return "方法条件"
        if text_has_any(expression, meaning, ["society", "culture", "社会", "文化"]):
            return "社会文化"
        if text_has_any(expression, meaning, ["organization", "system", "country", "団体", "制度", "国家"]):
            return "组织制度"
        if text_has_any(expression, meaning, ["number", "amount", "range", "数量", "範囲", "全"]):
            return "数量范围"
        if text_has_any(expression, meaning, ["state", "condition", "thing", "matter", "状態", "様子", "事"]):
            return "抽象状态"
        return "其他抽象"
    if study_domain == "自然/动物/天气/物品":
        if surface in {"鼠", "鳥", "犬", "猫", "牛", "馬", "魚", "虫"} or text_has_any(expression, meaning, ["animal", "mouse", "rat", "bird", "dog", "cat"]):
            return "动物"
        if text_has_any(expression, meaning, ["weather", "rain", "snow", "wind", "sky", "雨", "雪", "風", "空", "雲"]):
            return "天气自然"
        if text_has_any(expression, meaning, ["tree", "flower", "grass", "木", "花", "草"]):
            return "植物"
        if surface in {"お皿", "かばん"} or text_has_any(expression, meaning, ["tool", "machine", "thing", "object", "bag", "plate", "dish", "道具", "機械", "物"]):
            return "物品工具"
        return "其他自然物品"
    if study_domain == "方位/数量/助数词":
        if surface in COUNTER_EXPRESSIONS or keyword_in_chunk("counter", lower):
            return "助数词"
        if surface in DIRECTION_EXPRESSIONS or text_has_any(expression, meaning, ["behind", "rear", "direction", "above", "below"]):
            return "方位位置"
        if text_has_any(expression, meaning, ["number", "amount", "many", "few", "count", "数", "量"]):
            return "数字数量"
        if text_has_any(expression, meaning, ["order", "rank", "range", "first", "last", "番", "順"]):
            return "范围顺序"
        return "其他方位数量"
    return "其他"


def priority_for(level: str, scene: str, pos: str) -> str:
    base = LEVEL_RANK[level]
    if level == "N5":
        return "1"
    if pos in {"动词", "形容词", "副词"}:
        return str(max(1, base))
    if scene in {"阅读抽象词", "交通/时间/数字"}:
        return str(base)
    return str(base + 1)


def normalize_row(
    level: str,
    row: Mapping[str, str],
    translation_cache: Optional[Mapping[str, str]] = None,
    zh_overrides: Optional[Mapping[str, str]] = None,
) -> dict:
    expression = clean_text(row.get("expression", ""))
    reading = clean_text(row.get("reading", ""))
    meaning_en = clean_text(row.get("meaning", ""))
    scene = classify_scene(expression, meaning_en)
    pos = guess_pos(expression, reading, meaning_en)
    inflection_type = classify_inflection_type(expression, reading, meaning_en, pos)
    study_domain = classify_study_domain(expression, meaning_en, pos, scene)
    return {
        "level": level,
        "seen_in_levels": level,
        "expression": expression,
        "reading": reading,
        "meaning_en": meaning_en,
        "meaning_zh": translate_entry(expression, reading, meaning_en, translation_cache, zh_overrides),
        "pos_guess": pos,
        "inflection_type": inflection_type,
        "study_domain": study_domain,
        "semantic_group": classify_semantic_group(expression, reading, meaning_en, pos, inflection_type, study_domain),
        "scene": scene,
        "subcategory": classify_subcategory(scene, expression, meaning_en),
        "priority": priority_for(level, scene, pos),
        "source": f"{SOURCE_NAME}:{level.lower()}.csv",
        "needs_review": "yes",
    }


def build_entries(
    rows_by_level: Mapping[str, Iterable[Mapping[str, str]]],
    translation_cache: Optional[Mapping[str, str]] = None,
    zh_overrides: Optional[Mapping[str, str]] = None,
) -> List[dict]:
    by_key: Dict[tuple, dict] = {}
    seen: Dict[tuple, set] = {}
    for level in LEVELS:
        for row in rows_by_level.get(level, []):
            entry = normalize_row(level, row, translation_cache, zh_overrides)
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
        writer = csv.DictWriter(handle, fieldnames=["meaning_en", "meaning_zh"], lineterminator="\n")
        writer.writeheader()
        for meaning_en in sorted(cache):
            writer.writerow({"meaning_en": meaning_en, "meaning_zh": cache[meaning_en]})


def write_zh_overrides(entries: List[dict]) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with ZH_OVERRIDES.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["expression", "reading", "meaning_zh"], lineterminator="\n")
        writer.writeheader()
        for entry in sorted(entries, key=lambda item: (LEVEL_RANK[item["level"]], item["expression"], item["reading"])):
            writer.writerow(
                {
                    "expression": entry["expression"],
                    "reading": entry["reading"],
                    "meaning_zh": clean_translation_or_review(entry["meaning_en"], entry["meaning_zh"]),
                }
            )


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
    changed = False
    chunks = collect_meaning_chunks(rows_by_level)
    for chunk in chunks:
        if chunk not in cache:
            offline = offline_translate_chunk(chunk)
            if offline:
                cache[chunk] = offline
                changed = True
    missing = [chunk for chunk in chunks if chunk not in cache or cache[chunk] == "需校对"]
    if translate_online and missing:
        cache.update(google_translate_batch(missing))
        changed = True
    if changed:
        write_translation_cache(cache)
    return cache


def write_merged_csv(entries: List[dict]) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    target = DATA_DIR / "jlpt-n3-n4-n5.csv"
    with target.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=OUTPUT_FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(entries)


def clipped(entries: List[dict], limit: int = 140) -> List[dict]:
    return sorted(entries, key=lambda item: (int(item["priority"]), LEVEL_RANK[item["level"]], item["expression"]))[:limit]


def display_zh(entry: Mapping[str, str]) -> str:
    raw = clean_text(entry.get("meaning_zh", ""))
    if not raw:
        return "待补中文"
    parts = []
    for part in raw.split("；"):
        part = clean_text(part)
        if not part:
            continue
        if part.startswith("待校对:"):
            translated = offline_translate_chunk(part.split(":", 1)[1].strip())
            parts.append(translated or "待补中文")
        else:
            parts.append(part)
    cleaned = list(dict.fromkeys(parts))
    if not cleaned:
        return "待补中文"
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

本页收录 {len(entries)} 词。等级分布：{count_text}。学习页只显示中文释义；可疑释义会显示为 `待补中文`。

## 2. 词表
"""


def page_tail(entries: List[dict], start: int = 3) -> str:
    return f"""

## {start}. 常见搭配/例句占位

| 日文 | 搭配/例句 | 复盘重点 |
|---|---|---|
| {entries[0]['expression'] if entries else ''} | 待补：把这个词放进真实句子。 | 读音、意思、搭配 |

## {start + 1}. 小测

{quiz(entries)}

## {start + 2}. 错题归因

| 错误类型 | 处理方式 |
|---|---|
| 读音错 | 回到词表读音列，补充同音/多读音词。 |
| 意思错 | 查词典后补中文释义映射。 |
| 搭配错 | 在例句占位区补一个真实句子。 |
| 场景错 | 判断它更常出现在听力场景还是阅读抽象语境。 |
| 词性错 | 回看 `pos_guess` 对应的活用或用法。 |

## {start + 3}. Checklist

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
            DOMAIN_ORDER.index(item["study_domain"]) if item["study_domain"] in DOMAIN_ORDER else 99,
            SEMANTIC_GROUP_RANK.get(item["study_domain"], {}).get(item.get("semantic_group", ""), 99),
            int(item["priority"]),
            LEVEL_RANK[item["level"]],
            item["expression"],
        ),
    )


def level_first_sort(entries: List[dict]) -> List[dict]:
    return sorted(
        entries,
        key=lambda item: (
            LEVEL_RANK[item["level"]],
            DOMAIN_ORDER.index(item["study_domain"]) if item["study_domain"] in DOMAIN_ORDER else 99,
            SEMANTIC_GROUP_RANK.get(item["study_domain"], {}).get(item.get("semantic_group", ""), 99),
            int(item["priority"]),
            item["expression"],
        ),
    )


def chunk_entries(entries: List[dict], limit: int = 150) -> List[List[dict]]:
    ordered = sort_entries(entries)
    chunks: List[List[dict]] = []
    current: List[dict] = []
    for group in SEMANTIC_GROUP_ORDER.get(ordered[0]["study_domain"], ()) if ordered else ():
        grouped = [entry for entry in ordered if entry.get("semantic_group") == group]
        if not grouped:
            continue
        if len(grouped) > limit:
            if current:
                chunks.append(current)
                current = []
            chunks.extend(grouped[start : start + limit] for start in range(0, len(grouped), limit))
            continue
        if current and len(current) + len(grouped) > limit:
            chunks.append(current)
            current = []
        current.extend(grouped)
    leftovers = [entry for entry in ordered if entry.get("semantic_group") not in SEMANTIC_GROUP_ORDER.get(entry["study_domain"], ())]
    for entry in leftovers:
        if current and len(current) >= limit:
            chunks.append(current)
            current = []
        current.append(entry)
    if current:
        chunks.append(current)
    return chunks or [[]]


def write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content.rstrip() + "\n", encoding="utf-8")


def grouped_table(entries: List[dict], include_domain: bool = False, include_type: bool = False, include_semantic: bool = False) -> str:
    headers = ["日文", "读音", "中文", "等级"]
    if include_domain:
        headers.append("主题")
    if include_semantic:
        headers.append("小类")
    if include_type:
        headers.append("类型")
    headers.append("优先级")
    lines = ["| " + " | ".join(headers) + " |", "|" + "|".join(["---"] * len(headers)) + "|"]
    for entry in sort_entries(entries):
        row = [entry["expression"], entry["reading"], display_zh(entry), entry["level"]]
        if include_domain:
            row.append(entry["study_domain"])
        if include_semantic:
            row.append(entry.get("semantic_group", ""))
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
        "学习页只显示中文释义；可疑释义会显示为 `待补中文`。",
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
        group_counts = Counter(entry.get("semantic_group", "") for entry in selected)
        summary = "、".join(f"{group}: {group_counts[group]}" for group in SEMANTIC_GROUP_ORDER[domain] if group_counts[group])
        lines.append(f"| {title} | {count} | [{label}]({link}) | {summary} |")
    lines[4] = "| 主题 | 数量 | 页面 | 小类摘要 |"
    lines[5] = "|---|---:|---|---|"
    return "\n".join(lines) + "\n"


def semantic_groups_for_entries(entries: List[dict]) -> List[tuple[str, List[dict]]]:
    if not entries:
        return []
    domain = entries[0]["study_domain"]
    ordered_groups = SEMANTIC_GROUP_ORDER.get(domain, ())
    result = []
    for group in ordered_groups:
        grouped = [entry for entry in entries if entry.get("semantic_group") == group]
        if grouped:
            result.append((group, sort_entries(grouped)))
    extra_groups = sorted({entry.get("semantic_group", "") for entry in entries} - set(ordered_groups) - {""})
    for group in extra_groups:
        grouped = [entry for entry in entries if entry.get("semantic_group") == group]
        if grouped:
            result.append((group, sort_entries(grouped)))
    return result


def render_study_page(title: str, objective: str, entries: List[dict]) -> str:
    counts = Counter(entry["level"] for entry in entries)
    count_text = "、".join(f"{level}: {counts[level]}" for level in LEVELS if counts[level])
    groups = semantic_groups_for_entries(entries)
    lines = [
        f"# {title}",
        "",
        "## 1. 本页目标",
        "",
        objective,
        "",
        f"本页收录 {len(entries)} 词。等级分布：{count_text}。学习页只显示中文释义；可疑释义会显示为 `待补中文`。",
        "",
        "## 2. 小类目录",
        "",
        "| 小类 | 数量 |",
        "|---|---:|",
    ]
    lines.extend(f"| {group} | {len(group_entries)} |" for group, group_entries in groups)
    lines.extend(["", "## 3. 词表"])
    for group, group_entries in groups:
        lines.extend(["", f"### {group}", "", table_rows(group_entries)])
    lines.append(page_tail(entries, start=4))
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
        grouped_table(entries, include_domain=True, include_semantic=True),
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
            body = render_study_page(title, f"按主题背：{domain}。表格保留等级列，只作难度参考。", chunk)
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
        "- `zh-overrides.csv`：表达式级中文释义覆盖表，键为 `expression + reading`。",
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
            "| `meaning_zh` | 中文释义；表达式级覆盖表优先，可疑项显示为 `待补中文`。 |",
            "| `pos_guess` | 规则推断的词性。 |",
            "| `inflection_type` | 动词、形容词、副词等的细分类型。 |",
            "| `study_domain` | 主背诵路径使用的统一主题。 |",
            "| `semantic_group` | study 页面内使用的二级语义小类。 |",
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
        "- 学习页只显示中文释义；可疑释义会显示为 `待补中文`。",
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
            "| 可疑释义别硬背 | 看到 `待补中文` 时先查词典，再补进 `data/vocab/zh-overrides.csv`。 |",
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
        for field in ["expression", "reading", "level", "study_domain", "semantic_group", "scene", "meaning_en"]:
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
    zh_overrides = load_zh_overrides()
    entries = build_entries(rows, translation_cache=translation_cache, zh_overrides=zh_overrides)
    write_zh_overrides(entries)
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
