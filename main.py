# -*- coding: utf-8 -*-
"""新闻热搜 → 行业影响 → AI 产业投资建议 助手(入口)。

每个主流平台是独立可调用的能力,单独出报告;最后给全平台加权综合建议。

用法:
    python3 main.py                          # 跑全部平台 + 综合报告
    python3 main.py --mock                   # 无网/无凭据环境用样例数据跑通
    python3 main.py --platform weibo         # 只调用微博一个平台的能力
    python3 main.py --platform twitter,weibo # 指定多个平台
    python3 main.py --accounts twitter:elonmusk,weibo:xxx   # 账号分析(接口预留)

流程:
    [1/3] 逐平台独立执行  platform.run(): 抓取→分析→该平台基本面推荐+投资建议
    [2/3] 全平台加权汇总  → 综合投资建议(聚焦 AI 产业链)
    [3/3] 输出 output/{date}/platform_{key}.md ×N + report.md + analysis.json
"""
import argparse
import datetime
import json
import logging
import os
import sys

from platforms import get_platform, all_platform_keys
from platforms.base import NewsItem
from analyzer import AIModelClient, aggregate_by_industry
from advisor import build_advice, render_platform_report, render_overall_report
from account_watcher import AccountWatcher, parse_accounts_arg

log = logging.getLogger("main")


def parse_args():
    p = argparse.ArgumentParser(description="新闻热搜对股价预测助手(聚焦 AI 产业)")
    p.add_argument("--date", default=datetime.date.today().isoformat(), help="报告日期,默认今天")
    p.add_argument("--output", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "output"),
                   help="输出根目录")
    p.add_argument("--platform", default="all",
                   help="要调用的平台,逗号分隔,如 weibo,twitter;默认 all。可选: " + "/".join(all_platform_keys()))
    p.add_argument("--mock", action="store_true", help="使用内置样例数据(离线调试)")
    p.add_argument("--ai-endpoint", default=None, help="AI 分析模型接口地址(预留,暂未实现)")
    p.add_argument("--accounts", default=None,
                   help="个人账号内容分析,格式 platform:account_id,逗号分隔(接口预留)")
    return p.parse_args()


def main():
    logging.basicConfig(level=logging.INFO,
                        format="%(asctime)s %(levelname)s %(message)s", datefmt="%H:%M:%S")
    args = parse_args()
    out_dir = os.path.join(args.output, args.date)
    os.makedirs(out_dir, exist_ok=True)

    keys = all_platform_keys() if args.platform == "all" else [k.strip() for k in args.platform.split(",")]
    log.info("[main] ===== 启动 date=%s platforms=%s mock=%s =====", args.date, keys, args.mock)

    ai_client = AIModelClient(endpoint=args.ai_endpoint) if args.ai_endpoint else None

    # -- [1/3] 逐平台独立执行 --------------------------------------------------
    sections = []
    for i, key in enumerate(keys, 1):
        log.info("[main] [1/3] (%d/%d) 调用平台能力: %s", i, len(keys), key)
        agent = get_platform(key)
        section = agent.run(mock=args.mock, ai_client=ai_client)
        sections.append(section)
        path = os.path.join(out_dir, "platform_%s.md" % key)
        with open(path, "w", encoding="utf-8") as f:
            f.write(render_platform_report(args.date, section))
        log.info("[main] 已写出单平台报告: %s", path)

    if not any(s["analyzed"] for s in sections):
        log.error("[main] 所有平台均无有效数据,退出")
        sys.exit(1)

    # -- [2/3] 全平台加权汇总 → 综合建议 ---------------------------------------
    log.info("[main] [2/3] 全平台加权汇总(共 %d 个平台)...", len(sections))
    all_analyzed = [n for s in sections for n in s["analyzed"]]
    overall_agg = aggregate_by_industry(all_analyzed)
    overall_advice = build_advice(overall_agg)
    log.info("[main] [2/3] 综合覆盖行业 %d 个: %s", len(overall_agg), list(overall_agg))

    # -- 个人账号内容分析(接口预留) -------------------------------------------
    account_results = []
    if args.accounts:
        watcher = AccountWatcher(accounts=parse_accounts_arg(args.accounts))
        account_results = watcher.analyze_accounts(ai_client=ai_client)

    # -- [3/3] 输出综合报告 -----------------------------------------------------
    log.info("[main] [3/3] 输出综合报告...")
    report_md = render_overall_report(args.date, sections, overall_advice)
    report_path = os.path.join(out_dir, "report.md")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(report_md)
    with open(os.path.join(out_dir, "analysis.json"), "w", encoding="utf-8") as f:
        json.dump({"platforms": sections, "overall_advice": overall_advice,
                   "overall_industry_agg": overall_agg, "accounts": account_results},
                  f, ensure_ascii=False, indent=2)
    log.info("[main] 已写出综合报告: %s", report_path)
    log.info("[main] ===== 完成 =====")
    print()
    print(report_md)


if __name__ == "__main__":
    main()
