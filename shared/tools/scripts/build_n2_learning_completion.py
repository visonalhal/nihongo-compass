#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build full N2 grammar and vocabulary learning entrypoints."""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Iterable

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from shared.vocab.scripts.vocab import core as vocab_core

GRAMMAR_RAW = ROOT / "shared/community/data/grammar/raw/hanabira/n2.json"
GRAMMAR_NORMALIZED = ROOT / "shared/community/data/grammar/normalized.csv"
GRAMMAR_CURATION = ROOT / "shared/community/data/grammar/curation.csv"
GRAMMAR_CACHE = ROOT / "shared/community/data/grammar/learning-zh-cache.csv"
VOCAB_DATA = ROOT / "shared/vocab/data/jlpt-n2-n3-n4-n5.csv"
FORMATION_FAMILIES_DATA = ROOT / "shared/vocab/data/formation-families.csv"
WORD_FORMATION_OVERRIDES_DATA = ROOT / "shared/vocab/data/word-formation-overrides.csv"
VOCAB_RECALL_DATA = ROOT / "n2/progress/vocab-recall.csv"
GRAMMAR_FULL_DIR = ROOT / "n2/knowledge/grammar/full"
VOCAB_FULL_DIR = ROOT / "n2/knowledge/moji-goi/n2-full"
WORD_FORMATION_DIR = ROOT / "n2/knowledge/moji-goi/word-formation"
OLD_WORD_FAMILY_DIR = ROOT / "n2/knowledge/moji-goi/word-families"

FORMATION_ROUTES = (
    "affix_pattern",
    "verified_morpheme",
    "wago_family",
    "fixed_expression",
    "mimetic",
    "loanword",
    "kanji_compound",
    "wago_whole",
    "symbol",
)
FORMATION_FAMILY_FIELDS = [
    "family_id",
    "route",
    "title",
    "core_pattern_zh",
    "exam_signal",
    "learning_action",
    "priority",
    "confidence",
    "note",
]
WORD_FORMATION_OVERRIDE_FIELDS = [
    "expression",
    "reading",
    "primary_route",
    "family_id",
    "learning_note",
    "confidence",
    "review_status",
    "note",
]
VOCAB_RECALL_FIELDS = [
    "date",
    "expression",
    "reading",
    "primary_route",
    "test_type",
    "interval_days",
    "result",
    "error_type",
    "note",
]
RECALL_TEST_TYPES = {"meaning_recall", "reading_recall", "context_choice", "family_inference"}
RECALL_INTERVALS = {"3", "7", "30"}
RECALL_RESULTS = {"correct", "partial", "wrong"}
RECALL_ERROR_TYPES = {"none", "meaning", "reading", "formation", "collocation", "register"}
NEW_AFFIX_MORPHEME_IDS = {"suffix:感", "suffix:がち", "suffix:ぽい", "suffix:だらけ"}

ROUTE_LABELS = {
    "affix_pattern": "接辞格式",
    "verified_morpheme": "已审核词元",
    "wago_family": "和语家族",
    "fixed_expression": "固定表达",
    "mimetic": "拟声拟态",
    "loanword": "外来语",
    "kanji_compound": "汉字复合整词",
    "wago_whole": "和语整词",
    "symbol": "符号",
}
ROUTE_PAGES = {
    "affix_pattern": "01-affix-patterns.md",
    "verified_morpheme": "02-kanji-morpheme-families.md",
    "wago_family": "03-compound-verbs-wago.md",
    "fixed_expression": "04-fixed-expressions.md",
    "mimetic": "05-mimetics-reduplication.md",
    "loanword": "06-loanwords.md",
    "kanji_compound": "07-whole-word-routes.md",
    "wago_whole": "07-whole-word-routes.md",
    "symbol": "07-whole-word-routes.md",
}

GRAMMAR_GROUPS = {
    "discourse_connectors": ("01-discourse-connectors.md", "话题、连接和篇章衔接"),
    "formal_written": ("02-formal-written.md", "书面语、通知和正式表达"),
    "logic_connectors": ("03-logic-connectors.md", "因果、条件、逆接和推论"),
    "evaluation_limit": ("04-evaluation-limit.md", "评价、限定、推量和语气"),
    "structure_forms": ("05-structure-forms.md", "形式名词、结构框架和语序"),
    "reference_index": ("06-reference-index.md", "索引型表达和低频保留项"),
}

GROUP_SIGNALS = {
    "discourse_connectors": "先判断前后句是追加、转折、总结、换话题还是选择关系。",
    "formal_written": "多出现在通知、说明文、公告和正式书面语，先看名词前后关系。",
    "logic_connectors": "先找前句条件、原因、让步或依据，再判断后句结果。",
    "evaluation_limit": "先判断说话人评价、可能性、限度、反事实或语气强弱。",
    "structure_forms": "先把固定接续当成一个块，再回到前后修饰关系。",
    "reference_index": "先识别篇章功能，不要把低频连接词当成核心文法硬背。",
}

GROUP_BOUNDARIES = {
    "discourse_connectors": "它主要管句子之间的关系，不负责改变动词接续。错点通常在前后句方向。",
    "formal_written": "它偏书面和正式语域，口语题里要先确认是否符合场景。",
    "logic_connectors": "它要求前后句逻辑成立，只记中文意思会选错。",
    "evaluation_limit": "它经常带主观评价或限定条件，不能只按字面翻译。",
    "structure_forms": "它常整体进入语序题，拆错块会导致排序失败。",
    "reference_index": "它保留为识别项，做题时按篇章功能快速判断即可。",
}

GROUP_CONFUSIONS = {
    "discourse_connectors": "同组连接词：追加、转折、总结、换话题。",
    "formal_written": "同类书面表达：において、に関して、に基づいて、をめぐって。",
    "logic_connectors": "同类逻辑表达：からこそ、あげく、にもかかわらず、にしたがって。",
    "evaluation_limit": "同类语气表达：ものだ、わけだ、ことだ、に違いない、とは限らない。",
    "structure_forms": "同类结构块：こと、もの、ところ、うち、かけ、つつ。",
    "reference_index": "低频篇章表达之间容易混，先按话题功能而不是中文近义记。",
}

CONFUSION_LABELS = {
    "addition_listing": "追加列举：おまけに、しかも、なお、をはじめ。",
    "degree_limit": "程度限定：だけ、ほど、くらい、に限る、わずか。",
    "concession_family": "让步逆接：ても、にもかかわらず、とはいえ、ものの。",
    "formal_relation": "正式关系：に関して、に対して、をめぐって、において。",
    "time_stage": "时间阶段：うちに、際に、たびに、まま、つつある。",
    "basis_perspective": "根据视角：からすると、に基づいて、をもとに、上で。",
    "condition_family": "条件前提：としたら、ないことには、限り、次第で。",
    "cause_result": "原因结果：あげく、あまり、からこそ、ものだから。",
    "mono_family": "もの系：ものだ、ものか、ものなら、というものだ。",
    "koto_family": "こと系：ことだ、ことなく、ことから、ことだから。",
    "impossibility_probability": "可能/困难：かねる、かねない、ざるを得ない。",
    "obligation_no_choice": "义务/无选择：べき、ざるを得ない、しかない。",
    "wake_family": "わけ系：わけだ、わけではない、わけにはいかない。",
}

VOCAB_CLUSTER_ORDER = [
    "寒暄・敬语・服务固定句",
    "人物・身份・关系",
    "人际・沟通・关系",
    "情绪・态度・评价",
    "身体・健康・状态",
    "生活物品・工具・材料",
    "设备・机器・工具",
    "容器・包装・材料",
    "随身・衣物・日用品",
    "饮食・活动・日常场景",
    "外来语・片假名",
    "时间・顺序・频率",
    "地点・空间・地理",
    "交通・移动・路线",
    "数量・范围・程度",
    "助数词・数量表达",
    "接头接尾・构词",
    "学校・考试・学习",
    "公司・业务・组织",
    "金钱・交易・邮政",
    "文本・语言・符号",
    "出版・媒体・艺术",
    "社会・制度・规则",
    "自然・天气・地理",
    "科学・数学・技术",
    "原因・结果・影响",
    "方法・条件・手段",
    "目标・目的・用途",
    "变化・增减・发展",
    "比较・差异・对应",
    "判断・观点・结论",
    "抽象状态・性质",
    "动作・移动到达",
    "动作・手部操作",
    "动作・交流认知",
    "动作・变化处理",
    "动作・社会行为",
    "性质・い形容词",
    "性质・な形容词",
    "副词・程度频率方式",
    "其他・错题待细分",
]

VOCAB_CLUSTER_RANK = {name: index for index, name in enumerate(VOCAB_CLUSTER_ORDER)}

VOCAB_AREA_SPECS = [
    ("01-people-communication-keigo.md", "人物、人际、沟通、敬语", ["寒暄・敬语・服务固定句", "人物・身份・关系", "人际・沟通・关系", "情绪・态度・评价"]),
    ("02-life-body-items.md", "生活、身体、日用品", ["身体・健康・状态", "生活物品・工具・材料", "设备・机器・工具", "容器・包装・材料", "随身・衣物・日用品", "饮食・活动・日常场景", "外来语・片假名"]),
    ("03-time-space-quantity.md", "时间、空间、数量", ["时间・顺序・频率", "地点・空间・地理", "交通・移动・路线", "数量・范围・程度", "助数词・数量表达", "接头接尾・构词"]),
    ("04-school-work-money.md", "学校、职场、金钱服务", ["学校・考试・学习", "公司・业务・组织", "金钱・交易・邮政"]),
    ("05-text-media-language.md", "文字、语言、文本、媒体", ["文本・语言・符号", "出版・媒体・艺术"]),
    ("06-society-nature-science.md", "社会、自然、科学", ["社会・制度・规则", "自然・天气・地理", "科学・数学・技术"]),
    ("07-abstract-logic-evaluation.md", "抽象逻辑、因果、变化、评价", ["原因・结果・影响", "方法・条件・手段", "目标・目的・用途", "变化・增减・发展", "比较・差异・对应", "判断・观点・结论", "抽象状态・性质"]),
    ("08-action-verbs.md", "动作动词", ["动作・移动到达", "动作・手部操作", "动作・交流认知", "动作・变化处理", "动作・社会行为"]),
    ("09-qualities-adverbs.md", "性质、状态、形容词、副词", ["性质・い形容词", "性质・な形容词", "副词・程度频率方式"]),
    ("10-review-other.md", "错题待细分", ["其他・错题待细分"]),
]

VOCAB_AREA_FOR_CLUSTER = {
    cluster: (filename, title)
    for filename, title, clusters in VOCAB_AREA_SPECS
    for cluster in clusters
}

SEMANTIC_CLUSTER_MAP = {
    "家族称谓": "人物・身份・关系",
    "称呼人物": "人物・身份・关系",
    "职业身份": "人物・身份・关系",
    "学生教师": "人物・身份・关系",
    "敬语寒暄": "寒暄・敬语・服务固定句",
    "电话邮政服务": "金钱・交易・邮政",
    "关系交往": "人际・沟通・关系",
    "说话沟通": "人际・沟通・关系",
    "记忆思考": "动作・交流认知",
    "情绪感受": "情绪・态度・评价",
    "态度评价": "情绪・态度・评价",
    "评价状态": "情绪・态度・评价",
    "身体部位": "身体・健康・状态",
    "医疗健康": "身体・健康・状态",
    "住所房间": "生活物品・工具・材料",
    "家务日用品": "生活物品・工具・材料",
    "其他生活": "生活物品・工具・材料",
    "物品工具": "生活物品・工具・材料",
    "设备机器": "设备・机器・工具",
    "材料部件": "容器・包装・材料",
    "容器包装": "容器・包装・材料",
    "随身用品": "随身・衣物・日用品",
    "饮食餐厅": "饮食・活动・日常场景",
    "饮食动作": "饮食・活动・日常场景",
    "活动运动": "饮食・活动・日常场景",
    "衣物穿戴": "随身・衣物・日用品",
    "日历日期": "时间・顺序・频率",
    "时间日期": "时间・顺序・频率",
    "时间抽象": "时间・顺序・频率",
    "时长频率": "时间・顺序・频率",
    "频率时间副词": "副词・程度频率方式",
    "地点空间": "地点・空间・地理",
    "地点设施": "地点・空间・地理",
    "山川地貌": "自然・天气・地理",
    "天体空间": "自然・天气・地理",
    "天气自然": "自然・天气・地理",
    "自然物质": "自然・天气・地理",
    "自然现象": "自然・天气・地理",
    "植物": "自然・天气・地理",
    "动物": "自然・天气・地理",
    "科学技术": "科学・数学・技术",
    "交通移动": "交通・移动・路线",
    "方位位置": "地点・空间・地理",
    "数字数量": "数量・范围・程度",
    "范围限定": "数量・范围・程度",
    "范围顺序": "数量・范围・程度",
    "数量范围": "数量・范围・程度",
    "数量范围": "数量・范围・程度",
    "助数词": "助数词・数量表达",
    "学校场所": "学校・考试・学习",
    "课程学习": "学校・考试・学习",
    "资料文具": "学校・考试・学习",
    "考试作业": "学校・考试・学习",
    "公司组织": "公司・业务・组织",
    "会议业务": "公司・业务・组织",
    "公共服务": "公司・业务・组织",
    "其他职场服务": "公司・业务・组织",
    "价格金钱": "金钱・交易・邮政",
    "购物商品": "金钱・交易・邮政",
    "语言文本": "文本・语言・符号",
    "语言单位": "文本・语言・符号",
    "信息表达": "文本・语言・符号",
    "文本作品": "出版・媒体・艺术",
    "媒体作品": "出版・媒体・艺术",
    "乐器音响": "出版・媒体・艺术",
    "社会人生": "社会・制度・规则",
    "社会文化": "社会・制度・规则",
    "规则制度": "社会・制度・规则",
    "组织制度": "社会・制度・规则",
    "原因结果": "原因・结果・影响",
    "方法条件": "方法・条件・手段",
    "目标目的": "目标・目的・用途",
    "变化增减": "变化・增减・发展",
    "变化开始结束": "变化・增减・发展",
    "自然变化": "变化・增减・发展",
    "状态持续变化": "变化・增减・发展",
    "损坏消失": "变化・增减・发展",
    "比较差异": "比较・差异・对应",
    "判断评价": "判断・观点・结论",
    "抽象状态": "抽象状态・性质",
    "指示疑问": "抽象状态・性质",
    "连接转折": "原因・结果・影响",
    "程度方式": "副词・程度频率方式",
    "程度副词": "副词・程度频率方式",
    "方式状态副词": "副词・程度频率方式",
    "い形容词": "性质・い形容词",
    "な形容词": "性质・な形容词",
    "颜色外观": "抽象状态・性质",
    "可能存在": "抽象状态・性质",
    "移动到达": "动作・移动到达",
    "出入放置": "动作・移动到达",
    "穿戴生活": "动作・手部操作",
    "生活动作": "动作・手部操作",
    "身体动作": "动作・手部操作",
    "手部操作": "动作・手部操作",
    "加工整理": "动作・手部操作",
    "说话交流": "动作・交流认知",
    "感知认知": "动作・交流认知",
    "给予取得": "动作・交流认知",
    "应对解决": "动作・变化处理",
    "制作工作": "动作・变化处理",
    "状态对应": "动作・变化处理",
    "社会行为": "动作・社会行为",
    "协作参加": "动作・社会行为",
    "规则责任": "动作・社会行为",
    "情绪反应": "情绪・态度・评价",
}

VOCAB_EXACT_CLUSTER_OVERRIDES = {
    "おはよう": "寒暄・敬语・服务固定句",
    "こんばんは": "寒暄・敬语・服务固定句",
    "ごちそうさま": "寒暄・敬语・服务固定句",
    "お元気で": "寒暄・敬语・服务固定句",
    "お帰り": "寒暄・敬语・服务固定句",
    "すまない": "寒暄・敬语・服务固定句",
    "申し訳ない": "寒暄・敬语・服务固定句",
    "恐縮": "寒暄・敬语・服务固定句",
    "さようなら": "寒暄・敬语・服务固定句",
    "バイバイ": "寒暄・敬语・服务固定句",
    "はい": "寒暄・敬语・服务固定句",
    "ええと": "寒暄・敬语・服务固定句",
    "伯父さん": "人物・身份・关系",
    "小父さん": "人物・身份・关系",
    "坊っちゃん": "人物・身份・关系",
    "女房": "人物・身份・关系",
    "末っ子": "人物・身份・关系",
    "大工": "人物・身份・关系",
    "巡査": "人物・身份・关系",
    "判事": "人物・身份・关系",
    "武士": "人物・身份・关系",
    "弟子": "人物・身份・关系",
    "司会": "人物・身份・关系",
    "神様": "人物・身份・关系",
    "交流": "人际・沟通・关系",
    "知り合い": "人际・沟通・关系",
    "おやつ": "饮食・活动・日常场景",
    "お出掛け": "饮食・活动・日常场景",
    "一休み": "饮食・活动・日常场景",
    "夕刊": "出版・媒体・艺术",
    "民謡": "出版・媒体・艺术",
    "用語": "文本・语言・符号",
    "文体": "文本・语言・符号",
    "直流": "科学・数学・技术",
    "電流": "科学・数学・技术",
    "発電": "科学・数学・技术",
    "望遠鏡": "科学・数学・技术",
    "日用品": "生活物品・工具・材料",
    "倉庫": "生活物品・工具・材料",
}


def has_any(text: str, tokens: Iterable[str]) -> bool:
    return any(token and token in text for token in tokens)


def vocab_surface(entry: dict) -> str:
    expression = entry.get("expression", "")
    return vocab_core.first_expression(expression) if expression else ""


def vocab_text(entry: dict, include_domain: bool = False) -> str:
    parts = [
        entry.get("expression", ""),
        entry.get("reading", ""),
        entry.get("meaning_zh", ""),
        entry.get("meaning_en", ""),
        entry.get("dict_gloss", ""),
        entry.get("semantic_group", ""),
        entry.get("pos", ""),
        entry.get("inflection_type", ""),
    ]
    if include_domain:
        parts.append(entry.get("study_domain", ""))
    return " ".join(parts).lower()


def is_katakana_surface(surface: str) -> bool:
    compact = re.sub(r"[・ー/;；\s()（）=＝~〜～]", "", surface)
    return bool(compact) and bool(re.fullmatch(r"[ァ-ヶ]+", compact))


def read_csv(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8") as handle:
        return [{key: value.strip() for key, value in row.items()} for row in csv.DictReader(handle)]


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def load_grammar_cache() -> dict[str, str]:
    if not GRAMMAR_CACHE.exists():
        return {}
    return {
        row["source_text"]: row["zh_text"]
        for row in read_csv(GRAMMAR_CACHE)
        if row.get("source_text") and row.get("zh_text")
    }


def write_grammar_cache(cache: dict[str, str]) -> None:
    GRAMMAR_CACHE.parent.mkdir(parents=True, exist_ok=True)
    with GRAMMAR_CACHE.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["source_text", "zh_text"], lineterminator="\n")
        writer.writeheader()
        for source_text in sorted(cache):
            writer.writerow({"source_text": source_text, "zh_text": cache[source_text]})


def fallback_grammar_zh(text: str, group: str) -> str:
    text = text.strip()
    replacements = [
        ("Indicates alternatives", "表示二选一或多选一"),
        ("Expresses", "表示"),
        ("Expressing", "表示"),
        ("Indicates", "表示"),
        ("used to", "用于"),
        ("addition", "追加信息"),
        ("cause-and-effect", "因果关系"),
        ("topic", "话题"),
        ("condition", "条件"),
        ("contrast", "对比或转折"),
        ("emphasis", "强调"),
        ("possibility", "可能性"),
        ("certainty", "确定判断"),
        ("purpose", "目的"),
        ("result", "结果"),
    ]
    lowered = text
    for src, dst in replacements:
        lowered = lowered.replace(src, dst)
    if re.search(r"[A-Za-z]{3,}", lowered):
        return GROUP_SIGNALS.get(group, "按本组功能判断前后句关系。")
    return lowered or GROUP_SIGNALS.get(group, "按本组功能判断前后句关系。")


def translate_grammar_texts(texts: Iterable[str], translate_online: bool) -> dict[str, str]:
    cache = load_grammar_cache()
    missing = sorted({text.strip() for text in texts if text.strip() and text.strip() not in cache})
    if translate_online and missing:
        translated = vocab_core.google_translate_batch(missing)
        for source, zh in translated.items():
            cache[source] = zh
        write_grammar_cache(cache)
    return cache


def grammar_rows(translate_online: bool) -> list[dict]:
    normalized = {row["grammar_id"]: row for row in read_csv(GRAMMAR_NORMALIZED)}
    curation = {row["grammar_id"]: row for row in read_csv(GRAMMAR_CURATION)}
    raw = json.loads(GRAMMAR_RAW.read_text(encoding="utf-8"))
    raw_by_title = {row["title"]: row for row in raw}
    texts = []
    for row in normalized.values():
        texts.append(row.get("meaning_en", ""))
        raw_row = raw_by_title.get(row.get("title", ""), {})
        examples = raw_row.get("examples") or []
        if examples:
            texts.append(examples[0].get("en", ""))
    zh_cache = translate_grammar_texts(texts, translate_online=translate_online)

    rows = []
    for grammar_id, row in normalized.items():
        cur = curation[grammar_id]
        raw_row = raw_by_title.get(row.get("title", ""), {})
        examples = raw_row.get("examples") or []
        example = examples[0] if examples else {}
        group = cur["function_group"]
        meaning_en = row.get("meaning_en", "")
        example_en = example.get("en", "")
        rows.append(
            {
                **row,
                **cur,
                "meaning_zh": zh_cache.get(meaning_en) or fallback_grammar_zh(meaning_en, group),
                "example_jp": example.get("jp", ""),
                "example_zh": zh_cache.get(example_en) or fallback_grammar_zh(example_en, group),
            }
        )
    return rows


def grammar_block(row: dict) -> str:
    signal = row.get("exam_signal_zh") or GROUP_SIGNALS[row["function_group"]]
    confusion = confusion_label(row.get("confusion_group", ""), row["function_group"])
    return "\n".join(
        [
            f"### {row['grammar_id']}：{row['pattern']}",
            "",
            f"- 来源：`{row['grammar_id']}` / `shared/community/data/grammar/normalized.csv` / `shared/community/data/grammar/raw/hanabira/n2.json`",
            f"- 状态：`{row['include_status']}`；priority `{row['priority']}`；分组 `{row['function_group']} / {row['sub_group']}`",
            f"- 接续：`{row['formation']}`",
            f"- 核心判断：{row['meaning_zh']}",
            f"- 语义边界：{GROUP_BOUNDARIES[row['function_group']]}",
            f"- 考试信号：{signal}",
            f"- 易混：{confusion}",
            f"- 例句：{row['example_jp'] or '例句待从错题补入。'}",
            f"  - 中文：{row['example_zh']}",
            f"- 小测：看到 `{row['pattern']}`，先写出它连接的前后内容，再判断是否符合“{signal}”。",
            f"- 错题回流：知识错回本卡；执行慢回 `n2/exam/timing.md`；阅读定位错回 `n2/exam/reading.md`。",
        ]
    )


def confusion_label(value: str, group: str) -> str:
    labels = [
        CONFUSION_LABELS.get(part.strip(), part.strip())
        for part in re.split(r"[;；]", value)
        if part.strip()
    ]
    return "；".join(labels) if labels else GROUP_CONFUSIONS[group]


def build_grammar(translate_online: bool) -> None:
    rows = grammar_rows(translate_online=translate_online)
    by_group: dict[str, list[dict]] = defaultdict(list)
    for row in rows:
        by_group[row["function_group"]].append(row)

    index_lines = [
        "# N2 全量语法学习入口",
        "",
        "本目录把 Hanabira N2 grammar 的 191 条元数据全部转成可学习卡片。这里不是只做索引；每条都有来源、接续、核心判断、边界、考试信号、易混、例句和回流。",
        "",
        "| 分组 | 数量 | 页面 |",
        "|---|---:|---|",
    ]
    for group, (filename, title) in GRAMMAR_GROUPS.items():
        group_rows = sorted(by_group[group], key=lambda row: row["grammar_id"])
        index_lines.append(f"| {title} | {len(group_rows)} | [{filename}]({filename}) |")
        lines = [
            f"# N2 全量语法：{title}",
            "",
            f"本页 {len(group_rows)} 条。所有条目都来自 `shared/community/data/grammar/**`，中文说明为学习化改写或翻译缓存。",
            "",
        ]
        lines.extend(grammar_block(row) + "\n" for row in group_rows)
        write_text(GRAMMAR_FULL_DIR / filename, "\n".join(lines))
    index_lines.extend(
        [
            "",
            "## 验收口径",
            "",
            "- 191 条 `hanabira-n2-*` 必须全部出现在本目录。",
            "- 每条必须包含来源、接续、核心判断、语义边界、考试信号、易混、例句、小测和错题回流。",
            "- 原 `n2/knowledge/grammar/01-05` 仍作为 core 精读页；本目录负责全量覆盖。",
        ]
    )
    write_text(GRAMMAR_FULL_DIR / "index.md", "\n".join(index_lines))


def generic_vocab_signal(signal: str) -> bool:
    return (
        not signal
        or signal.startswith("按文章功能记；先判断它在句中表示范围、变化、评价还是条件")
        or signal.startswith("按 `")
        or signal.startswith("按动作主体、对象和结果记；先确认自他和搭配。小类：")
        or "小类：其他抽象" in signal
    )


def cluster_signal(cluster: str) -> str:
    signals = {
        "寒暄・敬语・服务固定句": "按场景和说话人关系记；先判断是寒暄、道歉、服务应答还是敬语固定句。",
        "人物・身份・关系": "先判断人物身份和关系，不要和地点、组织名混背。",
        "人际・沟通・关系": "和说话动作、联系对象、关系变化一起记。",
        "情绪・态度・评价": "先判断评价方向是正面、负面、中立，阅读题常用来抓作者态度。",
        "身体・健康・状态": "按身体部位、症状、护理和健康指标记；听力场景反应要快。",
        "生活物品・工具・材料": "按实物用途记；优先绑定“用来做什么”。",
        "设备・机器・工具": "先看功能：提醒、测量、拍摄、控制还是加工；听力常考故障和使用方法。",
        "容器・包装・材料": "按盛放、包裹、材质和部件记；阅读常考材料说明，听力常考餐具和包装。",
        "随身・衣物・日用品": "按出门携带、穿戴和日常使用流程记；听力常考遗失物和外观描述。",
        "饮食・活动・日常场景": "按餐饮、休闲、活动场景记；听力常和预约、集合、菜单一起出现。",
        "外来语・片假名": "先读准片假名，再按真实物品或概念确认意思，避免被中文音译带偏。",
        "时间・顺序・频率": "抓时间轴、先后、频率和阶段变化。",
        "地点・空间・地理": "先判断位置、范围、方向或地理对象。",
        "交通・移动・路线": "和路线、出入口、交通工具、邮送移动一起记。",
        "数量・范围・程度": "注意范围、比例、上限下限和程度强弱。",
        "助数词・数量表达": "和前面的数字、后面的名词一起背，重点是单位边界。",
        "接头接尾・构词": "按前缀、后缀、复合规则记；不要当独立名词硬背。",
        "学校・考试・学习": "按课程、考试、资料、学习动作和校园场景记。",
        "公司・业务・组织": "按业务、会议、组织、岗位和职场流程记。",
        "金钱・交易・邮政": "按费用、收据、邮寄、交易和服务手续记。",
        "文本・语言・符号": "抓题目、说明、符号、文字和语言单位。",
        "出版・媒体・艺术": "按作品、文章、音乐、影像、展览和演出记。",
        "社会・制度・规则": "抓制度、法律、组织、公共规则和社会身份。",
        "自然・天气・地理": "按自然物、天气、地貌、动植物和环境现象记。",
        "科学・数学・技术": "按公式、单位、测量、机械、电气、实验和技术对象记。",
        "原因・结果・影响": "读解里先看前后因果方向，是原因、结果、契机还是影响。",
        "方法・条件・手段": "判断它是方法、条件、手段、处理方式还是依据。",
        "目标・目的・用途": "看它回答“为了什么、用来做什么、目标是什么”。",
        "变化・增减・发展": "看状态是否开始、停止、扩大、缩小、完成、持续或转移。",
        "比较・差异・对应": "抓相同、不同、对应、正反和比较对象。",
        "判断・观点・结论": "抓意见、评价、结论、正确性和必要性。",
        "抽象状态・性质": "把抽象状态和性质边界记清，不按单个中文近义硬背。",
        "动作・移动到达": "确认动作方向、起点、终点和是否到达。",
        "动作・手部操作": "确认动作对象、工具和结果状态。",
        "动作・交流认知": "确认谁对谁说、知道、理解、记忆或传达。",
        "动作・变化处理": "确认处理对象和处理后的状态变化。",
        "动作・社会行为": "确认动作主体、对象和社会场景。",
        "性质・い形容词": "按修饰对象和正负评价记，注意い形容词活用。",
        "性质・な形容词": "按修饰对象和语气强弱记，注意な/に接续。",
        "副词・程度频率方式": "必须和后面的动词或形容词一起记，不孤立背。",
        "其他・错题待细分": "暂时保留为错题回流入口；遇到真实错题再拆小类。",
    }
    return signals[cluster]


def vocab_signal(entry: dict) -> str:
    signal = entry.get("exam_signal", "")
    if not generic_vocab_signal(signal):
        return signal
    return cluster_signal(vocab_cluster(entry))


def vocab_cluster(entry: dict) -> str:
    expression = entry.get("expression", "")
    surface = vocab_surface(entry)
    meaning_zh = entry.get("meaning_zh", "")
    semantic = entry.get("semantic_group", "")
    domain = entry.get("study_domain", "")
    pos = entry.get("pos", "")
    inflection = entry.get("inflection_type", "")
    text = vocab_text(entry)

    if "助数词" in semantic or (expression.startswith("～") and has_any(text, ["counter", "count for", "几", "数", "助数"])):
        return "助数词・数量表达"
    if expression.startswith(("～", "〜")) or surface.endswith(("～", "〜")):
        return "接头接尾・构词"
    if surface in VOCAB_EXACT_CLUSTER_OVERRIDES:
        return VOCAB_EXACT_CLUSTER_OVERRIDES[surface]

    if semantic in SEMANTIC_CLUSTER_MAP and not semantic.startswith("其他"):
        return SEMANTIC_CLUSTER_MAP[semantic]

    if domain == "动作动词":
        if has_any(text, ["行", "来", "戻", "出", "入", "向", "移", "寄", "近", "離", "通", "登", "下", "越", "移", "移动", "到达", "go", "come", "return", "move", "approach", "leave", "pass", "arrive", "enter"]):
            return "动作・移动到达"
        if has_any(text, ["持", "押", "引", "切", "貼", "取", "手", "扱", "投", "拾", "拭", "磨", "結", "巻", "触", "揉", "撫", "被", "薄", "操作", "hold", "push", "pull", "cut", "paste", "take", "pick", "wipe", "polish", "tie", "twist", "rub", "stroke", "cover", "dilute"]):
            return "动作・手部操作"
        if has_any(text, ["言", "話", "聞", "知", "思", "覚", "考", "伝", "答", "尋", "交流", "认知", "say", "speak", "hear", "know", "think", "remember", "tell", "answer", "ask"]):
            return "动作・交流认知"
        if has_any(text, ["変", "増", "減", "処理", "解決", "修", "壊", "直", "崩", "縮", "静", "汚", "止", "消", "变化", "处理", "change", "increase", "decrease", "solve", "repair", "collapse", "shrink", "quieten", "calm", "pollute", "stop", "disappear"]):
            return "动作・变化处理"
        return "动作・社会行为"

    if pos == "副词" or "副词" in inflection:
        return "副词・程度频率方式"
    if "い形容词" in inflection or semantic == "い形容词":
        return "性质・い形容词"
    if "な形容词" in inflection or semantic == "な形容词":
        return "性质・な形容词"

    if has_any(text, ["いきなり", "ぎっしり", "こっそり", "さっさと", "しみじみ", "ずらり", "せっせと", "せめて", "そうっと", "のろのろ", "ぴたり", "めっきり", "大凡", "少なくとも", "流石", "絶えず", "続々", "却って", "果して", "all of a sudden", "suddenly", "tightly", "fully", "secretly", "stealthily", "quickly", "keenly", "deeply", "heartily", "in a line", "in a row", "busily", "at least", "softly", "cautiously", "gently", "slowly", "sluggishly", "exactly", "remarkably", "about", "approximately", "indeed", "truly", "constantly", "successively", "on the contrary", "rather", "as expected"]):
        return "副词・程度频率方式"

    if has_any(text, ["いって", "お待たせ", "お邪魔", "おかげ", "ご苦労", "御中", "ごちそうさま", "敬語", "謙遜", "恐縮です", "ください", "寒暄", "敬语", "礼貌", "服务", "please", "take care", "good-bye", "bye bye", "sorry", "excuse me", "cheers", "yes", "welcome", "pardon", "thank you for the meal"]):
        return "寒暄・敬语・服务固定句"
    if has_any(text, ["長男", "長女", "夫妻", "叔父", "小母", "伯父", "坊や", "坊っちゃん", "女房", "姪", "子孫", "祖先", "先祖", "家主", "名字", "氏名", "役人", "職", "人事", "人差指", "人通り", "人類", "人物", "身份", "朋友", "夫妇", "官员", "uncle", "maid", "landlord", "surname", "ancestor", "descendant", "baby", "boy", "son", "wife", "niece", "bride", "princess", "king", "emperor", "soldier", "priest", "monk", "worker", "player", "journalist", "veteran", "model", "cook", "waitress", "stewardess"]):
        return "人物・身份・关系"
    if has_any(text, ["交流", "仲直り", "知り合い", "繋がり", "相互", "relationship", "acquaintance", "reconciliation", "mutual", "reciprocal", "contact", "communication", "farewell", "send-off"]):
        return "人际・沟通・关系"
    if has_any(text, ["嬉", "悲", "嫌", "恨", "惨", "謙虚", "ありがたい", "危うい", "荒い", "粗い", "皮肉", "苦心", "呑気", "平気", "狡い", "生意気", "欲張り", "謙虚", "謙遜", "醜い", "失恋", "油断", "評価", "态度", "怨恨", "感恩", "谦虚", "危险", "粗鲁", "vague", "ambiguous", "rough", "insistent", "obstinate", "slovenly", "shameful", "indecent", "absurd", "confused", "unavoidable", "rude", "violent", "candid", "proper", "appropriate", "greedy", "passive", "sly", "modesty", "humble", "ugly", "sarcasm", "cynicism", "grateful", "thankful", "sorrow", "resentment", "carefree", "optimistic", "regret", "disappointment", "unhappiness", "broken heart", "unrequited love", "negligence", "unpreparedness"]):
        return "情绪・态度・评价"
    if has_any(text, ["あくび", "くしゃみ", "しゃっくり", "へそ", "まぶた", "めまい", "親指", "中指", "小指", "唇", "肘", "爪", "皮膚", "血圧", "看病", "育児", "気圧", "包帯", "吐き気", "消化", "消毒", "輸血", "火傷", "薬局", "診断", "死体", "寿命", "身体", "健康", "护理", "血压", "拇指", "嘴唇", "喷嚏", "哈欠", "yawn", "sneeze", "hiccup", "navel", "eyelid", "dizziness", "thumb", "middle finger", "little finger", "lip", "elbow", "skin", "blood pressure", "bandage", "nausea", "digestion", "disinfection", "pharmacy", "diagnosis", "corpse", "life span", "tooth", "toothpaste", "nursing", "childcare", "medical", "patient", "contagion", "blood transfusion", "burn", "scald"]):
        return "身体・健康・状态"
    if has_any(text, ["うどん", "お代わり", "ガム", "ランチ", "メニュー", "刺身", "汁", "献立", "調味料", "温泉", "宴会", "乾杯", "海水浴", "遠足", "園芸", "演劇", "かるた", "娯楽", "将棋", "相撲", "競馬", "花火", "盆", "料理", "活动", "聚会", "温泉", "园艺", "远足", "海水浴", "noodle", "second helping", "chewing gum", "lunch", "menu", "sliced raw fish", "soup", "condiment", "seasoning", "party", "banquet", "horticulture", "gardening", "theatrical", "playing cards", "recreation", "leisure", "gymnastics", "sumo", "horse racing", "fireworks", "festival of the dead", "sea bathing", "trip", "picnic", "marathon", "tennis"]):
        return "饮食・活动・日常场景"
    if has_any(text, ["雨戸", "あみもの", "絵の具", "煙突", "乾電池", "蛍光灯", "毛糸", "毛皮", "釘", "櫛", "紙屑", "剃刀", "瓦", "煉瓦", "やかん", "ろうそく", "たんす", "じゅうたん", "ねじ", "のこぎり", "ばね", "アンテナ", "インキ", "ウール", "エプロン", "カセット", "カバー", "カラー", "コンクリート", "コンセント", "ゴム", "シャッター", "シーツ", "スカーフ", "ストッキング", "スリッパ", "セメント", "タイア", "ダイヤモンド", "バケツ", "バック", "バンド", "パンツ", "ビニール", "ピストル", "ファスナー", "フライパン", "ブラウス", "ブラシ", "ブローチ", "ペンチ", "マスク", "マフラー", "リボン", "レインコート", "ロッカー", "ワンピース", "判子", "冠", "包丁", "匙", "口紅", "座布団", "戸棚", "扇子", "扇風機", "文房具", "木材", "枕", "栓", "材木", "梯子", "箒", "糊", "綱", "蓋", "蛇口", "看板", "鉢", "釜", "針金", "銅", "錆", "部品", "電柱", "電池", "電球", "香水", "水筒", "瓶詰", "浴衣", "草履", "裁縫", "手帳", "手拭い", "寝台", "芯", "工具", "材料", "电池", "烟囱", "毛线", "瓦", "混凝土", "口红", "水井", "knitting", "carpet", "drawer", "screw", "saw", "kettle", "candle", "antenna", "ink", "wool", "apron", "cassette", "cover", "concrete", "power outlet", "rubber", "shutter", "sheet", "scarf", "stocking", "slipper", "cement", "tire", "bucket", "bag", "underpants", "vinyl", "pistol", "zipper", "frying pan", "blouse", "brush", "brooch", "pliers", "mask", "ribbon", "raincoat", "locker", "dress", "seal", "kitchen knife", "spoon", "lipstick", "cushion", "cupboard", "folding fan", "stationery", "lumber", "pillow", "stopper", "cork", "ladder", "broom", "glue", "rope", "lid", "faucet", "signboard", "bowl", "pot", "wire", "copper", "rust", "parts", "battery", "light bulb", "perfume", "canteen", "flask", "water bottle", "kimono", "sandal", "sewing", "notebook", "towel", "bed", "wick"]):
        return "生活物品・工具・材料"

    if is_katakana_surface(surface) and not has_any(text, ["language", "romanization", "katakana"]):
        return "外来语・片假名"

    if has_any(text, ["以降", "以後", "明け方", "幾分", "一段と", "いよいよ", "漸く", "先程", "再三", "元々", "毎～", "水曜", "直後", "祝日", "西暦", "絶えず", "続々", "飽くまで", "～振り", "～間", "時間割", "時", "期間", "此后", "黎明", "课程表", "时间", "顺序", "频率", "之后", "最后", "one by one", "repeatedly", "at last", "finally", "at once", "immediately", "formerly", "originally", "current", "present", "future", "every", "wednesday", "holiday", "successively", "constantly", "after this", "from now on", "hereafter", "weekday", "deadline", "period", "interval"]):
        return "时间・顺序・频率"
    if has_any(text, ["あちらこちら", "足元", "井戸", "緯度", "経度", "運河", "温帯", "寒帯", "関西", "関東", "海洋", "境界", "垣根", "地点", "付近", "列島", "半島", "南北", "北極", "南極", "周辺", "団地", "広場", "床の間", "敷地", "水平線", "流域", "盆地", "農村", "通路", "頂点", "隙間", "山林", "農村", "下町", "正門", "正面", "地点", "空间", "纬度", "经度", "运河", "温带", "寒带", "边界", "here and there", "water well", "latitude", "longitude", "canal", "waterway", "temperate zone", "frigid zone", "ocean", "boundary", "nearby", "neighborhood", "island", "peninsula", "north pole", "south pole", "district", "plaza", "site", "horizon", "basin", "passage", "summit", "crack", "opening", "rural", "countryside", "old parts of town", "main gate", "front", "at one's feet", "footprint", "whereabouts"]):
        return "地点・空间・地理"
    if has_any(text, ["改札", "開通", "貨物", "出張", "バック", "プラットホーム", "ヘリコプター", "モノレール", "線路", "直通", "脱線", "送料", "郵送", "鉄橋", "交通", "路线", "验票", "货运", "倒车", "出差", "ticket", "platform", "helicopter", "monorail", "track", "direct connection", "derailment", "postage", "mailing", "railway", "bridge", "route", "entrance", "exit"]):
        return "交通・移动・路线"
    if has_any(text, ["センチ", "ミリ", "リットル", "分数", "整数", "四捨五入", "過半数", "割合", "率", "率直", "大勢", "容量", "容積", "体積", "寸法", "大小", "濃度", "満点", "点数", "零点", "複数", "重量", "限度", "過剰", "長短", "正味", "数量", "范围", "多数", "程度", "centimeter", "milli", "liter", "fraction", "integer", "rounding", "majority", "rate", "ratio", "percentage", "capacity", "volume", "size", "dimension", "concentration", "density", "score", "marks", "zero", "plural", "multiple", "heavyweight", "limit", "excess", "length", "net weight", "each", "individual", "both"]):
        return "数量・范围・程度"
    if has_any(text, ["仮名", "かたかな", "形容詞", "英和", "漢和", "記号", "括弧", "形式", "文字", "五十音", "代名詞", "下線", "原稿", "台詞", "和英", "文脈", "方程式", "括弧", "熟語", "符号", "部首", "矢印", "述語", "ローマ字", "用語", "语言", "文本", "符号", "假名", "括号", "词典", "katakana", "accent", "syllabary", "pronoun", "underline", "manuscript", "speech", "words", "line", "japanese-english", "english-japanese", "context", "equation", "idiom", "symbol", "code", "radical", "arrow", "predicate", "romanization", "roman letters", "term", "terminology", "alphabet", "grammar"]):
        return "文本・语言・符号"
    if has_any(text, ["ひゃっかじてん", "オルガン", "オーケストラ", "コーラス", "スライド", "ポスター", "プログラム", "リズム", "俳句", "写生", "名作", "古典", "彫刻", "役者", "撮影", "放送", "社説", "表紙", "編集", "録音", "随筆", "解説", "評論", "鑑賞", "伝記", "文体", "筆者", "筆記", "粗筋", "索引", "見出し", "要旨", "要領", "出版", "媒体", "艺术", "encyclopedia", "organ", "orchestra", "chorus", "slide", "poster", "program", "rhythm", "haiku", "sketching", "masterpiece", "classic", "carving", "sculpture", "actor", "photographing", "broadcast", "editorial", "front cover", "editing", "recording", "essay", "explanation", "commentary", "criticism", "critique", "appreciation", "biography", "literary style", "writer", "author", "note taking", "outline", "synopsis", "index", "heading", "gist", "summary", "publication", "magazine", "newspaper", "song", "picture", "painting"]):
        return "出版・媒体・艺术"
    if has_any(text, ["公務", "商業", "商店", "打合せ", "休業", "給与", "研修", "警備", "月給", "本部", "募集", "採点", "応対", "応接", "整備", "検討", "重役", "領収", "通帳", "賞金", "貯蔵", "貸し出し", "税関", "会社", "业务", "商业", "商店", "会议", "工资", "培训", "警备", "closure", "shutdown", "salary", "training", "security", "headquarters", "recruitment", "marking", "grading", "reception", "maintenance", "director", "executive", "receipt", "voucher", "bankbook", "prize", "storage", "lending", "loan", "customs", "bonus", "business", "workplace"]):
        return "公司・业务・组织"
    if has_any(text, ["学校", "試験", "受験", "時間割", "講義", "課題", "キャンパス", "コース", "ゼミ", "チョーク", "プリント", "初級", "初歩", "助教授", "講師", "幼稚園", "文房具", "採点", "研修", "课程", "考试", "学习", "campus", "course", "seminar", "chalk", "print", "handout", "elementary level", "assistant professor", "lecturer", "kindergarten", "examination", "school", "student", "training"]):
        return "学校・考试・学习"
    if has_any(text, ["つうか", "免税", "課税", "有料", "割引", "差し引き", "領収", "送料", "通帳", "賞金", "貸し出し", "currency", "tax exemption", "taxation", "paid", "fee", "discount", "deduction", "receipt", "postage", "bankbook", "prize", "lending", "loan", "fare", "charge", "cost"]):
        return "金钱・交易・邮政"
    if has_any(text, ["規準", "基礎", "基盤", "基地", "共産", "課税", "公務", "公式", "制度", "兵隊", "儀式", "国王", "国立", "天皇", "専制", "民主", "民間", "私立", "総理大臣", "自治", "自衛", "盗難", "葬式", "税関", "連合", "政党", "憲法", "法律", "社会", "制度", "规则", "税", "标准", "基础", "共产主义", "official", "formula", "formality", "communist", "soldier", "ceremony", "rite", "ritual", "king", "national", "emperor", "despotism", "autocracy", "democratic", "private", "civilian", "prime minister", "self-government", "self-defense", "theft", "robbery", "funeral", "customs", "union", "alliance", "political party", "public", "nation", "territory", "crime", "law", "rule", "penalty", "punishment", "religion"]):
        return "社会・制度・规则"
    if has_any(text, ["こうよう", "三日月", "火口", "火山", "紅葉", "杉", "森林", "植木", "水滴", "水産", "水素", "水蒸気", "淡水", "温室", "溶岩", "滝", "漁師", "虹", "竹", "耕地", "農薬", "金魚", "陽射", "風船", "飢饉", "養分", "液体", "地盤", "木材", "原料", "原始", "自然", "天气", "maple", "crescent moon", "crater", "volcano", "cedar", "forest", "garden shrubs", "water drop", "marine products", "hydrogen", "water vapor", "fresh water", "greenhouse", "lava", "waterfall", "fisherman", "rainbow", "bamboo", "arable land", "agricultural chemicals", "goldfish", "sunlight", "balloon", "famine", "nutrient", "liquid", "ground", "raw material", "primeval", "ocean", "climate", "atmospheric", "steam"]):
        return "自然・天气・地理"
    if has_any(text, ["かけざん", "掛け算", "割算", "引算", "三角", "四角", "四角い", "正方形", "長方形", "楕円", "図形", "図表", "円周", "半径", "直径", "直線", "曲線", "斜", "斜め", "垂直", "凸凹", "ダイヤグラム", "オートメーション", "モーター", "測定", "測量", "統計", "確率", "磁石", "観測", "角度", "重力", "顕微鏡", "電力", "電波", "発電", "真空", "圧縮", "加熱", "加速", "加速度", "循環", "分解", "混合", "構造", "技術", "科学", "数学", "技术", "压缩", "液体", "重力", "概率", "显微镜", "曲线", "multiplication", "division", "subtraction", "triangle", "square", "rectangle", "ellipse", "figure", "chart", "diagram", "circumference", "radius", "diameter", "straight line", "curve", "diagonal", "vertical", "perpendicular", "unevenness", "automation", "motor", "measurement", "surveying", "statistics", "probability", "magnet", "observation", "angle", "gravity", "microscope", "electric power", "electro-magnetic", "generation", "vacuum", "compression", "heating", "acceleration", "circulation", "analysis", "disassembly", "mixing", "structure", "technology", "device", "equipment"]):
        return "科学・数学・技术"
    if has_any(text, ["理由", "原因", "結果", "影響", "効果", "きっかけ", "切っ掛け", "所為", "反映", "矛盾", "恩恵", "cause", "result", "effect", "influence", "prompt", "trigger", "cue", "chance", "motive", "impetus", "contradiction", "benefit", "原因", "结果", "影响", "触发"]):
        return "原因・结果・影响"
    if has_any(text, ["工夫", "応用", "指定", "推定", "換気", "用途", "狙い", "要領", "調整", "調節", "防止", "予備", "参考", "手段", "方法", "条件", "case", "method", "means", "use", "usefulness", "aim", "estimation", "presumption", "application", "ventilation", "prevention", "adjustment", "regulation", "control", "preparation", "spare", "condition"]):
        return "方法・条件・手段"
    if has_any(text, ["目的", "目標", "用途", "狙い", "目印", "焦点", "aim", "purpose", "goal", "target", "focus", "landmark", "mark", "sign"]):
        return "目标・目的・用途"
    if has_any(text, ["スタート", "ストップ", "移転", "改正", "改造", "解散", "解放", "開放", "拡充", "拡張", "強化", "継続", "延長", "下降", "低下", "作成", "侵入", "修繕", "停止", "冷凍", "出来上がり", "削除", "加熱", "加速", "合流", "回転", "成立", "接続", "接近", "改札", "普及", "来日", "終了", "統一", "縮小", "移転", "解放", "解散", "調整", "調節", "追加", "閉会", "開放", "開通", "防止", "発揮", "発電", "貯蔵", "転々", "造船", "断水", "変化", "变化", "修订", "扩张", "强化", "持续", "延长", "start", "stop", "decline", "fall", "creation", "preparation", "invasion", "repair", "suspension", "interruption", "stoppage", "freezing", "finished", "ready", "elimination", "deletion", "acceleration", "merge", "rotation", "formation", "establishment", "completion", "connection", "approaching", "diffusion", "spread", "end", "close", "termination", "unity", "consolidation", "reduction", "transfer", "release", "liberation", "breakup", "dissolution", "addition", "supplement", "closure", "opening", "prevention", "generation", "storage", "shipbuilding", "moving", "develop", "expansion", "outage"]):
        return "变化・增减・发展"
    if has_any(text, ["比較", "差", "違", "同", "対応", "逆", "逆さ", "逆様", "別々", "性別", "相互", "間接", "反対", "适合", "差异", "比较", "relative", "comparatively", "difference", "same", "separately", "sex", "gender", "mutual", "indirect", "reverse", "opposite", "comparison"]):
        return "比较・差异・对应"
    if has_any(text, ["アイデア", "意義", "一定", "可決", "観念", "懸命", "確か", "合理", "妥当", "実感", "実績", "承認", "標準", "規準", "肯定", "能率", "的確", "適確", "純粋", "特色", "性能", "功績", "弱点", "欠点", "欠陥", "平凡", "評価", "判断", "观点", "结论", "意义", "批准", "想法", "idea", "notion", "significance", "fixed", "regular", "approval", "adoption", "rational", "proper", "appropriate", "feelings", "realization", "achievement", "actual result", "standard", "basis", "criteria", "positive", "affirmation", "efficiency", "precise", "accurate", "pure", "genuine", "characteristic", "feature", "ability", "capability", "merit", "weakness", "weak point", "common", "ordinary", "conclusion", "opinion", "evaluation"]):
        return "判断・观点・结论"
    if has_any(text, ["しいんと", "すっきり", "ぴかぴか", "ふわふわ", "まあまあ", "めっきり", "ぴたり", "大凡", "少なくとも", "点々", "流石", "生き生き", "稀", "空っぽ", "無地", "無限", "真っ暗", "真っ白", "真っ黒", "透明", "生存", "活力", "水平", "清い", "朗らか", "格別", "強引", "卒直", "傾らか", "広々", "平日", "水平", "抽象", "気配", "奥", "状态", "性质", "silent", "quiet", "clear", "neat", "glitter", "sparkle", "light", "soft", "okay", "so-so", "decent", "remarkably", "exactly", "close-fitting", "about", "approximately", "at least", "little by little", "indeed", "truly", "vividly", "lively", "rare", "seldom", "empty", "plain", "infinite", "darkness", "white", "black", "transparent", "survival", "vitality", "energy", "level", "horizontal", "pure", "cheerful", "exceptional", "forcible", "assertive", "honest", "gradual", "gentle", "extensive", "spacious", "abstract", "state", "condition"]):
        return "抽象状态・性质"

    if domain == "动作动词":
        if has_any(text, ["行", "来", "戻", "出", "入", "移动", "到达"]):
            return "动作・移动到达"
        if has_any(text, ["持", "押", "引", "切", "貼", "取", "手", "操作"]):
            return "动作・手部操作"
        if has_any(text, ["言", "話", "聞", "知", "思", "覚", "交流", "认知"]):
            return "动作・交流认知"
        if has_any(text, ["変", "増", "減", "処理", "解決", "修", "变化", "处理"]):
            return "动作・变化处理"
        return "动作・社会行为"

    if pos == "副词" or "副词" in inflection or has_any(text, ["地", "程度", "频率", "quickly", "slowly", "secretly", "stealthily", "softly", "gently", "cautiously", "busily", "earnestly", "deeply", "heartily", "tightly", "fully", "at least", "perhaps", "maybe"]):
        return "副词・程度频率方式"
    if "い形容词" in inflection or semantic == "い形容词":
        return "性质・い形容词"
    if "な形容词" in inflection or semantic == "な形容词":
        return "性质・な形容词"
    if "数量" in semantic or "助数" in semantic:
        return "助数词・数量表达"
    return semantic if semantic and not semantic.startswith("其他") else "其他・错题待细分"


def vocab_row(entry: dict) -> str:
    meaning = entry["meaning_zh"].replace("|", "／")
    signal = vocab_signal(entry).replace("|", "／")
    return (
        f"| `{entry['expression']}` | `{entry['reading']}` | {meaning} | "
        f"{entry['pos']} | {entry['study_domain']} | {entry['semantic_group']} | {entry['review_status']} | {signal} |"
    )


def markdown_cell(value: object) -> str:
    return str(value or "").replace("|", "／").replace("\n", " ").strip()


def entry_priority(entry: dict) -> int:
    try:
        return int(entry.get("priority", "99") or "99")
    except ValueError:
        return 99


def csv_header(path: Path) -> list[str]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle).fieldnames or [])


def load_formation_families() -> dict[str, dict]:
    return {row["family_id"]: row for row in read_csv(FORMATION_FAMILIES_DATA)}


def load_word_formation_overrides() -> dict[str, dict]:
    rows = read_csv(WORD_FORMATION_OVERRIDES_DATA)
    return {vocab_core.zh_key(row["expression"], row["reading"]): row for row in rows}


def vocab_recall_header() -> list[str]:
    return csv_header(VOCAB_RECALL_DATA)


def load_vocab_recall_rows() -> list[dict]:
    return read_csv(VOCAB_RECALL_DATA)


def audit_vocab_recall_rows(rows: list[dict]) -> list[str]:
    issues = []
    n2_keys = {
        vocab_core.zh_key(row["expression"], row["reading"])
        for row in read_csv(VOCAB_DATA)
        if row["level"] == "N2"
    }
    for index, row in enumerate(rows, start=2):
        key = vocab_core.zh_key(row.get("expression", ""), row.get("reading", ""))
        if key not in n2_keys:
            issues.append(f"vocab-recall.csv row {index}: word not in N2 vocabulary")
        if row.get("primary_route") not in FORMATION_ROUTES:
            issues.append(f"vocab-recall.csv row {index}: invalid primary_route")
        if row.get("test_type") not in RECALL_TEST_TYPES:
            issues.append(f"vocab-recall.csv row {index}: invalid test_type")
        if row.get("interval_days") not in RECALL_INTERVALS:
            issues.append(f"vocab-recall.csv row {index}: interval_days must be 3, 7, or 30")
        if row.get("result") not in RECALL_RESULTS:
            issues.append(f"vocab-recall.csv row {index}: invalid result")
        if row.get("error_type") not in RECALL_ERROR_TYPES:
            issues.append(f"vocab-recall.csv row {index}: invalid error_type")
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", row.get("date", "")):
            issues.append(f"vocab-recall.csv row {index}: date must use YYYY-MM-DD")
    return issues


def requires_hiragana_route_review(entry: dict) -> bool:
    surface = vocab_core.first_expression(entry.get("expression", ""))
    return (
        not bool(re.search(r"[一-龯々〆ヶ]", surface))
        and not bool(re.search(r"[ァ-ヶー]", surface))
        and bool(re.search(r"[ぁ-ゖ]", surface))
    )


def is_pure_kanji_surface(surface: str) -> bool:
    compact = re.sub(r"[・/;；\s()（）=＝~〜～]", "", surface)
    return bool(compact) and bool(re.fullmatch(r"[一-龯々〆ヶ]+", compact))


def n2_morpheme_adjudication(entries: list[dict] | None = None) -> dict:
    all_entries = list(entries) if entries is not None else read_csv(VOCAB_DATA)
    morphemes = vocab_core.load_morphemes()
    candidates = set()
    for entry in all_entries:
        if entry["level"] != "N2":
            continue
        surface = vocab_core.first_expression(entry["expression"])
        for morpheme_id, morpheme in morphemes.items():
            if vocab_core.morpheme_applies_to_surface(morpheme, surface):
                candidates.add((entry["expression"], entry["reading"], morpheme_id))
    adjudicated = {
        (row["expression"], row["reading"], row["morpheme_id"])
        for row in vocab_core.load_word_morpheme_overrides()
    }
    baseline = {pair for pair in candidates if pair[2] not in NEW_AFFIX_MORPHEME_IDS}
    return {
        "candidate_count": len(candidates),
        "baseline_count": len(baseline),
        "missing": sorted(candidates - adjudicated),
    }


def relation_sort_key(record: dict) -> tuple:
    return (
        vocab_core.morpheme_priority(record["morpheme"]),
        record["morpheme"].get("morpheme", ""),
        record["morpheme_id"],
    )


def anchor_sort_key(record: dict) -> tuple:
    entry = record["entry"]
    return (
        vocab_core.LEVEL_RANK[entry["level"]],
        entry_priority(entry),
        entry["reading"],
        entry["expression"],
    )


def word_formation_projection(entries: list[dict] | None = None) -> dict:
    all_entries = list(entries) if entries is not None else read_csv(VOCAB_DATA)
    families = load_formation_families()
    overrides = load_word_formation_overrides()
    records = vocab_core.build_word_morpheme_records(all_entries)
    main_records = [record for record in records if vocab_core.is_main_word_family_record(record)]

    main_by_entry: dict[str, list[dict]] = defaultdict(list)
    candidate_by_entry: dict[str, list[dict]] = defaultdict(list)
    main_by_morpheme: dict[str, list[dict]] = defaultdict(list)
    for record in records:
        entry_key = vocab_core.entry_vocab_key(record["entry"])
        if vocab_core.is_main_word_family_record(record):
            main_by_entry[entry_key].append(record)
            main_by_morpheme[record["morpheme_id"]].append(record)
        elif record.get("review_status") not in {"exclude", "excluded"} and record.get("confidence") != "exclude":
            candidate_by_entry[entry_key].append(record)

    morpheme_groups = []
    for morpheme_id, group_records in main_by_morpheme.items():
        n2_records = sorted(
            (record for record in group_records if record["entry"]["level"] == "N2"),
            key=lambda record: (
                entry_priority(record["entry"]),
                record["entry"]["reading"],
                record["entry"]["expression"],
            ),
        )
        if not n2_records:
            continue
        anchors = sorted(
            (record for record in group_records if record["entry"]["level"] != "N2"),
            key=anchor_sort_key,
        )[:5]
        morpheme_groups.append(
            (
                morpheme_id,
                {
                    "morpheme": group_records[0]["morpheme"],
                    "n2_records": n2_records,
                    "anchors": anchors,
                },
            )
        )
    morpheme_groups.sort(
        key=lambda item: vocab_core.word_family_group_sort_key(
            (item[0], item[1]["n2_records"] + item[1]["anchors"])
        )
    )

    n2_entries = sorted(
        (entry for entry in all_entries if entry["level"] == "N2"),
        key=lambda entry: (entry["reading"], entry["expression"]),
    )
    route_rows = []
    for entry in n2_entries:
        entry_key = vocab_core.entry_vocab_key(entry)
        override = overrides.get(entry_key)
        formal_records = sorted(main_by_entry.get(entry_key, []), key=relation_sort_key)
        candidate_records = candidate_by_entry.get(entry_key, [])
        surface = vocab_core.first_expression(entry["expression"])

        if override:
            primary_route = override["primary_route"]
            route_source = "manual"
            route_confidence = override["confidence"]
        elif surface == "×":
            primary_route = "symbol"
            route_source = "rule"
            route_confidence = "high"
        elif "～" in surface or "〜" in surface:
            primary_route = "affix_pattern"
            route_source = "rule"
            route_confidence = "medium"
        elif is_katakana_surface(surface):
            primary_route = "loanword"
            route_source = "rule"
            route_confidence = "high"
        elif formal_records:
            primary_route = "verified_morpheme"
            route_source = "reviewed_relation"
            route_confidence = formal_records[0]["confidence"]
        elif is_pure_kanji_surface(surface):
            primary_route = "kanji_compound"
            route_source = "fallback"
            route_confidence = "medium"
        else:
            primary_route = "wago_whole"
            route_source = "fallback"
            route_confidence = "medium"

        family_id = override.get("family_id", "") if override else ""
        if not family_id and primary_route == "verified_morpheme" and formal_records:
            family_id = formal_records[0]["morpheme_id"]
        if not family_id and primary_route == "affix_pattern":
            affix_record = next(
                (
                    record
                    for record in formal_records
                    if record["morpheme"].get("kind") in {"prefix_like", "suffix_like"}
                ),
                None,
            )
            family_id = affix_record["morpheme_id"] if affix_record else "affix:format"

        auxiliary_routes = []
        if formal_records and primary_route != "verified_morpheme":
            auxiliary_routes.append("verified_morpheme")
        if primary_route == "wago_family" or any(
            record["morpheme"].get("kind") == "action_root" for record in formal_records
        ):
            auxiliary_routes.append("wago")
        auxiliary_routes.append(f"主题：{entry.get('semantic_group', '')}")
        auxiliary_routes.append("搭配")

        learning_page = ROUTE_PAGES[primary_route]
        if primary_route == "verified_morpheme" and any(
            record["morpheme"].get("kind") == "action_root" for record in formal_records
        ):
            learning_page = "03-compound-verbs-wago.md"
        relation_status = "reviewed" if formal_records else ("candidate" if candidate_records else "none")
        route_rows.append(
            {
                "entry": entry,
                "primary_route": primary_route,
                "auxiliary_routes": list(dict.fromkeys(auxiliary_routes)),
                "relation_status": relation_status,
                "formal_records": formal_records,
                "candidate_count": len(candidate_records),
                "family_id": family_id,
                "family": families.get(family_id, {}),
                "route_confidence": route_confidence,
                "route_source": route_source,
                "learning_note": override.get("learning_note", "") if override else "",
                "learning_page": learning_page,
            }
        )

    route_counts = Counter(row["primary_route"] for row in route_rows)
    return {
        "entries": all_entries,
        "families": families,
        "overrides": overrides,
        "records": records,
        "main_records": main_records,
        "morpheme_groups": morpheme_groups,
        "route_rows": route_rows,
        "route_counts": route_counts,
    }


def audit_word_formation_data(projection: dict | None = None) -> list[str]:
    issues = []
    if csv_header(FORMATION_FAMILIES_DATA) != FORMATION_FAMILY_FIELDS:
        issues.append("formation-families.csv header mismatch")
    if csv_header(WORD_FORMATION_OVERRIDES_DATA) != WORD_FORMATION_OVERRIDE_FIELDS:
        issues.append("word-formation-overrides.csv header mismatch")
    if vocab_recall_header() != VOCAB_RECALL_FIELDS:
        issues.append("vocab-recall.csv header mismatch")

    family_rows = read_csv(FORMATION_FAMILIES_DATA)
    family_ids = [row["family_id"] for row in family_rows]
    if len(family_ids) != len(set(family_ids)):
        issues.append("formation-families.csv contains duplicate family_id")
    for row in family_rows:
        if row["route"] not in FORMATION_ROUTES:
            issues.append(f"formation family {row['family_id']} has invalid route")
        if row["confidence"] not in {"high", "medium"}:
            issues.append(f"formation family {row['family_id']} has invalid confidence")
        if not row["priority"].isdigit():
            issues.append(f"formation family {row['family_id']} has invalid priority")

    n2_keys = {
        vocab_core.zh_key(row["expression"], row["reading"])
        for row in read_csv(VOCAB_DATA)
        if row["level"] == "N2"
    }
    override_rows = read_csv(WORD_FORMATION_OVERRIDES_DATA)
    override_keys = [vocab_core.zh_key(row["expression"], row["reading"]) for row in override_rows]
    if len(override_keys) != len(set(override_keys)):
        issues.append("word-formation-overrides.csv contains duplicate word keys")
    for row, key in zip(override_rows, override_keys):
        if key not in n2_keys:
            issues.append(f"word formation override not in N2 vocabulary: {row['expression']}")
        if row["primary_route"] not in FORMATION_ROUTES:
            issues.append(f"word formation override has invalid route: {row['expression']}")
        if row["family_id"] and row["family_id"] not in family_ids:
            issues.append(f"word formation override has unknown family: {row['family_id']}")
        if row["family_id"] and row["family_id"] in family_ids:
            family_route = next(
                family["route"] for family in family_rows if family["family_id"] == row["family_id"]
            )
            if family_route != row["primary_route"]:
                issues.append(
                    f"word formation override route differs from family: {row['expression']}"
                )
        if row["confidence"] not in {"high", "medium"}:
            issues.append(f"word formation override has invalid confidence: {row['expression']}")
        if row["review_status"] != "reviewed":
            issues.append(f"word formation override is not reviewed: {row['expression']}")

    current = projection or word_formation_projection()
    for row in current["route_rows"]:
        if requires_hiragana_route_review(row["entry"]) and row["route_source"] != "manual":
            issues.append(f"hiragana word missing manual route: {row['entry']['expression']}")
    recall_rows = load_vocab_recall_rows()
    issues.extend(audit_vocab_recall_rows(recall_rows))
    expected_routes = {
        vocab_core.entry_vocab_key(row["entry"]): row["primary_route"]
        for row in current["route_rows"]
    }
    for index, row in enumerate(recall_rows, start=2):
        key = vocab_core.zh_key(row.get("expression", ""), row.get("reading", ""))
        if key in expected_routes and row.get("primary_route") != expected_routes[key]:
            issues.append(f"vocab-recall.csv row {index}: primary_route is stale")
    return issues


def morpheme_record_table(records: list[dict], include_level: bool = False) -> list[str]:
    headers = ["词", "读音"] + (["等级"] if include_level else []) + ["中文义", "构词记忆"]
    lines = ["| " + " | ".join(headers) + " |", "|" + "|".join(["---"] * len(headers)) + "|"]
    for record in records:
        entry = record["entry"]
        values = [f"`{markdown_cell(entry['expression'])}`", f"`{markdown_cell(entry['reading'])}`"]
        if include_level:
            values.append(entry["level"])
        values.extend(
            [
                markdown_cell(vocab_core.display_zh(entry)),
                markdown_cell(record.get("formation_note", "")),
            ]
        )
        lines.append("| " + " | ".join(values) + " |")
    return lines


def render_morpheme_page(title: str, intro: str, groups: list[tuple[str, dict]]) -> str:
    lines = [
        f"# {title}",
        "",
        intro,
        "",
        "本页只展示逐词 `reviewed` 的关系。自动字符命中只留在共享审计页。",
        "",
        "## 家族目录",
        "",
        "| 词元 | N2 目标词 | 低等级锚点 | 核心方向 |",
        "|---|---:|---:|---|",
    ]
    for _morpheme_id, group in groups:
        morpheme = group["morpheme"]
        lines.append(
            f"| {markdown_cell(morpheme['morpheme'])} | {len(group['n2_records'])} | "
            f"{len(group['anchors'])} | {markdown_cell(morpheme['core_meaning_zh'])} |"
        )
    for _morpheme_id, group in groups:
        morpheme = group["morpheme"]
        lines.extend(
            [
                "",
                f"## {morpheme['morpheme']}：{morpheme['core_meaning_zh']}",
                "",
                f"考试信号：{morpheme['exam_signal']}",
                "",
                "### N2 目标词",
                "",
                *morpheme_record_table(group["n2_records"]),
                "",
                "### 低等级记忆锚点",
                "",
            ]
        )
        if group["anchors"]:
            lines.extend(morpheme_record_table(group["anchors"], include_level=True))
        else:
            lines.append("暂无逐词审核的 N3/N4/N5 锚点；不要用自动命中补齐。")
    return "\n".join(lines) + "\n"


def route_learning_note(row: dict) -> str:
    if row["learning_note"]:
        return row["learning_note"]
    defaults = {
        "affix_pattern": "保留完整格式，判断接续位置和语义功能",
        "verified_morpheme": "词元方向猜义后核对完整词义",
        "wago_family": "对照基本形、活用、自他和派生",
        "fixed_expression": "场景到整句产出",
        "mimetic": "声音或动作图像到语境选择",
        "loanword": "声音到片假名拼写再到中文义",
        "kanji_compound": "读音、完整义和一个高频搭配",
        "wago_whole": "基本形、读音、完整义和一个高频搭配",
        "symbol": "符号形式、读法和题目功能",
    }
    return defaults[row["primary_route"]]


def route_word_table(rows: list[dict], include_route: bool = False) -> list[str]:
    headers = ["词", "读音", "中文义"]
    if include_route:
        headers.append("主路径")
    headers.extend(["家族", "学习动作"])
    lines = ["| " + " | ".join(headers) + " |", "|" + "|".join(["---"] * len(headers)) + "|"]
    for row in rows:
        entry = row["entry"]
        values = [
            f"`{markdown_cell(entry['expression'])}`",
            f"`{markdown_cell(entry['reading'])}`",
            markdown_cell(vocab_core.display_zh(entry)),
        ]
        if include_route:
            values.append(ROUTE_LABELS[row["primary_route"]])
        values.extend([markdown_cell(row["family_id"] or "-"), markdown_cell(route_learning_note(row))])
        lines.append("| " + " | ".join(values) + " |")
    return lines


def render_family_route_page(title: str, intro: str, rows: list[dict], families: dict[str, dict]) -> str:
    grouped: dict[str, list[dict]] = defaultdict(list)
    for row in rows:
        grouped[row["family_id"] or "未分家族"].append(row)
    lines = [f"# {title}", "", intro]
    for family_id, group_rows in sorted(
        grouped.items(),
        key=lambda item: (
            int(families.get(item[0], {}).get("priority", "99") or "99"),
            families.get(item[0], {}).get("title", item[0]),
        ),
    ):
        family = families.get(family_id, {})
        lines.extend(
            [
                "",
                f"## {family.get('title', family_id)}",
                "",
                family.get("core_pattern_zh", "按完整词形学习，不临时编造拆解。"),
                "",
                f"考试信号：{family.get('exam_signal', '-')}",
                "",
                *route_word_table(group_rows),
            ]
        )
    return "\n".join(lines) + "\n"


def render_affix_page(projection: dict) -> str:
    groups = [
        item
        for item in projection["morpheme_groups"]
        if item[1]["morpheme"].get("kind") in {"prefix_like", "suffix_like"}
    ]
    route_rows = [row for row in projection["route_rows"] if row["primary_route"] == "affix_pattern"]
    text = render_morpheme_page(
        "N2 接辞与格式",
        "先确认接续位置和语义功能。尚未审核的波浪线项目按完整格式学习，不当作词元结论。",
        groups,
    ).rstrip()
    return text + "\n\n## 完整格式项目\n\n" + "\n".join(route_word_table(route_rows)) + "\n"


def render_compound_wago_page(projection: dict) -> str:
    groups = [
        item
        for item in projection["morpheme_groups"]
        if item[1]["morpheme"].get("kind") == "action_root"
    ]
    wago_rows = [row for row in projection["route_rows"] if row["primary_route"] == "wago_family"]
    text = render_morpheme_page(
        "N2 复合动词与和语家族",
        "动作词元训练方向和结果；和语家族训练基本形、词性、自他和派生对照。",
        groups,
    ).rstrip()
    return text + "\n\n## 和语家族\n\n" + render_family_route_page(
        "和语家族表",
        "只收录人工确认的可复用对照。",
        wago_rows,
        projection["families"],
    ).split("\n", 2)[2]


def render_loanword_page(projection: dict) -> str:
    rows = [row for row in projection["route_rows"] if row["primary_route"] == "loanword"]
    grouped: dict[str, list[dict]] = defaultdict(list)
    for row in rows:
        grouped[row["entry"].get("semantic_group", "未分类")].append(row)
    lines = [
        "# N2 外来语",
        "",
        "按正式语义小类组织。固定动作是声音到片假名拼写，再到中文义和易混义。",
    ]
    for label, group_rows in sorted(grouped.items()):
        lines.extend(["", f"## {label}", "", *route_word_table(group_rows)])
    return "\n".join(lines) + "\n"


def render_whole_word_page(projection: dict) -> str:
    rows = [
        row
        for row in projection["route_rows"]
        if row["primary_route"] in {"kanji_compound", "wago_whole", "symbol"}
    ]
    grouped: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for row in rows:
        grouped[(row["primary_route"], row["entry"].get("semantic_group", "未分类"))].append(row)
    lines = [
        "# N2 整词路线",
        "",
        "这里不是失败桶。没有可靠家族时，最稳的学习单位就是读音、完整词义和一个高频搭配。",
    ]
    for (route, label), group_rows in sorted(grouped.items(), key=lambda item: (item[0][0], item[0][1])):
        lines.extend(["", f"## {ROUTE_LABELS[route]}：{label}", "", *route_word_table(group_rows)])
    return "\n".join(lines) + "\n"


def render_route_index(projection: dict) -> str:
    lines = [
        "# N2 全量构词路线索引",
        "",
        "1809 个 N2 词各出现一次。主路径决定第一次学习动作；辅助路径只用于复习和迁移。",
        "",
        "| 词 | 读音 | 主路径 | 辅助路径 | 关系状态 | 家族 | 路由置信度 | 学习页面 |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for row in projection["route_rows"]:
        entry = row["entry"]
        lines.append(
            "| "
            + " | ".join(
                [
                    f"`{markdown_cell(entry['expression'])}`",
                    f"`{markdown_cell(entry['reading'])}`",
                    f"`{row['primary_route']}`",
                    "、".join(markdown_cell(value) for value in row["auxiliary_routes"]),
                    f"`{row['relation_status']}`",
                    f"`{markdown_cell(row['family_id'] or '-')}`",
                    f"`{row['route_confidence']}`",
                    f"[{ROUTE_LABELS[row['primary_route']]}]({row['learning_page']})",
                ]
            )
            + " |"
        )
    return "\n".join(lines) + "\n"


def render_word_formation_index(projection: dict) -> str:
    lines = [
        "# N2 全量构词与记忆路径",
        "",
        "本目录给 1809 个 N2 词各分配一条主学习路径。全覆盖不等于全拆词元；不可靠的拆法会退回整词和搭配。",
        "",
        "当前完成级别：`Implementation Done`。在真实 3/7/30 日回忆记录足够之前，不宣称路径效果已经验证。",
        "",
        "## 路径分布",
        "",
        "| 主路径 | 数量 | 核心动作 |",
        "|---|---:|---|",
    ]
    actions = {
        "affix_pattern": "接续位置、语义功能、完整格式",
        "verified_morpheme": "词元方向、目标词回忆、同族猜义",
        "wago_family": "基本形、活用、自他、派生对照",
        "fixed_expression": "场景到整句产出",
        "mimetic": "声音或动作图像到语境选择",
        "loanword": "声音到片假名拼写再到中文义",
        "kanji_compound": "读音、完整义、一个高频搭配",
        "wago_whole": "基本形、完整义、一个高频搭配",
        "symbol": "符号、读法和题目功能",
    }
    for route in FORMATION_ROUTES:
        lines.append(f"| {ROUTE_LABELS[route]} | {projection['route_counts'][route]} | {actions[route]} |")
    lines.extend(
        [
            "",
            "## 学习顺序",
            "",
            "1. [接辞与格式](01-affix-patterns.md)",
            "2. [汉字词元家族](02-kanji-morpheme-families.md)",
            "3. [复合动词与和语家族](03-compound-verbs-wago.md)",
            "4. [固定表达](04-fixed-expressions.md)",
            "5. [拟声拟态与叠词](05-mimetics-reduplication.md)",
            "6. [外来语](06-loanwords.md)",
            "7. [整词路线](07-whole-word-routes.md)",
            "8. [1809 词路线索引](08-route-index.md)",
            "",
            "## 复测协议",
            "",
            "- 初学时短暂集中观察同族词，测试时交错不同家族。",
            "- 每条路径都做主动回忆，并在 3、7、30 日复测，记录到 `n2/progress/vocab-recall.csv`。",
            "- 某路径至少有 20 次 30 日测试后才报告描述性回忆率。低于 70% 时回到整词加搭配路线并检查分类。",
            "- 同一词连续两次在同一路径失败，直接回退整词加搭配，不继续硬套构词解释。",
            "- 词元路线额外做 `family_inference`；方向正确率低于 70% 时重写家族核心义。",
            "",
            "## 关系边界",
            "",
            "- `reviewed` 才能进入正式词元页。`candidate` 只说明存在待审候选，不展示具体拆法作为结论。",
            "- 共享 [全量词元索引](../../../../shared/vocab/generated/word-families/index.md) 继续承担全等级审计，本目录只承担 N2 学习投影。",
        ]
    )
    return "\n".join(lines) + "\n"


def word_formation_learning_outputs(projection: dict | None = None) -> dict[str, str]:
    current = projection or word_formation_projection()
    kanji_groups = [
        item
        for item in current["morpheme_groups"]
        if item[1]["morpheme"].get("kind") == "kanji_morpheme"
    ]
    fixed_rows = [row for row in current["route_rows"] if row["primary_route"] == "fixed_expression"]
    mimetic_rows = [row for row in current["route_rows"] if row["primary_route"] == "mimetic"]
    return {
        "index.md": render_word_formation_index(current),
        "01-affix-patterns.md": render_affix_page(current),
        "02-kanji-morpheme-families.md": render_morpheme_page(
            "N2 汉字词元家族",
            "只保留逐词确认能稳定贡献完整词义的汉字词元关系。",
            kanji_groups,
        ),
        "03-compound-verbs-wago.md": render_compound_wago_page(current),
        "04-fixed-expressions.md": render_family_route_page(
            "N2 固定表达",
            "按场景和角色整体产出，不逐字拆敬语和寒暄。",
            fixed_rows,
            current["families"],
        ),
        "05-mimetics-reduplication.md": render_family_route_page(
            "N2 拟声拟态与叠词",
            "按动作图像、声音、外观和语气组织，训练语境选择。",
            mimetic_rows,
            current["families"],
        ),
        "06-loanwords.md": render_loanword_page(current),
        "07-whole-word-routes.md": render_whole_word_page(current),
        "08-route-index.md": render_route_index(current),
    }


def build_word_formation_learning() -> None:
    outputs = word_formation_learning_outputs()
    if OLD_WORD_FAMILY_DIR.exists():
        for path in OLD_WORD_FAMILY_DIR.glob("*.md"):
            path.unlink()
        if not any(OLD_WORD_FAMILY_DIR.iterdir()):
            OLD_WORD_FAMILY_DIR.rmdir()
    for path in WORD_FORMATION_DIR.glob("*.md"):
        path.unlink()
    for filename, content in outputs.items():
        write_text(WORD_FORMATION_DIR / filename, content)


def check_word_formation_learning() -> None:
    projection = word_formation_projection()
    issues = audit_word_formation_data(projection)
    adjudication = n2_morpheme_adjudication(projection["entries"])
    if adjudication["baseline_count"] != 399 or adjudication["missing"]:
        issues.append(
            f"N2 morpheme adjudication mismatch: baseline={adjudication['baseline_count']} "
            f"missing={adjudication['missing'][:5]}"
        )
    route_keys = [
        vocab_core.entry_vocab_key(row["entry"])
        for row in projection["route_rows"]
    ]
    if len(route_keys) != 1809 or len(route_keys) != len(set(route_keys)):
        issues.append("N2 route index must contain 1809 unique words")
    if issues:
        raise SystemExit("; ".join(issues[:20]))

    outputs = word_formation_learning_outputs(projection)
    actual_files = {path.name for path in WORD_FORMATION_DIR.glob("*.md")}
    if actual_files != set(outputs):
        raise SystemExit(
            f"N2 word-formation pages differ: expected={sorted(outputs)}, actual={sorted(actual_files)}"
        )
    for filename, expected in outputs.items():
        actual = (WORD_FORMATION_DIR / filename).read_text(encoding="utf-8")
        if actual != expected.rstrip() + "\n":
            raise SystemExit(f"stale N2 word-formation page: {filename}")
    if OLD_WORD_FAMILY_DIR.exists():
        raise SystemExit("obsolete word-families directory still exists")


def build_vocab_full() -> None:
    rows = [row for row in read_csv(VOCAB_DATA) if row["level"] == "N2"]
    rows.sort(
        key=lambda row: (
            VOCAB_CLUSTER_RANK.get(vocab_cluster(row), 999),
            row["study_domain"],
            row["semantic_group"],
            row["reading"],
            row["expression"],
        )
    )
    for path in VOCAB_FULL_DIR.glob("*.md"):
        path.unlink()

    by_area: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for row in rows:
        cluster = vocab_cluster(row)
        area = VOCAB_AREA_FOR_CLUSTER.get(cluster, ("10-review-other.md", "错题待细分"))
        by_area[area].append(row)

    index_lines = [
        "# N2 全量词汇学习入口",
        "",
        "本目录只收 N2 词库 1809 词。`shared/vocab/generated/study/**` 仍是 N2/N3/N4/N5 融合背诵路径；这里按学习分类重排，避免把具体词塞进 `阅读抽象词` 这类大杂烩。",
        "",
        "| 学习域 | 数量 | 页面 |",
        "|---|---:|---|",
    ]
    total_counts = Counter(vocab_cluster(row) for row in rows)
    for filename, title, clusters in VOCAB_AREA_SPECS:
        area_rows = by_area.get((filename, title), [])
        if not area_rows:
            continue
        index_lines.append(f"| {title} | {len(area_rows)} | [{filename}]({filename}) |")
    index_lines.extend(
        [
            "",
            "## 全量小类分布",
            "",
            "| 学习分类 | 数量 |",
            "|---|---:|",
        ]
    )
    for cluster in VOCAB_CLUSTER_ORDER:
        if total_counts[cluster]:
            index_lines.append(f"| {cluster} | {total_counts[cluster]} |")

    for filename, title, clusters in VOCAB_AREA_SPECS:
        area_rows = by_area.get((filename, title), [])
        if not area_rows:
            continue
        counts = Counter(vocab_cluster(row) for row in area_rows)
        lines = [
            f"# N2 全量词汇：{title}",
            "",
            f"本页 {len(area_rows)} 词，来源为 `shared/vocab/data/jlpt-n2-n3-n4-n5.csv` 中 `level=N2` 的正式合并词库。",
            "",
            "分类口径：本页按学习分类组织；表格里的“原主题/原小类”只用于追踪上游数据，不作为背诵顺序。",
            "",
            "## 小类分布",
            "",
            "| 学习分类 | 数量 |",
            "|---|---:|",
        ]
        for cluster in VOCAB_CLUSTER_ORDER:
            if counts[cluster]:
                lines.append(f"| {cluster} | {counts[cluster]} |")
        for cluster in clusters:
            cluster_rows = [row for row in area_rows if vocab_cluster(row) == cluster]
            if not cluster_rows:
                continue
            lines.extend(
                [
                    "",
                    f"## {cluster}",
                    "",
                    f"本组 {len(cluster_rows)} 词。",
                    "",
                    f"考场抓法：{cluster_signal(cluster)}",
                    "",
                    "| 表记 | 读音 | 中文义 | 词性 | 原主题 | 原小类 | 状态 | 考试信号 |",
                    "|---|---|---|---|---|---|---|---|",
                ]
            )
            lines.extend(vocab_row(row) for row in cluster_rows)
        lines.extend(
            [
                "",
                "## 回流",
                "",
                "- 词义或读音问题回 `shared/vocab/data/manual-meanings.csv` 或 `shared/vocab/data/review-status.csv`。",
                "- 生成页问题回 `python3 shared/vocab/scripts/build_vocab.py --check`。",
                "- 做题慢回 `n2/exam/error-log.md`，按知识错误、执行错误、时间错误分开记。",
            ]
        )
        write_text(VOCAB_FULL_DIR / filename, "\n".join(lines))

    index_lines.extend(
        [
            "",
            "## 验收口径",
            "",
            "- 本目录必须覆盖 `shared/vocab/data/jlpt-n2-n3-n4-n5.csv` 的 1809 个 N2 词。",
            "- 页面必须按学习分类分节，不能退回单个巨型 `阅读抽象词` 表。",
            "- N2 词义不得出现旧待审标记、英文残留或已知坏翻译片段。",
            "- 数据问题只能回 `shared/vocab/data/**`，不能手改 `shared/vocab/generated/**` 或本目录生成页。",
        ]
    )
    write_text(VOCAB_FULL_DIR / "index.md", "\n".join(index_lines))


def check_completion() -> None:
    grammar_text = "\n".join(path.read_text(encoding="utf-8") for path in GRAMMAR_FULL_DIR.glob("*.md"))
    grammar_ids = set(re.findall(r"hanabira-n2-\d{4}", grammar_text))
    normalized_ids = {row["grammar_id"] for row in read_csv(GRAMMAR_NORMALIZED)}
    missing_grammar = sorted(normalized_ids - grammar_ids)
    if missing_grammar:
        raise SystemExit(f"missing grammar ids: {missing_grammar[:10]}")
    for grammar_id in normalized_ids:
        block_start = grammar_text.find(grammar_id)
        block = grammar_text[block_start : block_start + 1200]
        for field in ["来源：", "接续：", "核心判断：", "语义边界：", "考试信号：", "易混：", "例句：", "小测：", "错题回流："]:
            if field not in block:
                raise SystemExit(f"{grammar_id} missing {field}")

    vocab_page_texts = [
        path.read_text(encoding="utf-8")
        for path in VOCAB_FULL_DIR.glob("*.md")
        if path.name != "index.md"
    ]
    vocab_text = "\n".join(vocab_page_texts)
    n2_rows = [row for row in read_csv(VOCAB_DATA) if row["level"] == "N2"]
    missing_vocab = []
    for row in n2_rows:
        marker = f"`{row['expression']}` | `{row['reading']}`"
        if marker not in vocab_text:
            missing_vocab.append((row["expression"], row["reading"]))
    if missing_vocab:
        raise SystemExit(f"missing vocab entries: {missing_vocab[:10]}")
    bad_markers = ["需校对", "待补中文", "待修复"]
    for marker in bad_markers:
        if marker in vocab_text:
            raise SystemExit(f"vocab full pages contain marker: {marker}")
    check_word_formation_learning()
    print("n2 learning completion check passed")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--translate-online", action="store_true", help="fill grammar Chinese cache via Google Translate API")
    parser.add_argument("--check", action="store_true", help="check generated full N2 learning pages")
    args = parser.parse_args()
    if args.check:
        check_completion()
        return 0
    build_grammar(translate_online=args.translate_online)
    build_vocab_full()
    build_word_formation_learning()
    check_completion()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
