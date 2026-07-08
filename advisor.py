# -*- coding: utf-8 -*-
"""投资建议生成:行业得分 → 建议档位;支持单平台报告 + 全平台综合报告。"""
import logging

from config import ADVICE_TIERS, AI_CORE_INDUSTRIES

log = logging.getLogger("advisor")

DISCLAIMER = "本报告由程序自动生成,仅为信息聚合与研究参考,不构成任何投资建议。"
SENTI_LABEL = {1: "利好", -1: "利空", 0: "中性"}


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
    return advice


def _advice_block(advice, heading_level="###"):
    """渲染一段「基本面推荐 + 投资建议」,单平台和综合报告共用。"""
    lines = []
    ai_rows = [a for a in advice if a["is_ai_core"]]
    if not ai_rows:
        lines.append("未捕捉到 AI 产业链相关的有效信号。")
        lines.append("")
    for a in ai_rows:
        lines.append("%s %s —— %s(得分 %.2f)" % (heading_level, a["industry"], a["advice"], a["score"]))
        lines.append("- 基本面信号: 利好 %d 条 / 利空 %d 条" % (a["pos_news"], a["neg_news"]))
        lines.append("- 投资建议: %s" % a["note"])
        for t in a["top_news"]:
            lines.append("- 相关热点: %s" % t)
        lines.append("")
    other = [a for a in advice if not a["is_ai_core"]]
    if other:
        lines.append("其他行业: " + "; ".join(
            "%s %s(%.2f)" % (a["industry"], a["advice"], a["score"]) for a in other))
        lines.append("")
    return lines


def render_platform_report(date_str, section):
    """单平台报告:该平台自己的基本面推荐 + 投资建议 + 明细。"""
    lines = ["# %s %s · 热点分析与投资参考" % (date_str, section["display"]), ""]
    lines.append("- 平台类型: %s | 权重: %.1f | 数据状态: %s | 热点 %d 条,命中行业 %d 条"
                 % (section["kind"], section["weight"], section["status"],
                    len(section["news"]), len(section["analyzed"])))
    lines.append("")
    lines.append("## 基本面推荐与投资建议")
    lines += _advice_block(section["advice"])
    lines.append("## 逐条明细")
    for n in section["analyzed"]:
        lines.append("- [%s] (榜%d) %s | %s | score=%.2f | %s" % (
            SENTI_LABEL[n["sentiment"]], n["rank"], n["title"],
            "/".join(n["industries"]), n["score"], n["reason"]))
    if not section["analyzed"]:
        lines.append("- (无命中行业的热点)")
    lines.append("")
    lines.append("---")
    lines.append("> " + DISCLAIMER)
    return "\n".join(lines)


def render_overall_report(date_str, sections, overall_advice):
    """综合报告:平台状态总览 + 各平台结论摘要 + 全平台加权综合建议。"""
    lines = ["# %s 全平台综合 · AI 产业投资参考" % date_str, ""]

    lines.append("## 平台状态总览")
    lines.append("| 平台 | 类型 | 权重 | 数据状态 | 命中条数 | 平台内最强信号 |")
    lines.append("|------|------|------|----------|----------|----------------|")
    for s in sections:
        top = s["advice"][0] if s["advice"] else None
        top_str = "%s %s(%.2f)" % (top["industry"], top["advice"], top["score"]) if top else "-"
        lines.append("| %s | %s | %.1f | %s | %d | %s |" % (
            s["display"], s["kind"], s["weight"], s["status"], len(s["analyzed"]), top_str))
    lines.append("")

    lines.append("## 各平台结论摘要")
    for s in sections:
        lines.append("### %s(%s)" % (s["display"], s["status"]))
        ai_rows = [a for a in s["advice"] if a["is_ai_core"]]
        if not ai_rows:
            lines.append("- 无 AI 产业链有效信号")
        for a in ai_rows:
            lines.append("- %s: %s(得分 %.2f,利好%d/利空%d)" % (
                a["industry"], a["advice"], a["score"], a["pos_news"], a["neg_news"]))
        lines.append("")

    lines.append("## 全平台加权综合建议(聚焦 AI 产业链)")
    lines += _advice_block(overall_advice)

    lines.append("---")
    lines.append("> " + DISCLAIMER)
    return "\n".join(lines)
