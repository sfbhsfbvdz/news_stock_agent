# -*- coding: utf-8 -*-
"""新闻热搜 → 行业影响 → AI 产业投资建议 助手(入口)。

用法:
    python3 main.py                 # 实时爬取各媒体热搜并生成当日报告
    python3 main.py --mock          # 无网环境用内置样例数据跑通全链路
    python3 main.py --date 2026-07-08 --output output

流程:
    [1/4] 爬取各大媒体热搜  (crawler.crawl_all)
    [2/4] 行业影响分析      (analyzer.analyze,AI 模型接口预留)
    [3/4] 生成投资建议      (advisor.build_advice,聚焦 AI 产业链)
    [4/4] 输出当日报告      (output/{date}/report.md + json)
"""
import argparse
import datetime
import json
import logging
import os
import sys

from crawler import crawl_all
from analyzer import analyze, aggregate_by_industry, AIModelClient
from advisor import build_advice, render_report

log = logging.getLogger("main")


def parse_args():
    p = argparse.ArgumentParser(description="新闻热搜对股价预测助手(聚焦 AI 产业)")
    p.add_argument("--date", default=datetime.date.today().isoformat(),
                   help="报告日期,默认今天")
    p.add_argument("--output", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "output"),
                   help="输出根目录")
    p.add_argument("--mock", action="store_true", help="使用内置样例数据(离线调试)")
    p.add_argument("--ai-endpoint", default=None,
                   help="AI 分析模型接口地址(预留,暂未实现)")
    return p.parse_args()


def main():
    logging.basicConfig(level=logging.INFO,
                        format="%(asctime)s %(levelname)s %(message)s",
                        datefmt="%H:%M:%S")
    args = parse_args()
    out_dir = os.path.join(args.output, args.date)
    os.makedirs(out_dir, exist_ok=True)

    log.info("[main] ===== 新闻→股价预测助手 启动 date=%s mock=%s =====", args.date, args.mock)

    log.info("[main] [1/4] 爬取各大媒体热搜...")
    news, source_status = crawl_all(mock=args.mock)
    log.info("[main] [1/4] 共获取新闻 %d 条,源状态: %s", len(news), source_status)
    if not news:
        log.error("[main] 所有媒体源均抓取失败,退出")
        sys.exit(1)

    log.info("[main] [2/4] 行业影响分析...")
    ai_client = AIModelClient(endpoint=args.ai_endpoint) if args.ai_endpoint else None
    results = analyze(news, ai_client=ai_client)
    industry_agg = aggregate_by_industry(results)
    log.info("[main] [2/4] 涉及行业 %d 个: %s", len(industry_agg), list(industry_agg))

    log.info("[main] [3/4] 生成投资建议(聚焦 AI 产业链)...")
    advice = build_advice(industry_agg)

    log.info("[main] [4/4] 输出当日报告...")
    report_md = render_report(args.date, advice, industry_agg, source_status)
    paths = {
        "report": os.path.join(out_dir, "report.md"),
        "raw_news": os.path.join(out_dir, "raw_news.json"),
        "analysis": os.path.join(out_dir, "analysis.json"),
    }
    with open(paths["report"], "w", encoding="utf-8") as f:
        f.write(report_md)
    with open(paths["raw_news"], "w", encoding="utf-8") as f:
        json.dump([n.to_dict() for n in news], f, ensure_ascii=False, indent=2)
    with open(paths["analysis"], "w", encoding="utf-8") as f:
        json.dump({"advice": advice, "industry_agg": industry_agg},
                  f, ensure_ascii=False, indent=2)
    for name, path in paths.items():
        log.info("[main] 已写出 %s: %s", name, path)

    log.info("[main] ===== 完成 =====")
    print()
    print(report_md)


if __name__ == "__main__":
    main()
