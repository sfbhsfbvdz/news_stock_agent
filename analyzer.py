# -*- coding: utf-8 -*-
"""行业影响分析:新闻 → 行业归类 → 情绪打分(按平台权重加权)。

打分有两条路径:
1. AIModelClient —— AI 分析模型接口(预留,尚未接入,调用会抛 NotImplementedError)
2. rule_analyze  —— 关键词规则打分,当前默认路径,保证链路先跑通
"""
import logging

from config import (
    PLATFORM_PROFILES, INDUSTRY_KEYWORDS,
    POSITIVE_WORDS, NEGATIVE_WORDS,
)

log = logging.getLogger("analyzer")


class AIModelClient:
    """AI 分析模型接口(占位)。

    接入真实模型后实现 analyze():输入新闻列表,输出与 rule_analyze 相同
    结构的逐条分析结果,即每条:
        {"title", "source", "industries": [...], "sentiment": -1|0|1,
         "score": float, "reason": str}
    """

    def __init__(self, endpoint=None, api_key=None):
        self.endpoint = endpoint
        self.api_key = api_key

    def available(self):
        return bool(self.endpoint)

    def analyze(self, news_items):
        raise NotImplementedError("AI 分析模型接口尚未接入,请先使用规则打分路径")


def _match_industries(title):
    hits = []
    for industry, keywords in INDUSTRY_KEYWORDS.items():
        if any(kw.lower() in title.lower() for kw in keywords):
            hits.append(industry)
    return hits


def _sentiment(title):
    """返回 (方向, 命中词): 1 利好 / -1 利空 / 0 中性。"""
    pos = [w for w in POSITIVE_WORDS if w in title]
    neg = [w for w in NEGATIVE_WORDS if w in title]
    if pos and not neg:
        return 1, pos
    if neg and not pos:
        return -1, neg
    if pos and neg:
        return 0, pos + neg
    return 0, []


def _rank_factor(rank):
    """榜单排名越靠前影响越大:第1名≈1.0,第30名≈0.3。"""
    if rank <= 0:
        return 0.5
    return max(0.3, 1.0 - (rank - 1) * 0.025)


def rule_analyze(news_items):
    """规则路径:逐条新闻 → 行业 + 情绪 + 加权得分。"""
    results = []
    for item in news_items:
        industries = _match_industries(item.title)
        if not industries:
            continue
        senti, words = _sentiment(item.title)
        media_w = PLATFORM_PROFILES.get(item.source, {}).get("weight", 1.0)
        score = senti * media_w * _rank_factor(item.rank)
        results.append({
            "title": item.title,
            "source": item.source,
            "source_display": PLATFORM_PROFILES.get(item.source, {}).get("display", item.source),
            "rank": item.rank,
            "industries": industries,
            "sentiment": senti,
            "score": round(score, 3),
            "reason": "命中词: " + "/".join(words) if words else "无明显情绪词,计中性",
        })
    return results


def analyze(news_items, ai_client=None):
    """分析入口:AI 模型可用则走模型,否则走规则打分。"""
    if ai_client and ai_client.available():
        log.info("[analyzer] 使用 AI 分析模型: %s", ai_client.endpoint)
        return ai_client.analyze(news_items)
    log.info("[analyzer] AI 模型未接入,使用规则打分(共 %d 条新闻)", len(news_items))
    results = rule_analyze(news_items)
    log.info("[analyzer] 命中行业的新闻 %d 条", len(results))
    return results


def aggregate_by_industry(analysis_results):
    """按行业汇总:score 求和,并保留支撑新闻明细。"""
    agg = {}
    for r in analysis_results:
        for ind in r["industries"]:
            bucket = agg.setdefault(ind, {"score": 0.0, "pos": 0, "neg": 0, "news": []})
            bucket["score"] += r["score"]
            if r["sentiment"] > 0:
                bucket["pos"] += 1
            elif r["sentiment"] < 0:
                bucket["neg"] += 1
            bucket["news"].append(r)
    for ind, bucket in agg.items():
        bucket["score"] = round(bucket["score"], 3)
        bucket["news"].sort(key=lambda x: abs(x["score"]), reverse=True)
    return dict(sorted(agg.items(), key=lambda kv: kv[1]["score"], reverse=True))
