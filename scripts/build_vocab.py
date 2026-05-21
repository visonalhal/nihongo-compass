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
SEMANTIC_GROUP_STUDY_NOTES = {
    "家族称谓": (
        "自己的家人用短称：`兄`、`姉`、`父`、`母`。别人的或礼貌称呼用 `お兄さん`、`お姉さん`、`お父さん`、`お母さん`。泛称关系用 `兄弟`、`姉妹`、`家族`、`両親`。",
        "看到 `お` 加亲属称谓，先想“礼貌/别人家”；没有 `お` 的 `父/母/兄/姉`，先想“自己家”。",
        "听力常考介绍家人和询问别人家人；阅读常考 `両親`、`家族` 这种泛称。",
    ),
    "身体部位": (
        "身体实物和身体相关状态分开记：`手/足/頭/顔` 是部位，`身長/体重/体温` 是测量项。",
        "把词贴到身体图上背；带 `体/身` 的词多和身体整体或指标有关。",
        "听力常考医院、遗失物、外观描述；注意 `足` 可以是脚也可以是腿。",
    ),
    "医疗健康": (
        "`病院` 是地点，`医者/医師/歯医者` 是人，`薬/手術/退院/回復` 是治疗流程。",
        "按就医顺序记：生病 -> 去医院 -> 看医生 -> 吃药/手术 -> 出院/恢复。",
        "听力常考预约、请假、症状说明；阅读常考健康状态和恢复变化。",
    ),
    "住所房间": (
        "`家/うち` 偏家，`部屋/居間/玄関` 偏房间空间，`住所/家賃/大家` 偏租房信息。",
        "把住所词按“房子外部、入口、房间、费用、房东”排成一条线。",
        "听力常考搬家、找房、地址、房租；注意 `家内` 是“妻子”，不是家里面。",
    ),
    "家务日用品": (
        "家务动作和物品分开：`掃除` 是动作，`タオル/家具/お風呂` 是生活物品或空间。",
        "按一天生活流程记：洗澡、打扫、用毛巾、整理家具。",
        "听力常考日常安排和请求帮忙；注意 `お風呂` 可指浴室也可指洗澡。",
    ),
    "方位位置": (
        "`上/下/前/後ろ/中/外` 是空间位置，`こちら/そちら/あちら` 同时可指方向或人物礼貌称呼。",
        "用こそあ体系背：こ=近我，そ=近你/刚提到，あ=远处双方都知道。",
        "听力地图题、找物题高频；题目常用左右前后和こそあ指示词设陷阱。",
    ),
    "其他生活": (
        "这一组是生活相关但不成套的词，先按真实场景拆：厕所、邮寄、睡眠、帮助、生活状态。",
        "不要硬背为一组；给每个词补一个小场景，比按五十音有效。",
        "常考日常请求、生活习惯和状态评价；遇到多义词先抓最常见生活义。",
    ),
    "称呼人物": (
        "`人/方/子/客` 都能指人，但礼貌程度不同；`方` 比 `人` 更客气。",
        "按礼貌度排：`人` 普通，`方` 礼貌，`お客さん` 服务场景。",
        "听力常考询问人物身份；阅读常考泛指人群和对象。",
    ),
    "关系交往": (
        "关系词看双方关系，交往动作看是否有邀请、见面、帮忙、联系。",
        "把词放进“认识 -> 约见 -> 交流 -> 关系变化”的顺序背。",
        "听力常考约人、改时间、拒绝邀请；注意关系对象常被省略。",
    ),
    "说话沟通": (
        "`言う` 是说内容，`話す` 是说话/交谈，`聞く` 可指听也可指问。",
        "按信息流记：问 -> 听 -> 说 -> 传达。",
        "听力题最常考请求、确认、转述；`聞く` 的“问”义容易漏。",
    ),
    "情绪感受": (
        "情绪词分内心状态和外在反应；`気持ち` 是感受本身，不是具体情绪。",
        "按正面、负面、担心、惊讶四格归类。",
        "阅读常考作者态度；听力常考道歉、感谢、不满。",
    ),
    "态度评价": (
        "态度词表达喜欢、讨厌、赞成、反对；评价词表达好坏、合适不合适。",
        "把它们和句末语气一起记，避免只背中文意思。",
        "作文和阅读常考观点判断；注意评价对象常在前文。",
    ),
    "记忆思考": (
        "`思う` 是想/认为，`考える` 是思考，`覚える` 是记住，`忘れる` 是忘记。",
        "按脑内流程记：想 -> 考虑 -> 记住 -> 忘记。",
        "阅读常考观点和推论；听力常考忘带、记错、想法变化。",
    ),
    "其他人际": (
        "这一组是人际场景的边缘词，先看它修饰人、关系还是态度。",
        "给每个词补“谁对谁做什么”的对象关系。",
        "听力常考人际误会、拜托、拒绝和评价。",
    ),
    "学校场所": (
        "`学校/大学/図書館/教室` 是地点；不要和 `学生/先生` 这类身份混背。",
        "按校园地图记：学校 -> 教室 -> 图书馆 -> 研究室。",
        "听力常考集合地点、教室变更、图书馆通知。",
    ),
    "学生教师": (
        "`学生/生徒` 是学生，`先生/教師/教授` 是教的人，`高校生/大学生` 带学校阶段。",
        "把身份按“学习阶段”和“教/学角色”两条线背。",
        "常考介绍身份、校园通知；`先生` 也可作称呼，不只是职业。",
    ),
    "课程学习": (
        "`授業/講義` 是课，`勉強/練習/復習` 是学习动作，`研究` 更偏研究。",
        "按课前预习、上课、练习、复习、研究的顺序背。",
        "听力常考作业、课程安排、复习范围；阅读常考学习方法。",
    ),
    "考试作业": (
        "`試験/テスト` 是考试，`宿題/課題` 是作业，`答え/質問` 是题目互动。",
        "按“出题 -> 作答 -> 提交 -> 得分”流程背。",
        "听力常考截止时间、考试范围、提交方式。",
    ),
    "公司组织": (
        "`会社` 是公司，`部/課` 是组织层级，`社長/課長/部長` 是职位。",
        "按组织结构图记，从公司到部门再到负责人。",
        "商务听力常考负责人、部门、会议对象。",
    ),
    "职业身份": (
        "职业词表示人的社会角色，常和 `〜さん/〜の人` 搭配。",
        "把职业按服务、创作、驾驶、管理、公务分组。",
        "听力常考人物身份推断；阅读常考职业职责。",
    ),
    "会议业务": (
        "`会議` 是会议，`予定/計画` 是安排，`報告/資料` 是业务产物。",
        "按会前计划、会上讨论、会后报告资料来背。",
        "职场题常考时间变更、资料准备、报告对象。",
    ),
    "电话邮政服务": (
        "`電話` 是即时联系，`郵便/手紙` 是邮寄，`受付/窓口` 是服务入口。",
        "按联系渠道背：打电话、寄信、去窗口。",
        "听力常考留言、转接、邮寄、窗口办理。",
    ),
    "其他职场服务": (
        "这一组是不易归入固定流程的职场词，先判断是人、事、文件还是服务。",
        "给每个词补一个“谁在公司里做什么”的句子。",
        "职场听力常考任务分配和业务状态。",
    ),
    "时间日期": (
        "时间点、时间段、频率要分开；`〜時` 是点，`間` 是段。",
        "按日历和时钟两张图背，不要混在一起。",
        "听力最常考改期、迟到、持续时间。",
    ),
    "数字数量": (
        "数字本体和数量表达不同；`いくつ/いくら` 是询问数量或价格。",
        "先背 1-10 和常见疑问词，再接助数词。",
        "听力常考数量、人数、页数、价格；注意音变。",
    ),
    "价格金钱": (
        "`円/値段/代金` 是金额，`払う/会計` 是付款动作。",
        "按买东西流程记：看价格 -> 付款 -> 找零/收据。",
        "购物听力常考价格、折扣、支付方式。",
    ),
    "交通移动": (
        "`駅/電車/バス` 是交通工具和地点，`乗る/降りる/乗り換える` 是移动动作。",
        "按路线图记：出发地 -> 交通工具 -> 换乘 -> 目的地。",
        "听力常考站名、换乘、延误、方向。",
    ),
    "购物商品": (
        "`店/商品` 是场所和物，`買う/売る/返品/交換` 是交易动作。",
        "按购买流程背：选商品、付款、退换。",
        "听力常考缺货、尺寸、退换货、促销。",
    ),
    "饮食餐厅": (
        "`食べ物/料理/飲み物` 是食物类别，`注文/予約/会計` 是餐厅流程。",
        "按进店、点餐、吃喝、结账来背。",
        "听力常考预约、点单、禁烟席、结账。",
    ),
    "衣物穿戴": (
        "`服/シャツ/靴` 是物品，`着る/履く/脱ぐ` 是穿脱动作。",
        "按身体部位记穿戴：上身着る，下身/鞋履く。",
        "听力常考外观描述、遗失物、试穿。",
    ),
    "其他消费交通": (
        "这一组是消费和移动边缘词，先判断它属于买卖、路线还是服务。",
        "给每个词配一个店铺或车站场景。",
        "听力常考服务说明和临时变更。",
    ),
    "移动到达": (
        "`行く/来る/帰る` 是方向，`着く/戻る` 是到达或返回，`走る/歩く` 是移动方式。",
        "画箭头背：离开我、靠近我、回原处、到终点。",
        "听力常考路线和动作先后；注意 `来る` 的视角。",
    ),
    "出入放置": (
        "`入る/出る` 是进出，`置く/並べる` 是放置，`開ける/閉める` 是开关。",
        "按房间和物品动作记：进门、放下、打开、关上。",
        "听力常考指示动作、整理房间、开关设备。",
    ),
    "穿戴生活": (
        "生活动作常和身体或日用品搭配，重点看动作对象。",
        "按早晚流程记：起床、洗、穿、睡。",
        "听力常考日常安排和请求别人做事。",
    ),
    "说话交流": (
        "`言う/話す/聞く/頼む` 分别是说、交谈、听/问、拜托。",
        "按沟通回合背：问、答、拜托、说明。",
        "听力题常通过转述和请求设陷阱。",
    ),
    "感知认知": (
        "`見る/聞く` 是感知，`分かる/知る/覚える` 是认知结果。",
        "按输入到理解记：看听 -> 知道 -> 明白 -> 记住。",
        "阅读和听力常考信息是否知道、是否记得。",
    ),
    "给予取得": (
        "`あげる/くれる/もらう` 看方向，`取る/借りる/貸す` 看物品流动。",
        "用箭头画谁给谁；先定主语和受益者。",
        "授受题高频，方向错就是错。",
    ),
    "制作工作": (
        "`作る/働く/書く/読む/教える` 多是学习或工作产出动作。",
        "按产出物记：做、写、读、教、工作。",
        "常考任务、作业、报告和工作内容。",
    ),
    "变化开始结束": (
        "`始まる/始める`、`終わる/終える`、`増える/増やす` 要注意自他。",
        "成对背自他动词：事情自己变，还是人让它变。",
        "阅读常考变化趋势；听力常考开始结束时间。",
    ),
    "情绪反应": (
        "动作词如果表达情绪，多看是否是自然反应还是主动表达。",
        "按情绪触发到反应记：惊讶、困扰、生气、笑哭。",
        "听力常考态度变化；阅读常考人物心理。",
    ),
    "其他动作": (
        "这一组先不硬背类型，重点补搭配和对象。",
        "每个动词写一个宾语或场景，避免只背中文。",
        "做题看接续和搭配，比孤立词义更重要。",
    ),
    "い形容词": (
        "い形容词直接修饰名词，否定和过去有活用：`高くない`、`高かった`。",
        "看到结尾 `い` 不够，要排除 `きれい/嫌い` 这种な形容词。",
        "文法题常考活用，词汇题常考反义词和程度副词搭配。",
    ),
    "な形容词": (
        "な形容词修饰名词要加 `な`，作谓语常接 `だ/です`。",
        "把 `静か/便利/有名/必要/大切/嫌い/きれい` 当固定名单背。",
        "常考 `な + 名词`、`に + 动词` 和い形容词混淆。",
    ),
    "程度副词": (
        "程度副词修饰形容词或动词强度，如很、相当、更。",
        "和后面的形容词一起背，不要只背副词本身。",
        "听力和阅读常用来判断态度强弱。",
    ),
    "频率时间副词": (
        "频率说发生次数，时间副词说何时发生；二者都常放句首或动词前。",
        "按从高频到低频排：总是、经常、有时、很少。",
        "常考否定搭配，如 `めったに〜ない`。",
    ),
    "方式状态副词": (
        "方式副词说明怎么做，状态副词说明动作呈现方式。",
        "和动词搭配记：慢慢走、突然发生、清楚说明。",
        "听力常考动作方式，阅读常考叙述细节。",
    ),
    "评价状态": (
        "评价词判断好坏、必要、可能、没关系；状态词描述当前情况。",
        "分成“好坏评价”和“能不能/需不需要”两类。",
        "阅读常考作者判断；听力常考许可、拒绝和状态说明。",
    ),
    "其他性质状态": (
        "这一组多是状态描述，先看它能不能修饰名词或说明情况。",
        "给每个词配一个名词或一个状态句。",
        "常考同义、反义和上下文评价。",
    ),
    "原因结果": (
        "`理由/原因` 是原因，`結果/影響` 是结果或影响。",
        "按箭头背：原因 -> 过程 -> 结果 -> 影响。",
        "阅读题常问作者为什么这么说、结果是什么。",
    ),
    "变化增减": (
        "`変化/増加/減少` 是趋势词，常和数据、社会现象搭配。",
        "画上升、下降、变化三种曲线来背。",
        "阅读图表和说明文高频。",
    ),
    "比较差异": (
        "`同じ/違う/比べる/差` 都围绕相同和不同。",
        "用 A vs B 的表格背，别孤立背。",
        "阅读常考对比关系和作者评价。",
    ),
    "判断评价": (
        "判断词给结论，评价词给态度；常和 `と思う/考える` 连用。",
        "按赞成、反对、重要、必要、不一定分组。",
        "阅读题常考作者观点和结论。",
    ),
    "方法条件": (
        "`方法/条件/場合` 是解题和说明文骨架词。",
        "按“在什么情况下，用什么方法”造短句。",
        "文法和阅读都常考条件范围。",
    ),
    "社会文化": (
        "社会文化词多是文章主题词，不一定出现在日常会话。",
        "和新闻、调查、传统、习惯这类主题一起背。",
        "阅读题常作为段落主题。",
    ),
    "组织制度": (
        "`国家/国会/制度/組織` 是制度和组织层面的词，不要按生活场景背。",
        "按大到小记：国家、制度、组织、成员。",
        "阅读说明文和新闻类文章高频。",
    ),
    "数量范围": (
        "数量范围词不是具体数字，而是全部、部分、范围、程度。",
        "和限定表达一起背：全部、以内、以上、以下、左右。",
        "阅读常考限定条件，听力常考人数和范围。",
    ),
    "抽象状态": (
        "抽象状态描述情况、状态、性质，不指具体物品。",
        "给每个词补一个 `〜の状態` 或 `〜の場合` 句子。",
        "阅读中常作为解释对象或结论。",
    ),
    "其他抽象": (
        "这一组是抽象兜底，优先看上下文功能：转折、指代、评价、概念。",
        "不要按字面硬背，给词标注它在句子里起什么作用。",
        "阅读常考连接、指代和态度。",
    ),
    "动物": (
        "动物词一般是具体名词，少数可进入比喻或惯用表达。",
        "按常见动物和自然场景背。",
        "听力常考宠物、天气活动、儿童话题。",
    ),
    "天气自然": (
        "`雨/雪/風/天気` 是天气，`空/海/山/川` 是自然环境。",
        "按天气预报和出行判断背。",
        "听力常考天气变化、活动取消、交通影响。",
    ),
    "植物": (
        "植物词常和季节、颜色、自然环境搭配。",
        "按季节图背：花、树、草、叶。",
        "阅读和听力常出现在旅游、季节、景色描述。",
    ),
    "物品工具": (
        "物品工具看用途，不看字面；`かばん/皿/機械` 都是具体可见物。",
        "给每个词补“用来做什么”。",
        "听力常考遗失物、位置、用途和购买。",
    ),
    "其他自然物品": (
        "这一组是自然和物品边缘词，先判断是地点、物体还是环境。",
        "用实物图或场景图背，避免抽象化。",
        "听力常考地点描述，阅读常考景色和环境。",
    ),
    "助数词": (
        "助数词必须和数字一起背；`人/本/枚/冊/匹/台/杯/階` 对象不同。",
        "按物体形状记：人、细长、本册、扁平、小动物、机器车辆、杯、楼层。",
        "听力数量题高频，音变是重点：`ひとり/ふたり`、`いっぽん`、`さんびき`。",
    ),
    "数字数量": (
        "数量词表达多少，助数词表达怎么数；不要混。",
        "先问“数什么东西”，再选数量表达。",
        "听力常考价格、人数、次数、数量变化。",
    ),
    "范围顺序": (
        "范围词限定边界，顺序词限定前后和第几。",
        "按时间线或序号线背。",
        "阅读常考条件边界，听力常考顺序和编号。",
    ),
    "其他方位数量": (
        "这一组是方位数量兜底，先判断它表示位置、数量还是范围。",
        "把词放回地图、时间线或数字表里。",
        "听力常考指路、编号和范围限制。",
    ),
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
    "つまらない",
    "危ない",
    "厚い",
    "可愛い",
    "多い",
    "太い",
    "小さな",
    "少ない",
    "広い",
    "弱い",
    "強い",
    "暖かい",
    "暗い",
    "汚い",
    "温い",
    "狭い",
    "甘い",
    "痛い",
    "白い",
    "細い",
    "若い",
    "薄い",
    "辛い",
    "赤い",
    "青い",
    "面白い",
    "黒い",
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
    "親": "父母；双亲",
    "農家": "农户；农家",
    "家内": "妻子；内人",
    "下手": "不擅长；笨拙",
    "苦手": "不擅长；不喜欢",
    "体温": "体温",
    "体重": "体重",
    "身長": "身高",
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
    "～回": "回；次",
    "～本": "根；条；瓶；细长物量词",
    "～番": "第……；第几号",
    "一家": "一家；全家",
    "上手": "擅长；熟练",
    "切手": "邮票",
    "手紙": "信；书信",
    "退院": "出院",
    "虫歯": "蛀牙；龋齿",
    "表面": "表面；外表",
    "面": "面；表面；方面",
    "一体": "一个整体；到底",
    "一方": "一方；另一方面",
    "不足": "不足；短缺",
    "全体": "整体；全体",
    "未来": "未来",
    "正体": "真面目；本来面目",
    "生命": "生命",
    "命": "生命；性命",
    "体育": "体育",
    "気体": "气体",
    "住宅": "住宅；住房",
    "住民": "居民",
    "住": "居住；住所",
    "中古": "二手；中古",
    "博士": "博士；博士学位",
    "姓": "姓；姓氏",
    "氏": "氏；姓氏；氏族",
    "姓名": "姓名；全名",
    "家事": "家务",
    "画家": "画家",
    "相手": "对方；对象；伙伴",
    "針": "针；指针",
    "頭痛": "头痛",
    "面接": "面试",
    "思い出す": "想起；回忆起",
    "刺さる": "刺入；扎进；卡住",
    "一生懸命": "非常努力；拼命",
    "命令": "命令；指令；法令",
    "命じる": "命令；任命",
    "指揮": "指挥；指挥权",
    "タオル": "毛巾",
    "大家": "房东",
    "みんな": "大家；所有人",
    "皆さん": "大家；各位",
    "皆": "大家；所有人",
    "インタビュー": "采访；访谈",
    "コップ": "玻璃杯；杯子",
    "フィルム": "胶卷；胶片",
    "マッチ": "火柴；比赛",
    "レコード": "唱片；记录",
    "ポスト": "邮箱；邮筒；职位",
    "作文": "作文；文章",
    "雑誌": "杂志",
    "危ない": "危险；危险的",
    "太い": "粗；粗的",
    "辛い": "辣；咸",
    "りっぱ": "出色；优秀",
    "見事": "精彩；漂亮",
    "先": "前方；先前；将来",
    "八百屋": "蔬菜水果店",
    "居る": "有；在",
    "在る": "有；存在",
    "本当": "真的；真实",
    "歌": "歌；歌曲",
    "洗濯": "洗衣；洗涤",
    "結婚": "结婚；婚姻",
    "結構": "很好；足够；不用了",
    "～さん": "先生；女士；称呼后缀",
    "～君": "君；对晚辈/同辈男性的称呼后缀",
    "～様": "先生；女士；尊称后缀",
    "女史": "女士；女史",
    "提案": "提案；建议",
    "～ございます": "有；在；是",
    "大きな": "大的",
    "大変": "非常；严重；辛苦",
    "余り": "不太；剩余",
    "丁度": "正好；刚好",
    "段々": "渐渐；逐渐",
    "色々": "各种各样",
    "封筒": "信封",
    "朝御飯": "早饭；早餐",
    "～歳": "……岁",
    "～週間": "……周；……星期",
    "～語": "……语；语言",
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
    "家内",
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
    "画家",
    "農家",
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
    "目",
    "耳",
    "鼻",
    "背",
    "声",
    "身",
    "身長",
    "体温",
    "体重",
}
QUALITY_STATE_EXPRESSIONS = {
    "上手",
    "下手",
    "苦手",
    "派手",
    "満足",
    "大丈夫",
    "とても",
    "ちょっと",
    "もっと",
    "まだ",
    "もう",
    "ゆっくりと",
    "にぎやか",
    "りっぱ",
    "丈夫",
    "本当",
    "結構",
    "大きな",
    "大変",
    "余り",
    "丁度",
    "段々",
    "色々",
}
POSTAL_SERVICE_EXPRESSIONS = {
    "切手",
    "手紙",
    "郵便",
    "郵便局",
    "葉書",
    "封筒",
}
MEDICAL_EXPRESSIONS = {
    "病院",
    "医者",
    "歯医者",
    "医師",
    "薬",
    "病気",
    "健康",
    "手術",
    "退院",
    "入院",
    "虫歯",
    "頭痛",
    "症状",
    "回復",
    "風邪",
}
ABSTRACT_EXPRESSIONS = {
    "一体",
    "一方",
    "不足",
    "全体",
    "未来",
    "正体",
    "生命",
    "具体",
    "手段",
    "方法",
    "状態",
    "現状",
    "国家",
    "国民",
    "国境",
    "制度",
    "組織",
    "団体",
    "政府",
    "命令",
}
NATURE_THING_EXPRESSIONS = {
    "気体",
    "針",
}
HOME_LIFE_EXPRESSIONS = {
    "アパート",
    "エレベーター",
    "シャワー",
    "ストーブ",
    "テーブル",
    "トイレ",
    "ドア",
    "ベッド",
    "入口",
    "出口",
    "冷蔵庫",
    "台所",
    "庭",
    "廊下",
    "建物",
    "戸",
    "窓",
    "箱",
    "机",
    "椅子",
    "灰皿",
    "石鹸",
    "鍵",
    "門",
    "階段",
    "電気",
    "お手洗い",
    "お風呂",
    "掃除",
    "タオル",
    "家事",
    "家具",
    "住宅",
    "住",
    "大家",
}
FOOD_DINING_EXPRESSIONS = {
    "八百屋",
    "カップ",
    "カレー",
    "コップ",
    "コーヒー",
    "スプーン",
    "バター",
    "フォーク",
    "卵",
    "塩",
    "果物",
    "水",
    "牛乳",
    "牛肉",
    "肉",
    "砂糖",
    "箸",
    "茶碗",
    "醤油",
    "野菜",
    "豚肉",
    "飴",
    "鶏肉",
    "朝御飯",
}
CLOTHING_EXPRESSIONS = {
    "コート",
    "シャツ",
    "スカート",
    "ズボン",
    "セーター",
    "ネクタイ",
    "上着",
    "ハンカチ",
    "帽子",
    "背広",
    "靴",
    "靴下",
}
TRANSPORT_EXPRESSIONS = {
    "タクシー",
    "交差点",
    "飛行機",
    "橋",
}
SHOPPING_EXPRESSIONS = {
    "八百屋",
}
TIME_EXPRESSIONS = {
    "いつ",
    "今",
    "今晩",
    "今朝",
    "冬",
    "午前",
    "午後",
    "夏",
    "夏休み",
    "夜",
    "春",
    "昨夜",
    "昼",
    "時々",
    "晩",
    "朝",
    "毎晩",
    "毎朝",
    "秋",
}
PRICE_EXPRESSIONS = {
    "いくら",
}
NUMBER_EXPRESSIONS = {
    "いくつ",
    "一",
    "一つ",
    "二",
    "二つ",
    "三",
    "三つ",
    "四",
    "四つ",
    "五",
    "五つ",
    "六",
    "六つ",
    "七",
    "七つ",
    "八",
    "八つ",
    "九",
    "九つ",
    "十",
    "十つ",
    "万",
    "ゼロ",
    "グラム",
    "キロ",
    "メートル",
    "二十歳",
    "千",
    "百",
    "零",
    "半",
    "全部",
    "少し",
    "沢山",
    "～くらい",
    "たて",
    "～歳",
    "～週間",
}
DIRECTION_QUESTION_EXPRESSIONS = {
    "どこ",
    "どっち",
    "どの",
    "どれ",
    "まっすぐ",
    "北",
    "南",
    "東",
    "西",
    "横",
    "角",
    "辺",
    "近く",
    "先",
    "～側",
    "～前",
}
OBJECT_TOOL_EXPRESSIONS = {
    "カメラ",
    "カレンダー",
    "ギター",
    "テレビ",
    "テープ",
    "テープレコーダー",
    "ナイフ",
    "ニュース",
    "フィルム",
    "ペン",
    "ページ",
    "ボタン",
    "ボールペン",
    "ポケット",
    "ポスト",
    "マッチ",
    "ラジオ",
    "ラジオカセ",
    "レコード",
    "傘",
    "写真",
    "地図",
    "時計",
    "映画",
    "映画館",
    "物",
    "絵",
    "荷物",
    "財布",
    "眼鏡",
    "紙",
    "色",
    "赤",
    "青",
    "白",
    "黒",
    "緑",
    "茶色",
    "黄色",
    "音楽",
    "歌",
}
PLACE_NATURE_EXPRESSIONS = {
    "公園",
    "池",
    "村",
    "町",
    "大使館",
    "銀行",
    "プール",
    "ホテル",
    "スポーツ",
    "ペット",
    "たばこ",
}
PEOPLE_RELATION_EXPRESSIONS = {
    "あなた",
    "私",
    "わたくし",
    "誰",
    "誰か",
    "どなた",
    "伯母さん",
    "叔母さん",
    "伯父",
    "叔父さん",
    "奥さん",
    "女",
    "女の子",
    "男",
    "男の子",
    "警官",
    "方",
    "相手",
    "親戚",
    "姓",
    "氏",
    "姓名",
    "名前",
    "みんな",
    "皆さん",
    "皆",
    "パーティー",
    "結婚",
    "～さん",
    "～君",
    "～様",
    "女史",
}
COMMUNICATION_EXPRESSIONS = {
    "ああ",
    "いいえ",
    "ええ",
    "お～",
    "さあ",
    "じゃ",
    "しかし",
    "そう",
    "それから",
    "それでは",
    "では",
    "でも",
    "どうぞ",
    "どうも",
    "はい",
    "インタビュー",
}
SCHOOL_OBJECT_EXPRESSIONS = {
    "作文",
    "字引",
    "平仮名",
    "教室",
    "文章",
    "本",
    "本棚",
    "漢字",
    "片仮名",
    "英語",
    "鉛筆",
    "雑誌",
    "ノート",
    "音楽",
    "歌",
    "～語",
}
HOME_ACTION_EXPRESSIONS = {
    "洗濯",
}
ACTION_EXPRESSION_NOUNS = {
    "居る",
    "始まる",
    "散歩",
}
SCHOOL_LEARNING_EXPRESSIONS = {
    "体育",
    "博士",
}
BUSINESS_SERVICE_EXPRESSIONS = {
    "面接",
    "指揮",
}
COGNITION_ACTION_EXPRESSIONS = {
    "思い出す",
    "覚える",
    "忘れる",
    "考える",
    "思う",
    "知る",
    "分かる",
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
    if surface in QUALITY_STATE_EXPRESSIONS:
        return "性质/状态/形容词/副词"
    if surface in POSTAL_SERVICE_EXPRESSIONS:
        return "学校/考试/公司/职场/服务"
    if surface in MEDICAL_EXPRESSIONS:
        return "生活/身体/家庭/住所"
    if surface in HOME_LIFE_EXPRESSIONS:
        return "生活/身体/家庭/住所"
    if surface in HOME_ACTION_EXPRESSIONS:
        return "生活/身体/家庭/住所"
    if surface in ACTION_EXPRESSION_NOUNS:
        return "动作动词"
    if surface in FOOD_DINING_EXPRESSIONS or surface in CLOTHING_EXPRESSIONS or surface in TRANSPORT_EXPRESSIONS or surface in TIME_EXPRESSIONS or surface in PRICE_EXPRESSIONS or surface in SHOPPING_EXPRESSIONS:
        return "时间/数字/交通/购物/餐饮"
    if surface in NUMBER_EXPRESSIONS or surface in DIRECTION_QUESTION_EXPRESSIONS:
        return "方位/数量/助数词"
    if surface in SCHOOL_OBJECT_EXPRESSIONS:
        return "学校/考试/公司/职场/服务"
    if surface in OBJECT_TOOL_EXPRESSIONS or surface in PLACE_NATURE_EXPRESSIONS:
        return "自然/动物/天气/物品"
    if surface in SCHOOL_LEARNING_EXPRESSIONS:
        return "学校/考试/公司/职场/服务"
    if surface in BUSINESS_SERVICE_EXPRESSIONS:
        return "学校/考试/公司/职场/服务"
    if surface in PEOPLE_RELATION_EXPRESSIONS or surface in COMMUNICATION_EXPRESSIONS:
        return "人际/沟通/情绪/态度"
    if surface in NATURE_THING_EXPRESSIONS:
        return "自然/动物/天气/物品"
    if surface in ABSTRACT_EXPRESSIONS:
        return "阅读抽象词/因果/变化/评价/比较"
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
    if surface in FAMILY_EXPRESSIONS or text_has_any(expression, meaning, ["mother", "father", "sister", "brother", "cousin", "parent"]):
        return "生活/身体/家庭/住所"
    if surface in BODY_PART_EXPRESSIONS or text_has_any(expression, meaning, ["body", "head", "foot", "leg", "arm", "back of body", "tooth"]):
        return "生活/身体/家庭/住所"
    if surface in ANIMAL_NATURE_EXPRESSIONS or text_has_any(expression, meaning, ["animal", "mouse", "rat", "bird", "dog", "cat", "weather", "rain", "snow", "wind", "tree", "flower"]):
        return "自然/动物/天气/物品"
    if surface in {"国家", "国民", "国境", "制度", "組織", "団体", "政府", "具体", "手段"} or text_has_any(expression, meaning, ["state", "country", "nation", "citizen", "system", "organization"]):
        return "阅读抽象词/因果/变化/评价/比较"
    if surface in PROFESSION_EXPRESSIONS and surface not in {"医者", "歯医者", "医師", "博士"}:
        return "学校/考试/公司/职场/服务"
    if scene in {"医院/身体/生活"}:
        if text_has_any(
            expression,
            meaning,
            ["hospital", "doctor", "medicine", "illness", "health", "home", "house", "room", "mother", "father", "sister", "brother", "parent", "body", "head", "foot", "leg", "arm", "tooth", "部屋", "住所", "住宅"],
        ):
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
        if surface in FAMILY_EXPRESSIONS or text_has_any(expression, meaning, ["mother", "father", "sister", "brother", "grandfather", "grandmother", "cousin", "parent"]):
            return "家族称谓"
        if surface in MEDICAL_EXPRESSIONS or text_has_any(expression, meaning, ["hospital", "doctor", "medicine", "illness", "health", "病院", "医者", "薬", "病気", "健康", "手術", "退院", "入院", "回復", "頭痛", "虫歯"]):
            return "医疗健康"
        if text_has_any(expression, meaning, ["right", "left", "direction", "右", "左", "向こう"]):
            return "方位位置"
        if surface in HOME_ACTION_EXPRESSIONS or surface in {"お手洗い", "お風呂", "シャワー", "掃除", "タオル", "トイレ", "冷蔵庫", "灰皿", "石鹸", "家事", "家具"} or text_has_any(expression, meaning, ["bath", "bathroom", "toilet", "restroom", "clean", "towel", "furniture", "housework", "refrigerator", "soap", "ashtray", "風呂", "掃除", "タオル", "家具", "家事"]):
            return "家务日用品"
        if surface in BODY_PART_EXPRESSIONS or text_has_any(expression, meaning, ["body", "head", "foot", "leg", "arm", "back of body", "tooth"]):
            return "身体部位"
        if surface in {"アパート", "エレベーター", "ストーブ", "テーブル", "ドア", "ベッド", "大家", "住宅", "住"}:
            return "住所房间"
        if text_has_any(expression, meaning, ["home", "house", "room", "address", "rent", "宅", "部屋", "住所", "住宅", "居間", "家賃"]):
            return "住所房间"
        return "其他生活"
    if study_domain == "人际/沟通/情绪/态度":
        if surface in COMMUNICATION_EXPRESSIONS:
            return "说话沟通"
        if surface in {"相手", "親戚", "パーティー", "結婚"}:
            return "关系交往"
        if surface in {"あなた", "どなた", "姓", "氏", "姓名", "名前", "みんな", "皆さん", "皆", "～さん", "～君", "～様", "女史"}:
            return "称呼人物"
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
        if surface in {"先生", "学生", "生徒", "留学生", "大学生", "高校生", "博士"} or text_has_any(expression, meaning, ["teacher", "student", "professor", "doctorate", "phd"]):
            return "学生教师"
        if surface in {"教室"} or text_has_any(expression, meaning, ["school", "university", "library", "office", "classroom", "学校", "大学", "図書館", "事務所", "研究室"]):
            return "学校场所"
        if surface in SCHOOL_OBJECT_EXPRESSIONS or text_has_any(expression, meaning, ["class", "lesson", "lecture", "study", "practice", "education", "notebook", "授業", "講義", "勉強", "練習", "教育", "研究"]):
            return "课程学习"
        if text_has_any(expression, meaning, ["exam", "test", "homework", "answer", "question", "試験", "宿題", "答", "質問", "点"]):
            return "考试作业"
        if text_has_any(expression, meaning, ["company", "department", "president", "会社", "社長", "課長", "部長", "組織"]):
            return "公司组织"
        if surface in PROFESSION_EXPRESSIONS or text_has_any(expression, meaning, ["worker", "servant", "driver", "singer", "writer", "clerk", "painter", "farmer", "職員"]):
            return "职业身份"
        if surface in POSTAL_SERVICE_EXPRESSIONS or text_has_any(expression, meaning, ["phone", "mail", "post", "service", "letter", "stamp", "電話", "郵便", "受付", "客"]):
            return "电话邮政服务"
        if surface in BUSINESS_SERVICE_EXPRESSIONS or text_has_any(expression, meaning, ["meeting", "business", "report", "plan", "interview", "会議", "仕事", "予定", "計画", "用事", "報告", "面接"]):
            return "会议业务"
        return "其他职场服务"
    if study_domain == "时间/数字/交通/购物/餐饮":
        if surface in TIME_EXPRESSIONS or text_has_any(expression, meaning, ["time", "day", "week", "month", "year", "hour", "minute", "when", "時間", "日", "週", "月", "年", "分"]):
            return "时间日期"
        if surface in NUMBER_EXPRESSIONS or text_has_any(expression, meaning, ["number", "count", "how many", "gram", "kilogram", "meter", "kilometer", "番", "数", "一", "二", "三"]):
            return "数字数量"
        if surface in PRICE_EXPRESSIONS or text_has_any(expression, meaning, ["price", "money", "yen", "pay", "how much", "円", "値段", "金", "払"]):
            return "价格金钱"
        if surface in TRANSPORT_EXPRESSIONS or text_has_any(expression, meaning, ["train", "station", "bus", "car", "taxi", "traffic", "travel", "intersection", "駅", "電車", "車", "交通", "旅行", "乗"]):
            return "交通移动"
        if surface in SHOPPING_EXPRESSIONS or text_has_any(expression, meaning, ["buy", "sell", "shop", "store", "goods", "product", "greengrocer", "買", "売", "店", "商品"]):
            return "购物商品"
        if surface in FOOD_DINING_EXPRESSIONS or text_has_any(expression, meaning, ["food", "meal", "restaurant", "drink", "eat", "bread", "tea", "coffee", "curry", "butter", "cup", "glass", "spoon", "fork", "食", "飲", "料理", "パン", "茶"]):
            return "饮食餐厅"
        if surface in CLOTHING_EXPRESSIONS or text_has_any(expression, meaning, ["clothes", "shirt", "skirt", "trousers", "sweater", "coat", "wear", "服", "シャツ", "着"]):
            return "衣物穿戴"
        return "其他消费交通"
    if study_domain == "动作动词":
        if surface in ACTION_EXPRESSION_NOUNS:
            return "其他动作"
        if surface in COGNITION_ACTION_EXPRESSIONS:
            return "感知认知"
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
        if surface in QUALITY_STATE_EXPRESSIONS:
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
        if surface in PLACE_NATURE_EXPRESSIONS:
            return "其他自然物品"
        if surface in {"お皿", "かばん", "針", "気体"} or surface in OBJECT_TOOL_EXPRESSIONS or text_has_any(expression, meaning, ["tool", "machine", "thing", "object", "bag", "plate", "dish", "gas", "needle", "camera", "radio", "television", "pen", "calendar", "道具", "機械", "物"]):
            return "物品工具"
        return "其他自然物品"
    if study_domain == "方位/数量/助数词":
        if surface in COUNTER_EXPRESSIONS or keyword_in_chunk("counter", lower):
            return "助数词"
        if surface in DIRECTION_EXPRESSIONS or surface in DIRECTION_QUESTION_EXPRESSIONS or text_has_any(expression, meaning, ["behind", "rear", "direction", "above", "below", "where", "which way", "straight"]):
            return "方位位置"
        if surface in NUMBER_EXPRESSIONS or text_has_any(expression, meaning, ["number", "amount", "many", "few", "count", "how many", "数", "量"]):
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


def render_study_notes(group: str) -> str:
    difference, memory, exam = SEMANTIC_GROUP_STUDY_NOTES[group]
    return "\n".join(
        [
            "#### 关键区别",
            "",
            difference,
            "",
            "#### 记忆方法",
            "",
            memory,
            "",
            "#### 常见考点",
            "",
            exam,
        ]
    )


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
        lines.extend(["", f"### {group}", "", render_study_notes(group), "", table_rows(group_entries)])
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
