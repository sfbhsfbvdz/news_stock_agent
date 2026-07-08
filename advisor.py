# -*- coding: utf-8 -*-
"""投资建议生成:行业汇总得分 → 建议档位 → 当日 Markdown 报告(聚焦 AI 产业)。"""
import logging

from config import ADVICE_TIERS, AI_CORE_INDUSTRIES, MEDIA_PROFILES

log = logging.getLogger("advisor")

DISCLAIMER = "本报告由程序自动生成,仅为信息聚合与研究参考,不构成任何投资建议。"


def _tier(score):
    for threshold, label, note in ADVICE_TIERS:
        if score >= threshold:
            return label, note
    return "中性观望", ""


def build_advice(industry_agg):
    """行业汇总 → 建议列表(AI 产业链行业排前,其余行业跟随)。"""
    advice = []
    for ind, bucket in industry_agg.items():
        label, note = _tier(bucket["score"])
        advice.append({
            "industry": ind,
            "is_ai_core": ind in AI_CORE_INDUSTRIES,
            "score": bucket["score"],
            "pos_news": bucket["pos"],
            "neg_news": bucket["neg"],
            "advice": label,
            "note": note,
            "top_news": [n["title"] for n in bucket["news"][:3]],
        })
    advice.sort(key=lambda a: (not a["is_ai_core"], -a["score"]))
    log.info("[advisor] 生成 %d 个行业建议(其中 AI 产业链 %d 个)",
             len(advice), sum(1 for a in advice if a["is_ai_core"]))
    return advice


def render_report(date_str, advice, industry_agg, source_status):
    """渲染当日 Markdown 报告。"""
    lines = ["# %s 新闻热搜 · AI 产业投资参考" % date_str, ""]

    lines.append("## 数据源状态")
    for key, st in source_status.items():
        lines.append("- %s: %s" % (MEDIA_PROFILES[key]["display"], st))
    lines.append("")

    lines.append("## AI 产业链重点结论")
    ai_rows = [a for a in advice if a["is_ai_core"]]
    if not ai_rows:
        lines.append("今日热搜中未捕捉到 AI 产业链相关的有效信号。")
    for a in ai_rows:
        lines.append("### %s —— %s(得分 %.2f)" % (a["industry"], a["advice"], a["score"]))
        lines.append("- 利好 %d 条 / 利空 %d 条;%s" % (a["pos_news"], a["neg_news"], a["note"]))
        for t in a["top_news"]:
            lines.append("- 相关热搜: %s" % t)
        lines.append("")

    other = [a for a in advice if not a["is_ai_core"]]
    if other:
        lines.append("## 其他行业信号")
        lines.append("| 行业 | 得分 | 建议 | 利好/利空 |")
        lines.append("|------|------|------|-----------|")
        for a in other:
            lines.append("| %s | %.2f | %s | %d/%d |" % (
                a["industry"], a["score"], a["advice"], a["pos_news"], a["neg_news"]))
        lines.append("")

    lines.append("## 逐条新闻分析明细")
    for ind, bucket in industry_agg.items():
        lines.append("### %s" % ind)
        for n in bucket["news"]:
            senti = {1: "利好", -1: "利空", 0: "中性"}[n["sentiment"]]
            lines.append("- [%s] (%s, 榜%d) %s | %s | score=%.2f | %s" % (
                senti, n["source_display"], n["rank"], n["title"],
                "/".join(n["industries"]), n["score"], n["reason"]))
        lines.append("")

    lines.append("---")
    lines.append("> " + DISCLAIMER)
    return "\n".join(lines)
